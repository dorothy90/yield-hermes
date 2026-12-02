"""Drive a running router the way a browser does: the lastuser cookie plus an Origin header.

    python yield_addons/check_multiuser.py http ROUTER EMPLOYEE PATH
    python yield_addons/check_multiuser.py chat ROUTER EMPLOYEE "question" [--origin URL]
    python yield_addons/check_multiuser.py ws-refused ROUTER [EMPLOYEE] [--origin URL]
    python yield_addons/check_multiuser.py rpc ROUTER EMPLOYEE '{"method": "...", "params": {...}}'

ROUTER is like http://127.0.0.1:9141. Use - as EMPLOYEE to send no cookie.
"""
from __future__ import annotations

import argparse
import asyncio
import itertools
import json

import aiohttp


def _headers(employee: str, origin: str | None) -> dict[str, str]:
    headers = {"Origin": origin} if origin else {}
    if employee != "-":
        headers["Cookie"] = f"lastuser={employee}"
    return headers


async def http(router: str, employee: str, path: str, origin: str | None, full: bool = False) -> None:
    async with aiohttp.ClientSession() as session:
        async with session.get(router + path, headers=_headers(employee, origin)) as resp:
            body = await resp.text()
            print(f"HTTP {resp.status} {path}")
            print(body if full else body[:1500])


async def ws_refused(router: str, employee: str, origin: str | None) -> None:
    async with aiohttp.ClientSession() as session:
        try:
            async with session.ws_connect(router.replace("http", "ws", 1) + "/api/ws",
                                          headers=_headers(employee, origin)):
                print("WS ACCEPTED")
        except aiohttp.WSServerHandshakeError as exc:
            print(f"WS REFUSED status={exc.status}")


async def chat(router: str, employee: str, text: str, origin: str | None, resume: str | None,
               approve: bool) -> None:
    ids = itertools.count(1)
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect(router.replace("http", "ws", 1) + "/api/ws",
                                      headers=_headers(employee, origin), max_msg_size=0) as ws:
            async def call(method, **params):
                rid = next(ids)
                await ws.send_json({"jsonrpc": "2.0", "id": rid, "method": method, "params": params})
                async for message in ws:
                    frame = json.loads(message.data)
                    if frame.get("id") == rid:
                        return frame
                    await _answer_or_show(ws, frame, approve)
                raise RuntimeError("socket closed")

            await call("client.capabilities", server_requests=True)

            if resume:
                frame = await call("session.resume", session_id=resume)
                if "error" in frame:
                    print("session.resume ->", json.dumps(frame["error"], ensure_ascii=False)[:400])
                    return
                result = frame["result"]
                print(f"session.resume -> message_count={result.get('message_count')} "
                      f"first={json.dumps((result.get('messages') or [None])[0], ensure_ascii=False)[:200]}")
                if not text:
                    return
                sid = frame["result"].get("session_id", resume)
            else:
                frame = await call("session.create", cols=100)
                result = frame["result"]
                sid = result["session_id"]
                print(f"session.create -> session_id={sid} stored={result['stored_session_id']} "
                      f"cwd={result['info'].get('cwd')}")
            frame = await call("prompt.submit", session_id=sid, text=text)
            print("prompt.submit ->", json.dumps(frame.get("result") or frame.get("error"), ensure_ascii=False)[:300])
            async for message in ws:
                frame = json.loads(message.data)
                if await _answer_or_show(ws, frame, approve) == "message.complete":
                    break


async def _answer_or_show(ws, frame, approve: bool) -> str | None:
    """Answer a server->client approval request (once, or deny) like a user at the card would."""
    if frame.get("method") == "approval" and "id" in frame:
        choice = "once" if approve else "deny"
        print(f"  [approval] {frame['params'].get('tool_name')}: answered {choice}")
        await ws.send_json({"jsonrpc": "2.0", "id": frame["id"], "result": {"choice": choice}})
        return None
    if "method" in frame and "id" in frame and frame["method"] != "event":
        print(f"  [{frame['method']}] declined")
        await ws.send_json({"jsonrpc": "2.0", "id": frame["id"], "error": {"code": -32601, "message": "not handled"}})
        return None
    return _show_event(frame)


def _show_event(frame) -> str | None:
    if frame.get("method") != "event":
        return None
    params = frame.get("params") or {}
    kind = params.get("type")
    payload = params.get("payload") or {}
    if kind in {"tool.start", "tool.complete"}:
        print(f"  [{kind}] {payload.get('name') or payload.get('tool_name')} "
              f"{json.dumps(payload.get('args') or payload.get('summary') or '', ensure_ascii=False)[:300]}")
    elif kind == "message.complete":
        print("  [message.complete]\n" + str(payload.get("text") or payload.get("final_text") or payload)[:3000])
    return kind


async def rpc(router: str, employee: str, request: str, origin: str | None) -> None:
    """One raw JSON-RPC call on /api/ws, e.g. '{"method": "shell.exec", "params": {"command": "id"}}'."""
    body = json.loads(request)
    async with aiohttp.ClientSession() as session:
        async with session.ws_connect(router.replace("http", "ws", 1) + "/api/ws",
                                      headers=_headers(employee, origin), max_msg_size=0) as ws:
            await ws.send_json({"jsonrpc": "2.0", "id": 1, **body})
            async for message in ws:
                frame = json.loads(message.data)
                if frame.get("id") == 1:
                    print(f"{body['method']} ->", json.dumps(frame.get("result") or frame.get("error"),
                                                            ensure_ascii=False)[:1500])
                    return


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["http", "chat", "ws-refused", "rpc"])
    parser.add_argument("router")
    parser.add_argument("employee", nargs="?", default="-")
    parser.add_argument("arg", nargs="?", default="")
    parser.add_argument("--origin")
    parser.add_argument("--resume", help="stored session id to resume instead of creating one")
    parser.add_argument("--full", action="store_true", help="print the whole HTTP body")
    parser.add_argument("--approve", action="store_true", help="answer approval prompts with once (default deny)")
    args = parser.parse_args()
    if args.mode == "http":
        asyncio.run(http(args.router, args.employee, args.arg, args.origin, args.full))
    elif args.mode == "ws-refused":
        asyncio.run(ws_refused(args.router, args.employee, args.origin))
    elif args.mode == "rpc":
        asyncio.run(rpc(args.router, args.employee, args.arg, args.origin))
    else:
        asyncio.run(chat(args.router, args.employee, args.arg, args.origin, args.resume, args.approve))


if __name__ == "__main__":
    main()
