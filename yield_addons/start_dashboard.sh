#!/usr/bin/env bash
# Prepare a HERMES_HOME for the Yield add-on and start the original Hermes dashboard backend (hermes serve).
#   HERMES_HOME=/path/to/home PORT=9119 PYTHON=/path/to/python yield_addons/start_dashboard.sh
# The shared runtime (YIELD_TOOLS_DIR, YIELD_NODE; see shared_runtime.py) must be prepared
# first with `python yield_addons/prepare_runtime.py`; otherwise this refuses to start.
set -euo pipefail

ADDONS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(dirname "$ADDONS")"
: "${HERMES_HOME:?set HERMES_HOME to the Hermes home directory to use}"
PORT="${PORT:-9119}"
PYTHON="${PYTHON:-python}"
LINK="$HERMES_HOME/plugins/yield"
# Assignment keeps the exit status, so set -e stops here when the runtime is incomplete.
RUNTIME_ENV="$("$PYTHON" "$ADDONS/shared_runtime.py")"
eval "$RUNTIME_ENV"
# YIELD_ORACLE_ENV_FILE stays: the plugin reads it inside this dashboard (the router reads it for its children).
unset YIELD_TOOLS_DIR YIELD_NODE

mkdir -p "$HERMES_HOME/plugins"
if [ ! -f "$HERMES_HOME/config.yaml" ]; then
  cp "$ADDONS/config.yaml.template" "$HERMES_HOME/config.yaml"
fi
if [ -e "$LINK" ] && [ ! -L "$LINK" ]; then
  echo "$LINK exists and is not a symlink; move it away first" >&2
  exit 1
fi
ln -sfn "$ADDONS/plugins/yield" "$LINK"

export HERMES_HOME
# plt.show() in execute_code saves a PNG; needs terminal.env_passthrough from config.yaml.template.
export MPLBACKEND=module://yield_mpl_backend
export PYTHONPATH="$ADDONS/mpl${PYTHONPATH:+:$PYTHONPATH}"
cd "$REPO"
exec "$PYTHON" -m hermes_cli.main serve --host 127.0.0.1 --port "$PORT"
