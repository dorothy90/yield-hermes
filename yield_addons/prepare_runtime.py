"""Fill the shared runtime once, outside the sandbox, with the router's Python. Rerun after every Hermes update.

    python yield_addons/prepare_runtime.py [--tools-dir DIR] [--tui-dir DIR] [--node FILE] [--home DIR]

1. PM installs node into the shared store (HERMES_RUNTIME_DIR=--tools-dir), using an operator-only
   HERMES_HOME (--home, default <repo>/.build/yield-prepare-home), never an employee's or ~/.hermes.
2. The original scripts/build/freshness.mjs checks the TUI against the source with that node; a stale TUI
   is rebuilt with the original scripts/build/tui.mjs (needs the repo's node_modules, not npm).
3. The web bundle is only checked. Prints the router flags / env. A second run downloads nothing.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_runtime
from shared_runtime import REPO


BUILD_HELP = ("The TUI receipt is per OS/arch/node, so a dist built elsewhere is stale here and is rebuilt on this "
              "machine: that needs this platform's ui-tui node_modules (install them first with PM's npm on PATH: "
              "`node scripts/build/node-deps.mjs --source <repo> --workspace ui-tui`) and a writable checkout.")


def tui_current(node: Path, tui_dir: Path) -> bool:
    """Only a clean ``true``/``false`` answer counts; a failing check is not taken to mean "stale"."""
    result = subprocess.run([str(node), str(REPO / "scripts/build/freshness.mjs"), "--source", str(REPO),
                             "--product", "tui", "--out", str(tui_dir / "dist")],
                            cwd=REPO, capture_output=True, text=True, check=False)
    answer = result.stdout.strip()
    if result.returncode or answer not in ("true", "false"):
        raise SystemExit(f"TUI freshness check failed (exit {result.returncode}, output {answer[-300:]!r}): "
                         f"{result.stderr.strip()[-1000:]}\nCheck that {node} runs on this machine. {BUILD_HELP}")
    return answer == "true"


def build_tui(node: Path, tui_dir: Path) -> None:
    # No arguments rebuilds ui-tui/dist in place; any other dir gets a full product (dist/ + package.json).
    target = [] if tui_dir == (REPO / "ui-tui").resolve() else ["--source", str(REPO), "--out", str(tui_dir)]
    result = subprocess.run([str(node), str(REPO / "scripts/build/tui.mjs"), *target], cwd=REPO, check=False)
    if result.returncode:
        raise SystemExit(f"TUI build failed (exit {result.returncode}, output above). {BUILD_HELP}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    shared_runtime.add_arguments(parser)
    parser.add_argument("--home", default=str(REPO / ".build" / "yield-prepare-home"),
                        help="operator-only HERMES_HOME for PM's own state")
    args = parser.parse_args()
    tools_dir, home = Path(args.tools_dir).resolve(), Path(args.home).resolve()
    home.mkdir(parents=True, exist_ok=True)
    os.environ.update(HERMES_HOME=str(home), HERMES_RUNTIME_DIR=str(tools_dir))
    os.environ.pop("HERMES_DISABLE_LAZY_INSTALLS", None)
    sys.path.insert(0, str(REPO))
    from pm import ensure

    print(f"node -> {tools_dir}", flush=True)
    ensure("node", explicit=True)
    runtime = shared_runtime.from_args(args)
    if runtime.node is None:
        raise SystemExit(f"PM reports no node in {tools_dir} after installing it")
    if tui_current(runtime.node, runtime.tui_dir):
        print(f"TUI current: {runtime.tui_dir / 'dist'}")
    else:
        print(f"TUI stale, rebuilding {runtime.tui_dir / 'dist'}", flush=True)
        build_tui(runtime.node, runtime.tui_dir)
    shared_runtime.require(runtime)  # names anything still missing, e.g. the web bundle (build it with npm)
    print("\nShared runtime ready. Start the router with:")
    print(f"  {sys.executable} yield_addons/router.py {' '.join(runtime.flags())}")
    print("or set:")
    for flag, value in zip(runtime.flags()[::2], runtime.flags()[1::2]):
        print(f"  YIELD_{flag[2:].replace('-', '_').upper()}={value}")


if __name__ == "__main__":
    main()
