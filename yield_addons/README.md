# Yield add-on for Hermes

> 회사 PC(Windows 로컬 테스트)와 운영 서버(Linux)로 옮겨 설치하고 시험하는 순서는 [PORTING.md](PORTING.md)에 있습니다.

Everything here sits on top of an unmodified Hermes checkout. `plugins/yield/` is an ordinary Hermes
user plugin (`plugin.yaml` plus `register(ctx)`) that adds the Oracle yield tools to the `yield`
toolset:

| Tool | What it does |
| --- | --- |
| `list_tables` | Table names in the Oracle schema, or the columns of one table |
| `query_db` | Safe query of one table: filters, grouping, aggregates. No raw SQL |
| `query_lot_history` | FDC alarm, Q-time, trouble/hold, future action and sample split events per LOT |
| `load_wafer_maps` | Individual bin maps or cumulative maps from `MAP` |
| `render_yield_table` | The standard yield report table (period, group, analysis) |

Each call saves its results under the session working directory in `yield_results/<result_id>/`:
the full tables as CSV (plus JSONL), the HTML maps and reports, and a PNG for wafer maps. The tool
response holds previews, the file paths and a markdown line for each map or report.

## Secrets

All secrets are environment variables. None go in `config.yaml`.

- `OPENROUTER_API_KEY`: the model key. Put it in the environment or in `$HERMES_HOME/.env`.
- `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN`, plus optional `ORACLE_CALL_TIMEOUT_MS` (default 30000).
- Optional `YIELD_ORACLE_ENV_FILE`: the path of a dotenv file. The plugin reads only its `ORACLE_*`
  keys from it, and only for keys the environment does not already set.

## Install into a HERMES_HOME

```sh
export HERMES_HOME=/path/to/home
mkdir -p "$HERMES_HOME/plugins"
cp yield_addons/config.yaml.template "$HERMES_HOME/config.yaml"   # model, plugins.enabled, toolsets
ln -s "$PWD/yield_addons/plugins/yield" "$HERMES_HOME/plugins/yield"
python -m hermes_cli.main plugins list                            # yield should show as enabled
```

## Start the dashboard

```sh
HERMES_HOME=/path/to/home PORT=9119 PYTHON=/path/to/python yield_addons/start_dashboard.sh
```

The script creates `config.yaml` from the template if it is missing, links the plugin, and runs
`python -m hermes_cli.main dashboard --host 127.0.0.1 --port $PORT --no-open --skip-build` from the
repository root. Build `web/` beforehand, because `--skip-build` does not build it.

## Multi-user: one dashboard per employee (`router.py`)

```sh
OPENROUTER_API_KEY=... YIELD_ORACLE_ENV_FILE=/path/to/.env \
  python yield_addons/router.py --port 9141 --backend-ports 9142-9149 [--allowed-origin https://front.example] \
                                [--sandbox auto|seatbelt|bwrap|none]
```

`--sandbox` (or `YIELD_SANDBOX`) picks the confinement. `auto`, the default, is Seatbelt on macOS and bwrap on
Linux. Any other OS, Windows included, refuses to start unless `none` is given by name: that is the local-test
mode, where every dashboard runs unconfined and can read every other employee's folder. The router logs
`NO SANDBOX, LOCAL TEST MODE` as a warning at startup and again for every dashboard it starts.

Hermes is a single-owner agent: the chat socket grants its owner `shell.exec`, `cli.exec` and config
writes (`tui_gateway/methods_tools.py`, `tui_gateway/ws_legacy_fallback.py`). So each employee gets their own
unmodified `hermes dashboard` process, and the OS keeps the processes apart.

- **Identity**: the cookie `lastuser` (the employee number, set by the company proxy). It must match
  `[A-Za-z0-9_-]{1,32}`; anything else, or no cookie, is HTTP 401 and a refused WebSocket upgrade (401 before
  the upgrade). No other header is read. The cookie is not signed: anyone who can reach the router can claim
  any employee number. That risk is accepted for this internal tool; put the router behind the proxy only.
- **Origin**: WebSocket upgrades and POST/PUT/PATCH/DELETE that carry a browser `Origin` must be same-origin
  (Origin host:port equals the `Host` header) or listed with `--allowed-origin`, else 403 (CSWSH/CSRF guard).
- **Per employee** (`$YIELD_USERS_ROOT/<employee>`, default `<parent of repo>/SYLDAIX/<employee>`): the
  workspace is `HOME` (and `USERPROFILE` on Windows), the terminal cwd and the Files root (`HERMES_DASHBOARD_FILES_ROOT`); `.hermes/` inside
  it is `HERMES_HOME` (sessions, memory, config, logs, `tmp/`). `yield_results/` lands in the workspace.
  `config.yaml` is created from `config.yaml.template` on first start (plus `terminal.cwd`) and then left
  to the employee.
- **Sandbox, macOS** (`sandbox_policy`): the dashboard and everything it spawns (agent terminal, file tools,
  `execute_code`, `shell.exec`) run under `sandbox-exec`. Writes: own workspace only. Reads: own workspace,
  the repository and the Python install; never `/Users` otherwise, `/Volumes`, `/private/tmp`,
  `/private/var/folders`, other employees or `<repo>/yield_results`. Loopback: only its own port and a
  loopback Oracle tunnel port from `ORACLE_DSN`, so it cannot reach another employee's dashboard or the
  router. Internet stays open (model API).
- **Sandbox, Linux** (`bwrap_command`): `pasta` runs the dashboard in its own network namespace and forwards
  host `127.0.0.1:<its port>` to it. Inside, the host loopback (router, other dashboards) is unreachable except
  a loopback Oracle tunnel port; the internet goes out through pasta. `bwrap` then shows only `/usr`, a few
  `/etc` files (DNS, CA certificates, passwd), the repository and the Python install read-only, and its own
  workspace read-write, with a private `/tmp` and its own PID namespace (other employees' processes and their
  environments are invisible), as the router's uid with no capabilities. Other employees' folders and the
  repository's parent (and its `.env`) do not exist inside.
  Host needs: `bubblewrap` and `passt` (for `pasta`, a version with `--host-lo-to-ns-lo`; tested with Debian 13's
  2025-05-03 build), unprivileged user namespaces allowed (`kernel.unprivileged_userns_clone=1` where that sysctl
  exists; on Ubuntu 24.04+ `kernel.apparmor_restrict_unprivileged_userns=0` or an AppArmor profile for bwrap and
  pasta), and `/dev/net/tun`. Inside Docker this needs `--security-opt seccomp=unconfined --security-opt
  systempaths=unconfined --device /dev/net/tun`; run the router directly on the host instead when possible.
- **Secrets**: `OPENROUTER_API_KEY` and the `ORACLE_*` keys (read by the router through the plugin's
  `oracle_settings`) are passed in each dashboard's environment; the `.env` file itself is unreadable inside.
- **Proxying**: the router adds the dashboard's own session token (`X-Hermes-Session-Token` on HTTP,
  `?token=` on the WebSocket) and drops `Cookie`, `Origin`, `Authorization`. Everything else, JSON-RPC
  included, passes through unchanged.

### What the front-end calls (same origin as the router, cookie sent by the browser)

| Purpose | Request |
| --- | --- |
| Chat / sessions (JSON-RPC 2.0) | `GET /api/ws` WebSocket upgrade; then `client.capabilities {server_requests: true}`, `session.create {cols}` or `session.resume {session_id}`, `prompt.submit {session_id, text}`; events arrive as `{"method":"event","params":{"type":...}}` until `message.complete`; approvals arrive as server requests `{"id":"srq-...","method":"approval"}` answered with `{"id":..., "result":{"choice":"once"}}` |
| Session list / transcript | `GET /api/sessions`, `GET /api/sessions/{id}`, `GET /api/sessions/{id}/messages` |
| Files (own workspace only) | `GET /api/files?path=`, `GET /api/files/read?path=`, `/api/files/download`, `/api/files/stream`, `POST /api/files/upload`, `POST /api/files/mkdir`, `DELETE /api/files` |
| Liveness | `GET /api/health` |

No ticket step is needed: the browser sends `lastuser`, the router supplies the dashboard token.
`check_multiuser.py` drives exactly this from a script (`http`, `chat`, `rpc`, `ws-refused`).

### Not covered

- Windows has no confinement; it runs only as the explicit `--sandbox none` local test. Not run on a real
  Windows machine yet.
- The repository and the Python install are readable inside the sandbox, because the dashboard runs from
  them (and macOS refuses a second, nested sandbox for the agent's own commands).
- An employee's sandbox can read the shared `OPENROUTER_API_KEY`/`ORACLE_*` from its own process.
- Kanban wafer items (`wafer_item_id`) and the web map-job queue are not included.

## Tests

```sh
python -m pytest yield_addons/tests -q -p no:cacheprovider
```

The plugin tests replace Oracle with sqlite and need no database or secrets. `test_router.py` runs the real
Seatbelt policy on macOS and the real pasta + bwrap sandbox on Linux.
