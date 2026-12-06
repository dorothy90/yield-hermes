"""The shared runtime every employee dashboard uses: one PM tools store, its node and one prebuilt TUI.

Original Hermes installs node, npm, python and uv into each HERMES_HOME and then tries to rebuild the
TUI, which the sandbox (read-only repository) refuses. Instead the operator fills one store once
(``prepare_runtime.py``) and every dashboard reads it:

    HERMES_RUNTIME_DIR           = --tools-dir / YIELD_TOOLS_DIR  (default <repo>/.build/yield-tools)
    HERMES_NODE                  = --node      / YIELD_NODE       (default: the node PM installed there)
    HERMES_TUI_DIR               = --tui-dir   / YIELD_TUI_DIR    (default <repo>/ui-tui)
    HERMES_DISABLE_LAZY_INSTALLS = 1  (an employee never downloads into the shared store)

``python yield_addons/shared_runtime.py [flags]`` prints these as shell ``export`` lines, or fails naming what
is missing (start_dashboard.sh uses it).
"""
from __future__ import annotations

import argparse
import os
import shlex
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PREPARE = "python yield_addons/prepare_runtime.py"
WEB_INDEX = REPO / "hermes_cli" / "web_dist" / "index.html"
NODE_LOOKUP = ("from pm import installed_package\n"
               "node = installed_package('node')\n"
               "print(node.binary if node and node.binary else '')")


def pm_node(tools_dir: Path) -> Path | None:
    """The node binary PM installed in ``tools_dir`` (node.exe on Windows), read through PM itself."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("HERMES_")}
    with tempfile.TemporaryDirectory() as home:  # a throwaway HERMES_HOME: the lookup reads only
        env.update(HERMES_HOME=home, HERMES_RUNTIME_DIR=str(tools_dir))
        result = subprocess.run([sys.executable, "-c", NODE_LOOKUP], cwd=REPO, env=env, capture_output=True,
                                text=True, check=False)
    found = result.stdout.strip()
    return Path(found).resolve() if result.returncode == 0 and found else None


@dataclass(frozen=True)
class Runtime:
    tools_dir: Path
    tui_dir: Path
    node: Path | None

    def env(self) -> dict[str, str]:
        return {"HERMES_RUNTIME_DIR": str(self.tools_dir), "HERMES_NODE": str(self.node or ""),
                "HERMES_TUI_DIR": str(self.tui_dir), "HERMES_DISABLE_LAZY_INSTALLS": "1"}

    def node_problem(self) -> str | None:
        """Why node cannot serve, or None. Running it catches a binary that exists but cannot start
        (Debian arm64 without libatomic1: exit 127)."""
        if self.node is None:
            return f"node (not installed in {self.tools_dir})"
        if not (self.node.is_file() and os.access(self.node, os.X_OK)):
            return f"node ({self.node})"
        try:
            result = subprocess.run([str(self.node), "--version"], capture_output=True, text=True, timeout=15,
                                    check=False)
        except (OSError, subprocess.TimeoutExpired) as error:
            return f"node ({self.node}) does not run: {error}"
        if result.returncode:
            return f"node ({self.node}) does not run, exit {result.returncode}: {result.stderr.strip()[-500:]}"
        return None

    def missing(self) -> list[str]:
        node_problem = self.node_problem()
        checks = {node_problem or "node": node_problem is None,
                  str(self.tools_dir / "facts.json"): (self.tools_dir / "facts.json").is_file(),
                  str(self.tui_dir / "dist" / "entry.js"): (self.tui_dir / "dist" / "entry.js").is_file(),
                  str(self.tui_dir / "package.json"): (self.tui_dir / "package.json").is_file(),
                  str(WEB_INDEX): WEB_INDEX.is_file()}
        return [name for name, ok in checks.items() if not ok]

    def readable(self) -> list[Path]:
        return [p for p in (self.tools_dir, self.node, self.tui_dir) if p is not None]

    def flags(self) -> list[str]:
        return ["--tools-dir", str(self.tools_dir), "--node", str(self.node or ""), "--tui-dir", str(self.tui_dir)]


def add_arguments(parser: argparse.ArgumentParser, environ=os.environ) -> None:
    parser.add_argument("--tools-dir", default=environ.get("YIELD_TOOLS_DIR", str(REPO / ".build" / "yield-tools")),
                        help="shared PM tools store (env YIELD_TOOLS_DIR)")
    parser.add_argument("--node", default=environ.get("YIELD_NODE"),
                        help="node binary (env YIELD_NODE; default: the one PM installed in the store)")
    parser.add_argument("--tui-dir", default=environ.get("YIELD_TUI_DIR", str(REPO / "ui-tui")),
                        help="prebuilt TUI with dist/entry.js (env YIELD_TUI_DIR)")


def from_args(args: argparse.Namespace) -> Runtime:
    tools_dir = Path(args.tools_dir).resolve()
    node = Path(args.node).resolve() if args.node else pm_node(tools_dir)
    return Runtime(tools_dir=tools_dir, tui_dir=Path(args.tui_dir).resolve(), node=node)


def require(runtime: Runtime) -> Runtime:
    """Fail closed: a dashboard without the shared runtime would download ~340MB into the employee folder."""
    missing = runtime.missing()
    if missing:
        raise SystemExit("shared runtime incomplete, missing: " + "; ".join(missing)
                         + f". Run `{PREPARE}` (with the same --tools-dir/--node/--tui-dir) first.")
    return runtime


def main() -> None:
    parser = argparse.ArgumentParser(description="Print the shared runtime as shell exports, or fail.")
    add_arguments(parser)
    runtime = require(from_args(parser.parse_args()))
    print("\n".join(f"export {key}={shlex.quote(value)}" for key, value in runtime.env().items()))


if __name__ == "__main__":
    main()
