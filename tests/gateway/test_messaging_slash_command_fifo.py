"""A slash command that becomes a turn (``/queue``, ``/steer``, ``/plan``, a skill) joins the chat's
durable FIFO like text, so it runs after the turns already admitted, never inside the running one.

Real GatewayRunner, DiscordAdapter, SessionAuthority and drain over SQLite. The turn body
(``_handle_message_with_agent``) is a stand-in; the running turn calls the real post-run drain
step ``_run_agent_drain_pending``, so anything left in the in-process slot shows up "inside A".
"""
import asyncio
from types import SimpleNamespace

import pytest

from tests.waiting import async_wait_until


def _owner(monkeypatch, mode=None):
    from gateway.config import GatewayConfig, Platform, PlatformConfig
    from gateway.platforms.base import SendResult
    from gateway.run import GatewayRunner
    from plugins.platforms.discord.adapter import DiscordAdapter

    monkeypatch.setenv('DISCORD_ALLOWED_USERS', '42')
    runner = GatewayRunner(GatewayConfig())
    if mode is not None:
        runner._busy_input_mode = mode
    adapter = DiscordAdapter(PlatformConfig(enabled=True, token='fixture-token', typing_indicator=False))
    sent = []

    async def send(chat_id, content, reply_to=None, metadata=None):
        sent.append(content)
        return SendResult(success=True, message_id=f's{len(sent)}')
    monkeypatch.setattr(adapter, 'send', send)
    adapter.gateway_runner = runner
    runner.adapters = {Platform.DISCORD: adapter}
    monkeypatch.setattr(runner, '_read_user_config', lambda: {'approvals': {'destructive_slash_confirm': False}})
    return runner, adapter, sent


class _Agent:
    interrupted = False

    def interrupt(self, *args, **kwargs):
        self.interrupted = True


def _skill(monkeypatch):
    """One installed skill, ``/demo``, without a skills directory."""
    import agent.skill_bundles as bundles
    import agent.skill_commands as skills
    from agent import skill_utils

    monkeypatch.setattr(skills, 'get_skill_commands', lambda: {'/demo': {'name': 'demo'}})
    monkeypatch.setattr(skills, 'resolve_skill_command_key', lambda command, **_: '/demo' if command == 'demo' else None)
    monkeypatch.setattr(skills, 'split_stacked_skill_commands', lambda rest, **_: ([], rest))
    monkeypatch.setattr(skills, 'build_skill_invocation_message', lambda key, text='', **_: f'[demo skill] {text}')
    monkeypatch.setattr(bundles, 'resolve_bundle_command_key', lambda command: None)
    monkeypatch.setattr(skill_utils, 'get_disabled_skill_names', lambda **_: set())


async def _start_a(monkeypatch, mode=None, *, agent=True):
    """A runs (executed by the drain) and waits for ``finish``. ``order`` records each turn as
    ``(message_id, where)``: True when the drain executed it as an admission, 'inside A' when it
    ran from the in-process slot inside the running turn. Without ``agent`` A stays on the
    pending sentinel (an agent still being built)."""
    from gateway.platforms.event import MessageEvent
    from gateway.session_authority import initialize_session_authority
    from gateway.session_ingress import executing_admission
    from gateway.session_results import execution_result

    runner, adapter, sent = _owner(monkeypatch, mode)
    authority = await initialize_session_authority(runner, profile_id='default', instance_id='owner')
    runner._wire_adapter_handlers(adapter)
    source = adapter.build_source(chat_id='42', chat_type='dm', user_id='42')
    rig = SimpleNamespace(runner=runner, adapter=adapter, sent=sent, authority=authority, source=source,
                          key=runner.session_store._generate_session_key(source), order=[],
                          running=asyncio.Event(), finish=asyncio.Event())

    async def turn(event, source, quick_key, run_generation):
        rig.order.append((event.message_id, executing_admission.get()))
        result = {'final_response': 'reply ' + str(event.message_id), 'messages': []}
        if event.message_id == 'A':
            if agent:
                runner._session_state(quick_key).turn.agent = _Agent()
            rig.running.set()
            await rig.finish.wait()
            pending_event, pending = await runner._run_agent_drain_pending(
                result, runner._delivery_adapter_for(source), source, quick_key)
            if pending_event is not None or pending:
                rig.order.append((getattr(pending_event, 'message_id', pending), 'inside A'))
        captured = execution_result.get()
        if captured is not None:
            captured['result'] = result
        return result['final_response']
    monkeypatch.setattr(runner, '_handle_message_with_agent', turn)
    await adapter.handle_message(MessageEvent(text='A', source=source, message_id='A'))
    await asyncio.wait_for(rig.running.wait(), 10)
    return rig


def _rows(rig):
    from hermes_state_runtime import list_session_admissions
    sid = rig.runner.session_store.peek_session_id(rig.key)
    return [row['request_id'] for row in list_session_admissions(rig.authority.db, session_id=sid, pending_only=False)]


async def _run_a_then(monkeypatch, mode, command, *, before_finish=None, settled=lambda: False):
    """A runs; B (plain text) is admitted behind it; then *command* arrives. Returns the turns."""
    from gateway.platforms.event import MessageEvent, MessageType

    rig = await _start_a(monkeypatch, mode)
    await rig.adapter.handle_message(MessageEvent(text='B', source=rig.source, message_id='B'))
    await async_wait_until(lambda: len(_rows(rig)) >= 2, what='B admitted behind A')
    await rig.adapter.handle_message(MessageEvent(text=command, message_type=MessageType.COMMAND,
                                                  source=rig.source, message_id='C'))
    await async_wait_until(lambda: rig.sent or len(_rows(rig)) >= 3 or rig.adapter._pending_messages,
                           what='the command to be queued')
    if before_finish is not None:
        await before_finish(rig)
    rig.finish.set()
    order = rig.order
    await async_wait_until(lambda: [m for m, _ in order].count('C') or settled(), timeout=15, what='C to run')
    await async_wait_until(lambda: ('B', True) in order or settled(), timeout=15, what='B to run')
    return order


@pytest.mark.asyncio
@pytest.mark.parametrize('command', ['/queue C', '/steer C'])  # no agent can steer: the queue fallback
async def test_queued_turn_keeps_the_relay_callback(monkeypatch, command):
    """The rebuilt turn carries the command's authenticated relay callback, so a relay-fronted chat
    can queue; the strict identity check in ``capture_provenance`` still holds."""
    from pathlib import Path
    from unittest.mock import AsyncMock
    from gateway import session_ingress_context as ctx
    from gateway.config import Platform
    from gateway.platforms.event import MessageEvent, MessageType
    from gateway.run_busy import GatewayBusySessionMixin
    from gateway.session import SessionSource

    accepted, transport, home = [], object(), Path.cwd()

    class Runner(GatewayBusySessionMixin):
        session_authority = SimpleNamespace(route_epoch=lambda route: 0)

        def _peek_session_state(self, key):
            return None

        def _delivery_adapter_for(self, source):
            return adapter

        def _queue_depth(self, *args, **kwargs):
            return 0
    runner = Runner()

    async def handler(event):  # the observer's message handler: native callback, then provenance
        with ctx.native_callback(runner, event, home):
            ctx.capture_provenance(runner, event)
        accepted.append(event.text)
    adapter = SimpleNamespace(_transport=transport, _background_tasks=set(), gateway_runner=None, name='relay',
                              _message_handler=handler, _release_turn_marker=AsyncMock(),
                              _unwrap_ephemeral=lambda response: (response, 0))
    monkeypatch.setattr(ctx, '_binding', lambda *a: (adapter, home, home, {'relay': 'seal'}))
    source = SessionSource(platform=Platform.TELEGRAM, chat_id='42', user_id='42', chat_type='dm',
                           delivered_via_upstream_relay=True)
    original = MessageEvent(text=command, message_type=MessageType.COMMAND, source=source, message_id='C')
    method = runner._busy_queue_command if command.startswith('/queue') else runner._busy_steer_command
    with ctx.relay_callback(transport, original), ctx.native_callback(runner, original, home):
        await method(original, 'chat', source)
    assert accepted == ['C']


