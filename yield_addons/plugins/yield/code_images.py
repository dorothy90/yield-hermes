"""Show the images an execute_code run saved in the workspace: publish them as artifacts, put them in the answer.

The model saves figures in any folder it likes, and the chat only draws ``/api/plugins/yield/artifacts/`` images.
``pre_tool_call`` notes when a run starts, ``transform_tool_result`` publishes the images written since then, and
``transform_llm_output`` adds those the final answer does not link yet. State is kept per turn id, which is unique
to one session's turn, and dropped at ``on_session_end`` (Hermes fires it after every turn).
"""
from __future__ import annotations

import json
import logging
import os
import shutil
import stat
import tempfile
import threading
import time
from collections import deque
from dataclasses import dataclass
from pathlib import Path

from .results import RESULTS_DIRNAME, LocalResultStore, PublicFile, _slug, results_root, write_manifest

TOOL = "execute_code"
MIMES = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}  # no svg: it can carry scripts
MAX_IMAGE_BYTES = 20 * 1024 * 1024
MAX_IMAGES_PER_RUN = 12
SCAN_SECONDS = 5  # a huge workspace is read shallow folders first, for at most this long
NOTE = ("These images are shown to the user at the end of the final answer. "
        "To place one elsewhere in the answer, copy its artifact_refs markdown line there.")
log = logging.getLogger(__name__)


@dataclass
class Run:
    results: Path  # the results root; its parent is the workspace
    since_ns: int
    shared: bool  # another turn's run overlapped, so a new file may be that run's


@dataclass(frozen=True)
class Image:
    path: Path
    mtime_ns: int
    size: int


def _filesystem_now(directory: Path) -> int:
    """The current time as ``directory``'s file system stamps it (a network share has its own clock)."""
    with tempfile.TemporaryFile(dir=directory) as probe:
        return os.fstat(probe.fileno()).st_mtime_ns


def find_images(workspace: Path, since_ns: int) -> list[Image]:
    """Images written in ``workspace`` at or after ``since_ns``, newest first. Links, dot folders and published
    results are not entered, and nothing that resolves outside the workspace is returned."""
    workspace = workspace.resolve()
    found = {}
    folders = deque([workspace])
    deadline = time.monotonic() + SCAN_SECONDS
    while folders:
        if time.monotonic() > deadline:
            log.warning("yield: image scan of %s stopped after %ss", workspace, SCAN_SECONDS)
            break
        try:
            with os.scandir(folders.popleft()) as listing:
                entries = list(listing)
        except OSError:  # removed or unreadable since it was listed
            continue
        for entry in entries:
            try:
                if entry.is_dir(follow_symlinks=False):
                    if not entry.name.startswith(".") and entry.name != RESULTS_DIRNAME:
                        folders.append(Path(entry.path))
                    continue
                if Path(entry.name).suffix.lower() not in MIMES:
                    continue
                info = os.lstat(entry.path)
                path = Path(entry.path).resolve()  # a Windows junction reads as a plain folder
            except OSError:
                continue
            if (stat.S_ISREG(info.st_mode) and info.st_mtime_ns >= since_ns and 0 < info.st_size <= MAX_IMAGE_BYTES
                    and path.is_relative_to(workspace)):
                found[path] = Image(path, info.st_mtime_ns, info.st_size)
    return sorted(found.values(), key=lambda image: image.mtime_ns, reverse=True)


def publish_images(results: Path, images: list[Image], session_id: str, run_id: str) -> dict[Image, dict]:
    """Copy ``images`` into one published result; the artifact ref of each one that could still be read."""
    store = LocalResultStore(results)
    obs, _ = store.save(session_id=session_id, run_id=run_id, tool_name=TOOL, status="success",
                        summary=f"{TOOL} images: {', '.join(image.path.name for image in images)}", scope={},
                        source_result_ids=[], tables=[])
    copied, files = [], []
    for number, image in enumerate(images, 1):
        suffix = image.path.suffix.lower()
        target = results / obs.result_id / f"{number:02d}_{_slug(image.path.stem)}{suffix}"
        try:
            shutil.copyfile(image.path, target)
        except OSError:
            continue
        copied.append(image)
        files.append(PublicFile(image.path.name, MIMES[suffix], "file", target))
    entries = write_manifest(results / obs.result_id, obs, files)
    return {image: entry["ref"] for image, entry in zip(copied, entries)}


class CodeImages:
    def __init__(self):
        self._runs_lock = threading.Lock()
        self._shown_lock = threading.Lock()  # apart: a slow copy must not hold up the start of another call
        self._runs: dict[tuple[str, str], Run] = {}
        self._shown: dict[str, dict[Path, tuple[Image, dict]]] = {}  # turn id -> latest version of each file

    def pre_tool_call(self, tool_name="", task_id="", session_id="", turn_id="", tool_call_id="", **_):
        if tool_name != TOOL or not session_id:
            return
        try:
            results = results_root(task_id)
            since_ns = _filesystem_now(results.parent)
        except OSError as exc:  # raising here would block the tool call
            log.warning("yield: images of this run will not be shown: %s", exc)
            return
        with self._runs_lock:
            others = [run for (turn, _call), run in self._runs.items() if turn != turn_id]
            for run in others:
                run.shared = True
            self._runs[turn_id, tool_call_id] = Run(results, since_ns, shared=bool(others))

    def transform_tool_result(self, tool_name="", args=None, result=None, session_id="", turn_id="",
                              tool_call_id="", **_):
        if tool_name != TOOL:
            return None
        with self._runs_lock:
            run = self._runs.pop((turn_id, tool_call_id), None)
        payload = _json_object(result)
        if run is None or payload is None:
            return None
        images = find_images(run.results.parent, run.since_ns)
        if run.shared:
            named = f"{(args or {}).get('code', '')}\n{payload.get('output', '')}"
            images = [image for image in images if image.path.name in named]
        with self._shown_lock:  # held while copying: parallel calls of one turn must not publish a file twice
            shown = self._shown.setdefault(turn_id, {})
            images = [image for image in images if shown.get(image.path, (None,))[0] != image]
            if not images:
                return None
            kept = images[:MAX_IMAGES_PER_RUN][::-1]
            refs = publish_images(run.results, kept, session_id, f"{session_id}:{turn_id}")
            for image, ref in refs.items():
                shown.pop(image.path, None)
                shown[image.path] = (image, ref)
        if not refs:
            return None
        payload["artifact_refs"] = list(refs.values())
        payload["artifact_note"] = NOTE
        if len(images) > len(kept):
            payload["artifact_note"] += f" Only the newest {len(kept)} of {len(images)} new images are shown."
        return json.dumps(payload, ensure_ascii=False)

    def transform_llm_output(self, response_text="", turn_id="", **_):
        with self._shown_lock:
            refs = [ref for _image, ref in self._shown.get(turn_id, {}).values()]
        missing = [ref["markdown"] for ref in refs if ref["href"] not in response_text]
        return "\n\n".join([response_text.rstrip(), *missing]) if missing else None

    def on_session_end(self, turn_id="", **_):
        with self._shown_lock:
            self._shown.pop(turn_id, None)
        with self._runs_lock:
            for key in [key for key in self._runs if key[0] == turn_id]:  # timed out or blocked calls
                del self._runs[key]


def _json_object(text) -> dict | None:
    try:
        value = json.loads(text)
    except (TypeError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def register(ctx) -> None:
    images = CodeImages()
    for hook in ("pre_tool_call", "transform_tool_result", "transform_llm_output", "on_session_end"):
        ctx.register_hook(hook, getattr(images, hook))
