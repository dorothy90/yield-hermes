"""Keeps skill writes on the approval path.

Hermes stages every ``skill_manage`` write while ``skills.write_approval`` is on, but its file tools may write into
the skills directory directly. ``pre_tool_call`` refuses those, and ``transform_tool_result`` makes a staged result
name the screen where Y-Agent users approve it instead of Hermes' ``/skills pending`` command.
"""
from __future__ import annotations

import json
from pathlib import Path

BLOCKED = "스킬 파일은 직접 쓸 수 없다. skill_manage로 제안하면 사용자가 설정 > 학습 승인에서 승인한다."
STAGED = ("아직 저장되지 않았다. 사용자가 설정 > 학습 승인에서 승인해야 저장된다. "
          "저장됐다고 답하지 말고 이 위치를 안내한다.")


def _targets(args: dict) -> list[str]:
    """Every path a ``write_file`` or ``patch`` call names: ``path``, and the file headers of a V4A ``patch``
    (read by the parser that applies them; a patch it cannot parse is refused by the tool itself)."""
    from tools.patch_parser import parse_v4a_patch

    paths = [args.get("path")]
    if isinstance(args.get("patch"), str):
        operations, _ = parse_v4a_patch(args["patch"])
        paths += [path for op in operations for path in (op.file_path, op.new_path)]
    return [path for path in paths if isinstance(path, str) and path]


def _skill_roots() -> list[Path]:
    from agent.skill_utils import get_skill_create_dir
    from hermes_constants import get_hermes_home

    return [root.resolve() for root in (get_hermes_home() / "skills", get_skill_create_dir()) if root]


def _inside(path: Path, root: Path) -> bool:
    if path.is_relative_to(root):
        return True
    # Another spelling of the same directory, e.g. ``Skills`` on a case-insensitive disk.
    return root.exists() and any(parent.exists() and parent.samefile(root) for parent in (path, *path.parents))


def pre_tool_call(tool_name="", args=None, task_id="", **_):
    if tool_name not in ("write_file", "patch"):
        return None
    from tools.file_tools_paths import _resolve_entry_for_task, _resolve_path_for_task

    roots = _skill_roots()
    for target in _targets(args or {}):
        # As the file tools resolve it. Delete and Move act on a symlink itself, the others on what it points to.
        for resolve in (_resolve_path_for_task, _resolve_entry_for_task):
            path = Path(resolve(target, task_id or "default"))
            if any(_inside(path, root) for root in roots):
                return {"action": "block", "message": BLOCKED}
    return None


def transform_tool_result(tool_name="", result=None, **_):
    if tool_name not in ("skill_manage", "memory") or not isinstance(result, str):
        return None
    try:
        payload = json.loads(result)
    except ValueError:
        return None
    if not isinstance(payload, dict) or payload.get("staged") is not True:
        return None
    return json.dumps({**payload, "message": STAGED}, ensure_ascii=False)


def register(ctx) -> None:
    ctx.register_hook("pre_tool_call", pre_tool_call)
    ctx.register_hook("transform_tool_result", transform_tool_result)
