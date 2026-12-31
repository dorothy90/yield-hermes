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
| `load_wafer_maps` | Individual bin maps or cumulative maps from `DF_BIN_JSON` |
| `render_yield_table` | The standard yield report table (period, group, analysis) |
| `get_latest_measurement` | Latest measurement time and date of a product, per test |

Each call saves its results in `yield_results/<result_id>/` (`results.results_root`: the employee's
Files root under the dashboard, else the session working directory): the full tables as CSV (plus
JSONL), the HTML maps and reports, a PNG for wafer maps, and `artifacts.json` (written last). The tool
response holds previews, the file paths, `artifact_refs` (each with a markdown line pointing at the
dashboard API, see "YFD-34 M2+M3"), `session_id`, `is_wafer_map` and a `csv_artifact_id` per table.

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

The script refuses to start without the prepared shared runtime (next section), exports it, creates
`config.yaml` from the template if it is missing, links the plugin, and runs
`python -m hermes_cli.main serve --host 127.0.0.1 --port $PORT` (the dashboard backend without the original
web UI, which this tree no longer carries) from the repository root.

## Shared runtime: prepare, verify, start

Original Hermes downloads node, npm, python and uv (~340MB) into every `HERMES_HOME`. Instead, every
dashboard shares one PM tools store and its node (for stdio MCP servers), read-only:

```sh
python yield_addons/prepare_runtime.py   # 1. once, outside the sandbox, with the router's Python
python yield_addons/shared_runtime.py    # 2. verify: prints the env, or names what is missing
python yield_addons/router.py ...        # 3. start (start_dashboard.sh runs the same check)
```

| Flag (router, prepare, check) | Env | Default | Child gets |
| --- | --- | --- | --- |
| `--tools-dir` | `YIELD_TOOLS_DIR` | `<repo>/.build/yield-tools` | `HERMES_RUNTIME_DIR` |
| `--node` | `YIELD_NODE` | the node PM installed in the store (asked through PM) | `HERMES_NODE` |
| | | | `HERMES_DISABLE_LAZY_INSTALLS=1` |

- `prepare_runtime.py` installs node, npm and uv with PM (`--home`, default `<repo>/.build/yield-prepare-home`,
  is the operator's own HERMES_HOME). Employees cannot install (`HERMES_DISABLE_LAZY_INSTALLS=1`), so stdio MCP
  servers launched with `npx`/`uvx` use these copies; a store prepared before npm was added needs one rerun. A
  second run downloads nothing.
- Prepare on the target OS/arch: PM installs that OS/arch's node. Debian/Ubuntu arm64 needs `libatomic1` for
  PM's node.
- The router and `start_dashboard.sh` refuse to start when node is missing or `node --version` fails, or when
  `<store>/facts.json` is missing. The router
  passes no `YIELD_*` to a dashboard; `start_dashboard.sh` drops the runtime ones but keeps
  `YIELD_ORACLE_ENV_FILE`, which the plugin reads inside that dashboard.
- **Rerun prepare after every Hermes update.**
- Shared (read-only): node and the store, the Python environment. Per employee:
  `HERMES_HOME` with PM's `pm-runtime`, `cache/partials`, `lsp/bin`, sessions and logs.
- Explicit installs (messaging adapter dependencies, the chromium setup) still try to write the shared store
  and fail inside the sandbox (EPERM): those features are unavailable to employees in this setup.
- Production: prepare into a new versioned directory each time (`--tools-dir /srv/yield/runtime/<date>/tools`),
  never modify it afterwards, then point `YIELD_TOOLS_DIR` (and `YIELD_NODE`) at it and restart the router. A
  store outside the repository is
  added to the sandbox's read-only list (Seatbelt and bwrap); on Linux it must exist before the router starts.
  Windows (`--sandbox none`) needs no sandbox paths.

## Long map jobs in the background (`plugins/yield/run_tool.py`)

A slow `load_wafer_maps` call does not have to block the chat. The `yield.background` system-prompt section
tells the model to start this command, which carries the tool arguments itself (no file another chat could share),

```sh
<dashboard python> <plugin dir>/run_tool.py load_wafer_maps --args '<one-line JSON arguments>'
```

with the original `terminal(background=true, notify=true)`. When the process exits, original Hermes posts
the completion notice into the same chat session and starts a new turn; the model then pastes the map
markdown from the report. The section carries the absolute python (`sys.executable`) and script paths,
`shlex`-quoted for bash (the terminal tool's shell, Git Bash on Windows), so spaces and `$` survive. A single
quote inside the JSON is written `'"'"'`. Do not use a heredoc here: Hermes holds `python ... <<EOF` for approval
("script execution via heredoc"), and the job never starts if nobody approves it. Hermes also blocks, with no
approval possible, a command over 4,096 characters that has no `;`, `&`, `|` or newline
(`tools/approval_detection.py`), so a job with several hundred lots does not start this way.

- Flags: `--args-file PATH | --args-json - (stdin) | --args JSON`, `--workdir` (default: cwd, which is the
  session working directory inside the terminal tool), `--session-id` (default: `HERMES_SESSION_ID`, the
  same id the chat tool call gets, so `lot_result_id` from the chat resolves),
  `--oracle-call-timeout-ms` (default 30 min; the chat call keeps 60 s).
- A relative `--args-file` name is looked up in the runner's cwd and in `<HERMES_HOME>/cache/scratch` (where the
  Hermes prompt sends temporary files). Two different files with that name are refused (exit 2, nothing runs); pass
  the absolute path. The runner only reads the file.
- It runs `YieldPlugin.invoke`, so results land in `<workdir>/yield_results/<result_id>/` like a chat call.
  It prints a short report (status, summary, map markdown lines, tables, then `args:` source, `applied:`
  conditions and `result_dir` last), also saved as `background_report.txt` there, because the notice carries
  only the last 2,000 characters of output. Failures print the error and `args:`, and exit non-zero. Run as a script, stdout/stderr are UTF-8 (`errors=replace`)
  whatever the console code page, because Hermes decodes the pipe as UTF-8.
- A chat call that hits the Oracle call timeout (`DPY-4024`/`DPI-1067`) returns an error with this
  command, filled in with the arguments of that call; when a later page times out, the `partial` result keeps
  the pages read so far and carries the same text in `background_hint`. `MAP_CALL_TIMEOUT = 90` is not enforced by Hermes; the real bounds are the Oracle call timeout
  per round trip and Hermes' generic tool deadline (`timeouts.tools.sequential_call`, default 420 s).
- `display.background_process_notifications: off` keeps the status row but starts no turn, so the model
  does not answer by itself. Closing the chat tab: see PORTING.md §7; if the notice never arrives, read
  `yield_results/<id>/background_report.txt`.

## Multi-user: one dashboard per employee (`router.py`)

```sh
OPENROUTER_API_KEY=... YIELD_ORACLE_ENV_FILE=/path/to/.env \
  python yield_addons/router.py --port 9141 --backend-ports 9142-9149 [--allowed-origin https://front.example] \
                                [--sandbox auto|seatbelt|bwrap|none]
```

`--sandbox` (or `YIELD_SANDBOX`) picks the confinement. `none`, the default, runs every dashboard unconfined,
so it can read every other employee's folder: in-house deployments need no isolation between employees, and a
pod may have no bwrap. The router logs `NO SANDBOX` as a warning at startup and again for every dashboard it
starts. `auto` is Seatbelt on macOS and bwrap on Linux; any other OS refuses `auto`.

Hermes is a single-owner agent: the chat socket grants its owner `shell.exec`, `cli.exec` and config
writes (`tui_gateway/methods_tools.py`, `tui_gateway/ws_legacy_fallback.py`). So each employee gets their own
`hermes serve` process (the original dashboard backend), and the OS keeps the processes apart.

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
  to the employee, except the few switches `_prepare_home` keeps set.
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
| Yield results, artifacts, products | `/api/plugins/yield/...` (see "YFD-34 M2+M3"); five `/harness/...` aliases forward there |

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

## Stop cancels the Oracle call

Hermes' /stop (web stop button, TUI Ctrl+C) only raises an interrupt bit on the tool worker thread
(`agent/tool_executor.py:580` → `tools/interrupt.py:37` `set_interrupt`); it neither cancels the tool's coroutine nor
kills the thread. The plugin's registered handler captures that worker thread id, and `YieldPlugin.invoke` polls
`tools/interrupt.py:61` `is_thread_interrupted` (plus `acting_for_tid`) every 0.2 s while the tool runs. On an interrupt
it calls `cancel()` on every Oracle connection the call still holds (tracked by `oracle.get_oracle_connection` through a
ContextVar; new connections are refused and cursors of the held ones refuse further execute/fetch), waits up to 5 s for
the tools' own finally blocks to close those connections, then cancels the tool task and returns `status: cancelled`
without writing a result. The same happens when Hermes cancels the handler coroutine itself, and a result that finishes
while the bit is set is not published either. Background `run_tool.py` processes are separate processes and are
not killed by /stop.

## Oracle statement log

Every Oracle statement, in a chat call, a background run or a dashboard route, logs one INFO line on
`hermes_plugins.yield.oracle` when it ends (next statement, cursor close or error):
`oracle_sql tool=<tool> tag=<label, verb, tables> execute_ms= total_ms= rows= error=`. It never holds a
literal or a bind value. `execute_ms` is the time inside `execute`; `total_ms` also covers the fetches.

## Y-Agent screen (`yagent_frontend/`)

taeuk8's Y-Agent screen and Windows app, taken from `y-agent-yield-hermes` commit `d12b3f09f0` and fitted to this
backend. Source, changes and known limits: `yagent_frontend/PROVENANCE.md`.

| Path | Served by `router.py` |
| --- | --- |
| `/`, `/index.html` | Y-Agent screen (`yagent_frontend/harness_console/dist`), with the `yield-employee` marker |
| `/assets/*`, `/fonts/*`, `/icons/*`, `/workflow-studio/*`, `/y-agent-*.png` | files of that dist |
| `/harness/skills*`, `/harness/mcp/servers*` | `yagent_ui.py`: the screen's shapes, answered from the original `/api/skills*`, `/api/mcp/*` of the employee's dashboard |
| `/harness/workflows/*` | `yagent_ui.py`: **mock** answers for the Workflow Studio; no agent runs |

`--ui` takes only `yagent` (kept so deploy scripts passing `--ui yagent` still start). The older web_console screen
and its `/legacy/`, `/yield-ui/*` paths were removed on 2026-12-27: those paths now reach the employee's dashboard
like any other; a `YIELD_UI=console` left in the environment is logged and read as `yagent`. Every path above sits behind the same `lastuser` cookie and Origin checks as the rest of the router.
An MCP edit from the screen (`PUT /harness/mcp/servers/{name}`) re-reads the raw `mcp_servers` map and saves it whole
with `PUT /api/mcp/servers`; an env value sent back as the redacted value it was shown keeps the stored secret,
and an old redacted value (the secret changed elsewhere since) is refused with 409. MCP writes of one employee run one
at a time.

Build (Node 22.12+ or 20.19+; the committed `dist/` is what the router serves, so servers need no Node):

```sh
cd yield_addons/yagent_frontend/harness_console && npm ci && npm run build   # .env.production turns the workflow menu on
npx vitest run                                                               # one known failure, see PROVENANCE.md
```

Electron shell (`yagent_frontend/desktop`) loads one URL: `YORI_APP_URL` in development, the `deploymentUrl` written at
build time when packaged. It sets no cookie; the company proxy in front of the router must add `lastuser`.

```sh
cd yield_addons/yagent_frontend/desktop && npm ci
YORI_APP_URL=http://127.0.0.1:9141/ npm start                                  # macOS/Linux development window
YORI_APP_URL=https://yagent.example.internal/ npm run build:win               # Windows .exe (NSIS), run on Windows
```

`build:win` refuses an `http:` URL unless `ALLOW_HTTP_APP_URL=1`. Auto-update reads `<deploymentUrl>/desktop-updates/`.
Run it on a Windows machine (or a CI Windows runner); cross-building NSIS from macOS needs Wine and was not tried.

## YFD-34 M0+M1: legacy chat UI (removed 2026-12-27)

The vendored chat (`web_console/`, served at `/legacy/` with assets under `/yield-ui/`) was removed on 2026-12-27;
the Y-Agent screen above replaced it. What still holds for the Y-Agent screen: its `index.html` is `no-store` and
carries only a 16-character SHA-256 employee marker, never the dashboard token, and the entry point clears
localStorage and sessionStorage when that marker differs. The next two paragraphs describe the removed chat (history);
the last one is current.

The UI uses same-origin legacy `/api/ws` and dashboard `/api/...` REST routes. The router injects
the backend token; the chat browser sends no token or ticket. Legacy RPCs are the intersection of
the old implemented set and verified `tui_gateway` handlers; seven canonical-only methods are blocked
both before requests and at the socket. Stop uses `session.interrupt`; resume uses `session.resume`
and the dashboard transcript REST API. Legacy `session.create` already strips `request_id`.
Approval server requests use `approval` and JSON-RPC result responses (`choice`), with
`approval.respond` / `request.answer` available for restored requests. Clarification uses legacy
`clarify` requests and `clarify.lock`, not `clarify.respond`.

At M0/M1, product selection, wafer galleries, file saving/downloads and old artifact previews, matrix panels,
MCP management and skills management were hidden or displayed “준비 중”. M2/M3 enabled product selection,
galleries, downloads, matrix panels, MCP and skills. They make no old harness,
gateway-m1 or outputs requests. No authority compatibility shim is installed.

The original Hermes dashboard web UI (`/sessions` and its other pages) is no longer shipped: each employee
runs `hermes serve`, which answers only the dashboard API. Only `/api/pty` and its subpaths are blocked,
for both HTTP and WebSocket; `/api/ws`, `/api/console` and other dashboard routes remain proxied.
If the Y-Agent `dist/index.html` is absent, the router logs a warning and proxies `/` to `serve`, which has no page there.

## YFD-34 M2+M3: Yield dashboard API (backend)

`plugins/yield/dashboard/plugin_api.py` is the Yield plugin's dashboard backend (`"api"` in
`dashboard/manifest.json`, next to the `/chat` override). Hermes imports it only because `yield` is in
`plugins.enabled` (`config.yaml.template`) and mounts it at `/api/plugins/yield/` inside each employee's
own dashboard, behind the router's cookie (401) and origin (403) checks and the dashboard token.

| Method | Path (under `/api/plugins/yield`) | Success | Errors |
| --- | --- | --- | --- |
| GET | `/products` | 200 `{"products": [...]}` distinct trimmed codes in DB order (`fetch_product_codes`: `DF_ALL_PARA_PRB`, cached 5 minutes) | 503 Oracle unavailable |
| GET | `/sessions/{sid}` | 200 `{"session_id", "results": ResultSummary[]}`: results of `sid` and its `parent_session_id` chain (≤ 20 hops), by `meta.json` mtime then id | 404 unknown session, 503 store |
| GET | `/results/{rid}?session_id=` | 200 `ResultSummary` | 404, 422, 503 |
| GET | `/results/{rid}?session_id=&table_id=&offset=0&limit=50` | 200 table page (`limit` 1..1000, `offset` ≥ 0; `truncated`, `complete`, `missing_reason`) | 404 (also unknown table), 422, 503 |
| GET, HEAD | `/artifacts/{rid}.{NN}?session_id=[&download=1]` | 200 exact bytes / HEAD same headers, empty body; `Cache-Control: private, no-store`, `nosniff`; PNG/JPEG/HTML inline, others attachment (`filename` + `filename*`); HTML gets the sandbox CSP | 404, 422, 503 |
| GET | `/artifacts/{rid}.{NN}/matrix-panels?session_id=&offset=&length=` | 200 `application/octet-stream`, exactly `length` bytes | 404 no sidecar, 416 range (`length` 1..1 MiB, inside the file), 503 |

Ownership: a result is served only when `meta.session_id` equals the requested `session_id` exactly and
that session exists in this employee's `HERMES_HOME/state.db` (`SessionDB(read_only=True).get_session`, no
prefix/title resolution). Unknown ids, legacy results without `artifacts.json`, traversal and symlink
escapes, another employee's ids: always 404. A missing `state.db` is 404, an unreadable one 503.

Publication (`results.publish`): artifact ids are `<result_id>.<NN>` from `01`, assigned once in this order:
rendered PNGs, tool HTML artifacts, table CSVs. `artifacts.json` (`{"version": 1, "files": [{"ref",
"relative_path", "matrix_panels_path", "table_id"}]}`) is written last with a temp file + `os.replace`;
packed matrix coordinates go to `<NN>.matrix-panels.deflate` before it. `href` is
`/api/plugins/yield/artifacts/<id>?session_id=<sid>`; markdown escapes the label. `kind` is `wafer-map`
(PNGs, `load_wafer_maps` HTML and the analysis report's weekly BIN maps), `matrix` (matrix HTML, marked by
`map_matrix_plot`), `html`, or `file` (CSV, `execute_code` images);
`is_wafer_map` = any `wafer-map`/`matrix` ref, whichever tool made it. Tool JSON `artifact_refs` lists the
PNG/HTML refs (what the model pastes); CSVs are reachable through each table's `csv_artifact_id`. The
API's `ResultSummary.artifact_refs` lists all of them.

`execute_code` images (`plugins/yield/code_images.py`): PNG/JPEG files written anywhere in the workspace during a run
(not in dot folders or `yield_results/`, no links, at most 20 MB each and the newest 12 per run) are published as one
result, and the ones the final answer does not link are added at its end. `plt.show()` saves `outputs/figure_*.png`
through `mpl/yield_mpl_backend.py`: the router sets `MPLBACKEND` and `PYTHONPATH`, and `terminal.env_passthrough`
(added to existing homes too) lets `MPLBACKEND` into the kernel. Not shown: figures neither saved nor shown, `show()`
after `matplotlib.use("Agg")`, and images of a run or turn that was stopped or timed out.

Results root: `results.results_root()` = `$HERMES_DASHBOARD_FILES_ROOT/yield_results` when set (every
router-started dashboard), so an agent `cd` no longer moves results out of the API's reach. Background
`run_tool.py` inherits that variable from the chat terminal and publishes there too; only outside a
dashboard does it use `--workdir` (default: its cwd). The CLI keeps the session working directory. The API
resolves the workspace on its own and returns 404 when `yield_results` links outside it. Table pages reuse
an in-process index of every 256th JSONL line offset (keyed by file mtime and size), so paged full-table
reads do not rescan from line 0. A new session answers 404 on `/sessions/{sid}` until its `state.db` row
exists; the UI treats that as empty.

Router aliases (`router.HARNESS_ALIASES`, after the cookie/origin checks): GET `/harness/products`,
GET `/harness/sessions/{sid}`, GET `/harness/results/{rid}`, GET+HEAD `/harness/artifacts/{aid}`, GET
`/harness/artifacts/{aid}/matrix-panels` forward to the same path under `/api/plugins/yield` with the
query string, body and response headers unchanged. Other `/harness/*` paths pass through untouched. The
router now also keeps the upstream `Content-Length`, so HEAD reports the real size.

Limits: the matrix producer still emits inline panels (`map_matrix_counts.py`); packed sidecars are stored and
served but only produced by a packed `matrix_artifact`. Results of delegated subagents carry the child
session id and are not listed under the parent. MCP and skills panels use the native `/api/mcp/*`,
`/api/skills*` routes from the UI; there is no plugin wrapper.
