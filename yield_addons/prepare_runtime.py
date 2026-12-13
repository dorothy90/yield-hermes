"""Fill the shared runtime once, outside the sandbox, with the router's Python. Rerun after every Hermes update.

    python yield_addons/prepare_runtime.py [--tools-dir DIR] [--node FILE] [--home DIR]

PM installs node, npm and uv into the shared store (HERMES_RUNTIME_DIR=--tools-dir), using an operator-only
HERMES_HOME (--home, default <repo>/.build/yield-prepare-home), never an employee's or ~/.hermes.
Employees cannot install (HERMES_DISABLE_LAZY_INSTALLS=1), and Hermes starts stdio MCP servers named
npx/npm/node through PM's npm and uvx/uv through PM's uv, so both must already be in the store.
Prints the router flags / env. A second run downloads nothing.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shared_runtime
from shared_runtime import REPO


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

    for package in ("npm", "uv"):  # npm pulls in node
        print(f"{package} -> {tools_dir}", flush=True)
        ensure(package, explicit=True)
    runtime = shared_runtime.from_args(args)
    if runtime.node is None:
        raise SystemExit(f"PM reports no node in {tools_dir} after installing it")
    shared_runtime.require(runtime)  # names anything still missing
    print("\nShared runtime ready. Start the router with:")
    print(f"  {sys.executable} yield_addons/router.py {' '.join(runtime.flags())}")
    print("or set:")
    for flag, value in zip(runtime.flags()[::2], runtime.flags()[1::2]):
        print(f"  YIELD_{flag[2:].replace('-', '_').upper()}={value}")


if __name__ == "__main__":
    main()
