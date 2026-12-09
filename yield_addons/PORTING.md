# Yield add-on 이식 설명서 (Windows 로컬 테스트, Linux 운영)

이 문서는 이 저장소를 회사 PC(Windows)와 운영 서버(Linux)로 옮겨 설치하고 시험하는 순서를 적은 것입니다.
명령, 경로, 이름은 코드에 있는 그대로 적었습니다. 확인하지 못한 내용은 **미검증**이라고 표시했습니다.

## 1. 무엇인가

- **기반**: 원본 Hermes(`NousResearch/hermes-agent`) 커밋 `5894e750`입니다. 원본 파일은 하나도 고치지 않았습니다.
- **추가분**: `yield_addons/` 폴더 하나뿐입니다. 이 폴더가 더하는 것은 다음과 같습니다.
  - `plugins/yield/`: 원본 플러그인 방식(`plugin.yaml`과 `register(ctx)`)으로 Oracle 수율 도구 5개를 `yield` 툴셋에
    올립니다. 도구는 `list_tables`, `query_db`, `query_lot_history`, `load_wafer_maps`, `render_yield_table`입니다.
  - `router.py`: 사번 라우터입니다. 쿠키 `lastuser`(사번)를 보고 사번마다 원본 `hermes dashboard`를 하나씩 띄운 뒤
    HTTP와 WebSocket을 그대로 중계합니다.
  - **사번 폴더**: 사번마다 `<repo 상위>/SYLDAIX/<사번>` 폴더를 씁니다. 이 폴더가 HOME, 작업 폴더, Files 루트를
    겸합니다. 그 안의 `.hermes/`가 `HERMES_HOME`입니다.
  - **OS별 샌드박스**: macOS는 Seatbelt(`sandbox-exec`), Linux는 `pasta`와 `bwrap`을 씁니다. Windows는 샌드박스가
    없어서 `--sandbox none`을 명시해야만 시작합니다.
  - **PT1H 필터**: `load_wafer_maps`는 고른 웨이퍼에 검사(`OPER_DET_DESC`)가 둘 이상 섞여 있는데 `oper`가 없으면
    거절합니다. 이때 측정값이 있는 검사 목록을 함께 돌려줍니다. 그래서 PT1H와 PT1C가 한 맵에 섞이지 않습니다.
- **그 밖의 파일**: `config.yaml.template`, `requirements-yield.txt`, `start_dashboard.sh`(한 사람용 실행),
  `prepare_runtime.py`, `shared_runtime.py`(공용 런타임), `plugins/yield/run_tool.py`(백그라운드 맵 작업),
  `plugins/yield/dashboard/`(결과·아티팩트·제품 API), `web_console/`(legacy chat UI),
  `check_discovery.py`, `check_multiuser.py`(점검 스크립트), `tests/`가 있습니다.
- **사내 템플릿 이식 설명서**: 백엔드를 사내 FastAPI 템플릿으로 옮기는 단계별 설명서는
  `docs/INTERNAL_BACKEND_PORTING_GUIDE.md`입니다.

## 2. 준비물

### 공통

- **Git**.
- **Python 3.14**. 원본 `CONTRIBUTING.md`는 Python 3.14만 지원합니다. `pyproject.toml`의 `requires-python`은
  `>=3.11,<3.15`이지만, 이 범위는 예전 설치본의 업데이트를 위한 것입니다. 실제 의존성은 모두
  `python_version >= '3.14'` 조건으로 묶여 있습니다.
  - 지금까지의 서버 점검(사번 분리, Oracle 질문, Linux 컨테이너)은 모두 Python 3.11.14로 했습니다.
  - Python 3.14에서는 4장의 설치 방법으로 테스트(176 passed, 2 skipped, 2026-12-06 macOS), `check_discovery.py`,
    `hermes_cli.main dashboard --help`까지만 확인했습니다(macOS). 3.14에서 라우터를 띄운 점검은 **미검증**입니다.
- **Node.js와 npm**: 원본 웹 화면(`web/`)과 TUI(`ui-tui/`)를 빌드하는 데 필요합니다. 루트 `package.json`의
  `engines`가 허용하는 버전만 됩니다.
  - `node`: `^22.22.0 || ^24.11.0 || >=26.0.0`. Node 25는 허용되지 않습니다(`EBADENGINE`).
  - `npm`: `<11.10.0 || >=11.17.0`.
  - macOS에서 Node 24로 빌드해 성공했습니다.

### 원본 화면 빌드 (원본 안내 그대로)

저장소 루트에서 다음을 실행합니다.

```sh
npm ci                     # CONTRIBUTING.md "JavaScript workspaces"
npm run build -w web       # 결과: hermes_cli/web_dist/   (hermes_cli/main_dashboard.py:20 안내문)
cd ui-tui && npm run build # 결과: ui-tui/dist/entry.js   (tui_gateway/AGENTS.md "Dev commands")
```

- 라우터는 dashboard를 `--skip-build`로 띄웁니다. 그래서 두 결과물이 미리 있어야 합니다.
- Linux에서는 샌드박스 안에서 repo가 읽기 전용입니다. 따라서 빌드는 반드시 라우터를 띄우기 전에 끝내야 합니다.
- 웹 화면의 채팅 탭은 `node ui-tui/dist/entry.js`를 PTY로 띄웁니다. 이 `node`는 시스템 node가 아니라
  `prepare_runtime.py`가 공용 저장소에 받아 둔 PM node입니다(7장 "공용 런타임"). 라우터가 그 경로를 샌드박스의
  읽기 목록에 넣습니다.
- 빌드 뒤에는 반드시 `prepare_runtime.py`를 돌립니다. 원본 Hermes를 업데이트할 때마다 다시 돌립니다.

### Windows (로컬 테스트)

- 샌드박스가 없습니다. 라우터는 `--sandbox none`(또는 환경변수 `YIELD_SANDBOX=none`)을 줄 때만 시작합니다.
- 이 모드에서는 모든 사번의 dashboard가 같은 OS 사용자로 갇히지 않고 돕니다. 서로의 폴더를 읽을 수 있습니다.
- 플러그인 링크는 심볼릭 링크 대신 디렉터리 junction으로 만듭니다(`router.py:244-246`). 관리자 권한이나 개발자
  모드는 필요 없습니다.
- 실제 Windows PC에서는 한 번도 돌려 보지 않았습니다(**미검증**).

### Linux (운영)

- **패키지**: `bubblewrap`(`bwrap` 명령)과 `passt`(`pasta` 명령).
- **pasta 버전**: `--host-lo-to-ns-lo` 옵션이 있는 버전이어야 합니다. 이 옵션이 없으면 라우터가 dashboard에 닿지
  못합니다(실측). 확인한 버전은 Debian 13의 `0.0~git20250503`입니다. Ubuntu 24.04 기본 패키지(2024년 2월)에는
  이 옵션이 없을 수 있습니다(추정). 다음 명령으로 확인합니다.

  ```sh
  pasta --help | grep -- --host-lo-to-ns-lo
  ```

- **일반 사용자의 user namespace 허용**:
  - 이 sysctl이 있는 배포판(옛 Debian 계열): `kernel.unprivileged_userns_clone=1`
  - Ubuntu 24.04 이상: `kernel.apparmor_restrict_unprivileged_userns=0`, 또는 `bwrap`과 `pasta`용 AppArmor 프로필
- **`/dev/net/tun`**: `pasta`가 씁니다.
- **실행 위치**: 라우터는 Docker 안이 아니라 호스트에서 직접 돌리십시오. Docker 안에서 돌려야 한다면 다음 플래그가
  필요했습니다. 셋 다 컨테이너 보호를 일부 끄는 설정입니다. `--privileged`와 `SYS_ADMIN`은 필요 없었습니다.
  - `--security-opt seccomp=unconfined`: user namespace 생성에 필요
  - `--security-opt systempaths=unconfined`: `bwrap`의 `/proc` 마운트에 필요
  - `--device /dev/net/tun`: `pasta`에 필요
- 실제로 확인한 환경은 Docker Desktop(linuxkit 6.12 커널) 위의 Debian 13 컨테이너입니다. 실제 운영 배포판은
  **미검증**입니다.

### macOS

- `/usr/bin/sandbox-exec`(Seatbelt)를 씁니다. 따로 설치할 것은 없습니다. 개발과 점검은 모두 macOS에서 했습니다.

## 3. 코드 받기

사내 이식 때는 이 저장소를 따로 두지 않고 사내 템플릿 저장소 안 `vendor/yield-hermes`로 들여옵니다(`docs/INTERNAL_BACKEND_PORTING_GUIDE.md` 2.5~2.6절). 아래 클론과 bundle은 들여올 원본을 받는 단계입니다.

### git 원격에서 받기

원격 저장소는 `https://github.com/dorothy90/yield-hermes.git`입니다. 이 저장소의 GitHub 기본 브랜치는
`upstream-5894e750`(원본 그대로)이므로, `--branch yield/original-plus-tools`를 꼭 붙여야 Yield 코드가 받아집니다.

```sh
mkdir -p /srv/yield && cd /srv/yield          # 예시 위치. Windows는 예: C:\yield
git clone --branch yield/original-plus-tools https://github.com/dorothy90/yield-hermes.git yield-hermes
cd yield-hermes
git log --oneline 5894e750..HEAD               # 원본 위에 더한 Yield 커밋들만 나옵니다
```

- 브랜치 `yield/original-plus-tools`는 원본 `NousResearch/hermes-agent`의 커밋 `5894e750` 위에 Yield 커밋들을
  더한 것입니다. 위 `git log`에 아무것도 나오지 않으면 `--branch`를 빠뜨린 것입니다.
- 원본 저장소: `https://github.com/NousResearch/hermes-agent.git`

### 오프라인으로 옮기기 (git bundle)

회사망에서 원격에 닿지 않으면 bundle 파일로 옮깁니다. 전체 이력을 담은 저장소는 약 1GB이므로 (가)는 그만큼 큽니다.
지금 PC에서 다음 중 하나를 만듭니다.

```sh
# (가) 전체 이력 포함. 크지만 이것 하나로 끝납니다.
git bundle create yield-hermes-full.bundle yield/original-plus-tools
# (나) 우리 커밋만. 받는 쪽에 원본 5894e750이 있어야 합니다.
git bundle create yield-addons.bundle 5894e750..yield/original-plus-tools
```

받는 쪽에서는 다음과 같이 합니다.

```sh
# (가)
git clone --branch yield/original-plus-tools yield-hermes-full.bundle yield-hermes
# (나) 원본을 먼저 받은 뒤
git clone https://github.com/NousResearch/hermes-agent.git yield-hermes
cd yield-hermes
git fetch ../yield-addons.bundle yield/original-plus-tools:yield/original-plus-tools
git switch yield/original-plus-tools
```

### 놓을 위치

사번 폴더의 기본값은 repo의 **상위 폴더** 아래 `SYLDAIX`입니다(`router.py:200-203`). 예를 들면 다음과 같습니다.

```
/srv/yield/
├── yield-hermes/      ← 이 저장소
└── SYLDAIX/           ← 사번 폴더들. 첫 접속 때 라우터가 만듭니다
    ├── T9000001/
    └── T9000002/
```

다른 곳을 쓰려면 `YIELD_USERS_ROOT`를 지정합니다(6장).

## 4. Python 환경과 의존성 설치

### 원본 방식: PM으로 환경 만들기

원본 Hermes는 의존성을 PM(`pm/`)으로 `uv.lock` 기준으로 설치합니다.

- **주의**: `pip install -e ".[web]"`는 Python 3.14에서 실패했습니다(실측). 원인은 `Pillow==13.0.0`과
  `browser-harness`가 요구하는 `pillow==12.3.0`의 충돌입니다. 반드시 아래 PM 명령을 쓰십시오.
- 아래 명령은 macOS, Python 3.14.9에서 그대로 돌려 확인했습니다. Linux와 Windows에서는 **미검증**입니다.

저장소 루트에서 다음을 실행합니다. `python3.14`는 Python 3.14 실행 파일입니다(Windows는 `py -3.14`).

```sh
# 1) 원본 lock에서 Hermes 의존성 목록을 뽑습니다. web: dashboard, messaging: aiohttp(라우터와 점검 스크립트)
python3.14 -m pm.build_env --source . --export-requirements /tmp/req_hermes.txt --extra web --extra messaging
# 2) Yield 추가분을 붙입니다
cat /tmp/req_hermes.txt yield_addons/requirements-yield.txt > /tmp/req_all.txt
# 3) 환경을 만듭니다. --out 경로는 아직 없어야 합니다
python3.14 -m pm.build_env --requirements /tmp/req_all.txt --lock uv.lock --out /srv/yield/venv
```

- 3단계가 끝나면 마지막 줄에 새 Python 경로가 나옵니다. 예: `/srv/yield/venv/bin/python`. Windows는 보통
  `venv\Scripts\python.exe`입니다. 이후 문서의 `PY`는 이 경로입니다.
- 회사망이 PyPI에 닿지 않으면 `pm.build_env`의 `--offline`과 `--wheelhouse` 옵션을 쓸 수 있습니다(**미검증**).
- PM 환경에는 `pip`가 없습니다. 원본 규칙도 PM 환경을 raw pip/uv로 바꾸지 말라고 합니다(`CONTRIBUTING.md`).
  패키지를 바꾸려면 `requirements-yield.txt`를 고친 뒤 3단계를 새 `--out` 경로로 다시 실행하십시오.

### Yield 추가분 (`requirements-yield.txt`)

플러그인과 라우터 코드의 실제 import에서 뽑은 목록입니다. 버전은 macOS와 Linux 점검에서 쓴 것과 같습니다.

| 패키지 | 쓰는 곳 |
| --- | --- |
| `PyYAML` (`import yaml`) | `router.py:44`. 원본 Hermes는 `ruamel.yaml`을 써서 PyYAML이 없습니다 |
| `oracledb` | `plugins/yield/oracle.py:42`, `plugins/yield/tools/load_wafer_maps.py:355` |
| `plotly` | `plugins/yield/tools/map_bin_plot.py`, `report_*.py`, `map_aggregate_plot.py` |
| `numpy` | `plugins/yield/results.py:203`, `plugins/yield/tools/report_bin_maps.py:8` |
| `matplotlib` | `plugins/yield/results.py:204-205` (웨이퍼 맵 PNG) |
| `langchain-core` | `plugins/yield/tools/registry.py:6` |
| `pytest` | `tests/` |

- `pydantic`, `python-dotenv`(`oracle.py:25`), `aiohttp`는 원본 lock에 이미 있어서 목록에 넣지 않았습니다.
- `pandas`는 코드가 쓰지 않습니다.
- `plotly`는 `6.7.0`으로 고정했습니다. `7.2.0`에서는 HTML이 `<!doctype html>`로 시작해서 테스트 하나가
  실패했습니다(실측).

## 5. Hermes 설정

### 사번별 HERMES_HOME

라우터가 사번의 첫 요청 때 다음을 만듭니다(`router.py:232-249`).

- `SYLDAIX/<사번>/.hermes/`: 이 폴더가 `HERMES_HOME`입니다. 세션, 메모리, 설정, 로그, `tmp/`가 여기에 쌓입니다.
- `.hermes/config.yaml`: `config.yaml.template`을 복사하고 `terminal.cwd`에 사번 폴더를 넣어 만듭니다. 처음 한
  번만 만들고 그 뒤에는 건드리지 않습니다. 템플릿을 고쳐도 이미 있는 사번에는 반영되지 않습니다.
- `.hermes/plugins/yield`: `yield_addons/plugins/yield`를 가리키는 링크입니다. Windows에서는 junction입니다.

### config.yaml.template 내용

| 키 | 값 | 이유 |
| --- | --- | --- |
| `model.provider` / `model.default` | `openrouter` / `z-ai/glm-5.3-flash` | 지금 쓰는 모델. 키는 `OPENROUTER_API_KEY` |
| `plugins.enabled` | `[yield]` | 사용자 플러그인은 이 목록에 있어야만 켜집니다 |
| `platform_toolsets.cli` | `[hermes-cli, yield]` | CLI, TUI, dashboard 채팅이 모두 이 목록으로 도구를 고릅니다 |
| `tools.tool_search.enabled` | `"off"` | 아래 참고 |

- **`tool_search`를 끄는 이유**: 원본 Tool Search는 플러그인 도구를 모두 `tool_search`/`tool_call` 뒤에
  숨깁니다(`tools/tool_search.py:150`, `is_deferrable_tool_name`). 켜 두면 모델에 가는 yield 도구가 0개였습니다
  (실측). 끄면 기본 도구도 처음부터 함께 전송됩니다. `hermes-cli`와 `yield`를 합쳐 25개입니다(실측).
- 값에 따옴표를 붙인 이유: 따옴표 없는 `off`는 YAML에서 boolean이 됩니다.

### 사내 LLM으로 바꾸기 (미검증)

원본의 이름 붙인 provider 설정을 씁니다. 예시는 `cli-config.yaml.example:172-185`(`providers:`, `base_url`,
`key_env`)와 `website/docs/user-guide/configuring-models.md`의 "Custom aliases"에 있습니다. 예를 들면 다음과
같습니다.

```yaml
model:
  provider: "company-llm"
  default: "<사내 모델 이름>"
providers:
  company-llm:
    base_url: "https://<사내 LLM 주소>/v1"
    key_env: "COMPANY_LLM_API_KEY"     # 키 값이 아니라 환경변수 이름
```

- 템플릿을 고치면 새 사번부터 적용됩니다. 이미 있는 사번은 그 사번의 `.hermes/config.yaml`을 직접 고칩니다.
- 라우터는 `HERMES_*`, `ORACLE_*`, `YIELD_*`, `XDG_*`가 아닌 환경변수를 dashboard에 그대로 넘깁니다
  (`router.py:254-256`). 그래서 `COMPANY_LLM_API_KEY`를 라우터의 환경에 두면 됩니다.
- 이 설정으로 실제 대화를 해 본 적은 없습니다(**미검증**). 10장의 "no endpoint credentials" 항목도 보십시오.

## 6. 환경변수

값은 이 문서에 적지 않습니다. 이름과 읽는 곳만 적습니다.

### 사람이 지정하는 것

| 이름 | 읽는 곳 | 뜻 |
| --- | --- | --- |
| `OPENROUTER_API_KEY` | 원본 Hermes의 provider 키 조회 | 모델 키. 라우터 환경에 두면 각 dashboard로 넘어갑니다 |
| `YIELD_ORACLE_ENV_FILE` | `plugins/yield/oracle.py:13`, `:23` | dotenv 파일 경로. 이 파일에서는 `ORACLE_*` 키만 읽습니다. 환경에 이미 있는 키는 덮지 않습니다 |
| `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN` | `oracle.py:14`, `:29` | 필수. 환경에 두거나 위 파일에 둡니다 |
| `ORACLE_CALL_TIMEOUT_MS` | `oracle.py:54` | 선택. 기본 30000 |
| `YIELD_SANDBOX` | `router.py:401` | `--sandbox`의 기본값. `auto`, `seatbelt`, `bwrap`, `none` |
| `YIELD_USERS_ROOT` | `router.py:183` | 사번 폴더 루트. 기본은 `<repo 상위>/SYLDAIX` |
| `HARNESS_MAP_MATRIX_MAX_COORDINATES` | `plugins/yield/tools/map_matrix.py:163` | 선택. 누적 맵 매트릭스 좌표 상한. 기본 500000 |
| `YIELD_TOOLS_DIR`, `YIELD_NODE`, `YIELD_TUI_DIR` | `shared_runtime.py` `add_arguments` | 공용 런타임 위치. `--tools-dir`, `--node`, `--tui-dir`의 기본값(7장) |
| `HERMES_HOME`, `PORT`, `PYTHON` | `start_dashboard.sh:10-12` | 한 사람용 `start_dashboard.sh`에서만 씁니다. 라우터는 쓰지 않습니다 |

- 라우터는 시작할 때 `oracle_settings()`로 `ORACLE_*`를 한 번 읽어 각 dashboard 환경에 넣습니다
  (`router.py:197-202`, `:236`). `.env` 파일 자체는 샌드박스 안에서 보이지 않습니다.
- `ORACLE_DSN`이 `localhost`나 `127.0.0.1`을 가리키면(SSH 터널) 그 포트만 샌드박스 안에서 열립니다
  (`router.py:187-194`).

### 라우터가 dashboard마다 정하는 것 (지정하지 마십시오)

`HOME`, `USERPROFILE`, `HERMES_HOME`, `TMPDIR`, `TEMP`, `TMP`, `HERMES_DASHBOARD_SESSION_TOKEN`,
`HERMES_DASHBOARD_FILES_ROOT`, `PATH`(`router.py:259-262`), 그리고 공용 런타임의 `HERMES_RUNTIME_DIR`,
`HERMES_NODE`, `HERMES_TUI_DIR`, `HERMES_DISABLE_LAZY_INSTALLS=1`(`shared_runtime.py` `Runtime.env`). 라우터 환경의 `HERMES_*`, `YIELD_*`, `XDG_*`는
dashboard로 넘기지 않습니다(`router.py:254-256`).

## 7. 실행

라우터 옵션은 `PY yield_addons/router.py --help`로 확인할 수 있습니다(`router.py:394-403`).

| 옵션 | 기본값 | 뜻 |
| --- | --- | --- |
| `--host` | `127.0.0.1` | 라우터가 받는 주소 |
| `--port` | `9141` | 라우터 포트 |
| `--backend-ports` | `9142-9149` | 사번 dashboard 포트 범위. 범위 크기가 동시 사용자 수의 상한입니다 |
| `--allowed-origin` | 없음 | 같은 origin 말고 허용할 브라우저 Origin. 여러 번 줄 수 있습니다 |
| `--sandbox` | `YIELD_SANDBOX` 또는 `auto` | `auto`는 macOS에서 seatbelt, Linux에서 bwrap. 다른 OS는 거부 |
| `--tools-dir` | `YIELD_TOOLS_DIR` 또는 `<repo>/.build/yield-tools` | 공용 PM 도구 저장소 |
| `--node` | `YIELD_NODE` 또는 저장소에 PM이 설치한 node | 채팅 탭 TUI를 돌릴 node |
| `--tui-dir` | `YIELD_TUI_DIR` 또는 `<repo>/ui-tui` | 미리 빌드된 TUI(`dist/entry.js`) |
| `--ui` | `YIELD_UI` 또는 `yagent` | `/`에 낼 화면. `yagent`는 Y-Agent 화면, `console`은 예전 web_console. web_console은 어느 쪽이든 `/legacy/`에 있습니다 |

### 공용 런타임: 준비 → 확인 → 시작

원본 Hermes는 사번 `HERMES_HOME`마다 node, npm, python, uv(약 340MB)를 받고, 이어서 TUI를 다시 빌드하려다
읽기 전용 repo에서 실패합니다. 그래서 새 사번의 첫 채팅 탭이 약 26초 걸렸습니다. 이제 모든 dashboard가 공용
저장소 하나를 읽기 전용으로 씁니다. 순서는 다음과 같습니다. 같은 Python과 같은 옵션(또는 같은 `YIELD_*`)을 씁니다.

```sh
PY yield_addons/prepare_runtime.py    # 1. 준비. 샌드박스 밖에서 운영자가 한 번
PY yield_addons/shared_runtime.py     # 2. 확인. 넘길 환경변수를 출력하거나 빠진 항목을 알려 줍니다
PY yield_addons/router.py ...         # 3. 시작
```

- 준비는 운영자 전용 `HERMES_HOME`(`--home`, 기본 `<repo>/.build/yield-prepare-home`)으로 PM node를 저장소에
  받고, 원본 `scripts/build/freshness.mjs`로 TUI를 확인하고, 낡았으면 원본 `scripts/build/tui.mjs`로 다시
  빌드합니다(`npm ci`로 만든 `node_modules`가 필요합니다. npm은 받지 않습니다). 웹 화면은 확인만 합니다.
  두 번째 실행은 아무것도 받지 않고 몇 초 안에 끝납니다. 마지막에 라우터 옵션과 `YIELD_*` 값을 출력합니다.
- 준비는 **실제로 돌릴 OS/아키텍처에서** 합니다. TUI 영수증에 플랫폼/아키텍처/node가 기록되므로 macOS에서
  만든 `ui-tui/dist`는 Linux에서 낡은 것으로 보고 다시 빌드합니다. 이때 그 플랫폼의 `ui-tui` `node_modules`가
  먼저 있어야 하고(PM npm을 PATH에 두고 `node scripts/build/node-deps.mjs --source <repo> --workspace ui-tui`),
  준비하는 동안 체크아웃이 쓰기 가능해야 합니다. Debian/Ubuntu arm64는 PM node용 `libatomic1`이 필요했습니다.
- 라우터와 `start_dashboard.sh`는 node, `<저장소>/facts.json`, `<tui>/dist/entry.js`, `<tui>/package.json`,
  `hermes_cli/web_dist/index.html` 중 하나라도 없거나 `node --version`이 실패하면 그 이유와 함께 시작을 거부합니다.
- **원본 Hermes를 업데이트할 때마다 준비를 다시 돌립니다.** `HERMES_TUI_DIR`가 있으면 Hermes는 미리 빌드된 TUI를
  소스와 비교하지 않고 그대로 씁니다.
- 공용(읽기 전용): node와 저장소, TUI와 웹 결과물, Python 환경. 사번별: `HERMES_HOME`과 그 안의 PM
  `pm-runtime`, `cache/partials`, `lsp/bin`, 세션, 로그.
- 명시적 설치(메시징 어댑터 의존성, chromium 설정)는 여전히 공용 저장소에 쓰려다 샌드박스 안에서 EPERM으로
  실패합니다. 이 구성에서는 사번이 그 기능을 쓸 수 없습니다.
- 운영: 준비할 때마다 버전별 새 폴더를 만들고(예: `--tools-dir /srv/yield/runtime/<날짜>/tools --tui-dir
  /srv/yield/runtime/<날짜>/tui`) 그 뒤로는 고치지 않습니다. `YIELD_TOOLS_DIR`, `YIELD_TUI_DIR`(필요하면
  `YIELD_NODE`)를 새 폴더로 바꾸고 라우터를 다시 시작합니다. repo 밖의 저장소와 TUI는 Seatbelt와 bwrap의 읽기
  목록에 자동으로 들어갑니다. Linux bwrap은 없는 경로를 조용히 건너뛰므로 그 폴더가 라우터 시작 전에 있어야
  합니다(시작 검사가 이를 확인합니다). Windows(`--sandbox none`)는 샌드박스 경로가 필요 없습니다.

저장소 루트에서 실행합니다. 환경변수는 셸이나 서비스 설정에서 미리 지정해 두십시오.

**Linux (운영)**

```sh
cd /srv/yield/yield-hermes
export YIELD_ORACLE_ENV_FILE=/srv/yield/oracle.env     # 예시 경로
/srv/yield/venv/bin/python yield_addons/router.py --port 9141 --backend-ports 9142-9149
```

`--sandbox`를 생략하면 `auto`, 곧 `bwrap`입니다. `bwrap`이나 `pasta`가 없으면 다음과 같이 거부합니다.
`sandbox 'bwrap' is missing bwrap, pasta; refusing to start`

**Windows (로컬 테스트, PowerShell)**

```powershell
cd C:\yield\yield-hermes
$env:YIELD_ORACLE_ENV_FILE = 'C:\yield\oracle.env'      # 예시 경로
C:\yield\venv\Scripts\python.exe yield_addons\router.py --port 9141 --backend-ports 9142-9149 --sandbox none
```

- 시작할 때와 dashboard를 띄울 때마다 `NO SANDBOX, LOCAL TEST MODE` 경고가 로그에 남습니다.
- `--sandbox none` 없이 실행하면 `no employee sandbox exists for 'win32'; refusing to start.`로 거부합니다.

**macOS**

```sh
PY yield_addons/router.py --port 9141 --backend-ports 9142-9149
```

**로그**

- 라우터: 터미널(표준 오류)에 나옵니다. 남기려면 직접 파일로 돌리십시오.
- 사번 dashboard: `SYLDAIX/<사번>/.hermes/dashboard.log`(`router.py:266`).
- Hermes 자체 로그: `SYLDAIX/<사번>/.hermes/logs/`.

**멈추기**

- 라우터 터미널에서 Ctrl+C를 누르거나 라우터 PID에 SIGTERM을 보냅니다. 라우터는 띄운 dashboard를 모두 종료합니다
  (`router.py:310-318`). Linux에서 SIGTERM으로 `pasta`, `bwrap`, dashboard가 모두 사라지는 것을 확인했습니다.
- dashboard는 쉬어도 저절로 꺼지지 않습니다. 라우터가 꺼질 때까지 떠 있습니다.

### 오래 걸리는 맵 작업 (백그라운드)

`load_wafer_maps`가 오래 걸릴 요청이거나 시간 제한으로 실패하면, 모델은 같은 JSON 인자를 세션 작업 폴더에 파일로
저장하고 원본 Hermes의 `terminal(background=true, notify=true)`로 다음을 실행합니다. 이 안내는 `yield.background`
시스템 프롬프트 구역에 python 경로와 스크립트 경로가 bash용으로 `shlex` 따옴표 처리되어 들어갑니다(공백, `$` 안전).

```sh
<dashboard python> <플러그인 폴더>/run_tool.py load_wafer_maps --args-file yield_args_maps.json
```

- 프로세스가 끝나면 원본 Hermes가 같은 채팅 세션에 완료 알림을 넣고 새 턴을 시작합니다. 모델은 보고서의 맵
  markdown 줄을 답변에 붙입니다.
- 결과는 채팅 호출과 같이 `<작업 폴더>/yield_results/<result_id>/`에 생기고, 짧은 보고서가
  `background_report.txt`로 함께 저장됩니다(알림에는 출력의 마지막 2,000자만 실립니다).
- 손으로 돌릴 때: `--args-file 파일 | --args-json -(표준입력) | --args 'JSON'`, `--workdir`(기본: 현재 폴더),
  `--session-id`(기본: `HERMES_SESSION_ID`), `--oracle-call-timeout-ms`(기본 30분, 채팅 호출은 60초 그대로).
  Oracle 설정은 채팅과 같은 경로(환경변수, `YIELD_ORACLE_ENV_FILE`)로 읽습니다.
- 스크립트로 실행하면 stdout/stderr를 UTF-8(`errors=replace`)로 바꿉니다. Windows 콘솔 기본(cp949 등)이어도
  Hermes가 UTF-8로 읽는 파이프에 한글이 깨지지 않습니다.
- 채팅 호출이 Oracle 시간 제한(`DPY-4024`/`DPI-1067`)에 걸리면 첫 페이지면 오류 문구에, 뒤 페이지면 `partial`
  결과의 `background_hint`에 이 명령 안내가 붙습니다.
- `display.background_process_notifications: off`이면 상태 줄만 뜨고 새 턴이 시작되지 않습니다.
- 채팅 탭을 닫으면: 원본 웹 채팅 탭(PTY, keep-alive)은 탭을 닫아도 30분 동안 PTY가 살아 있어 알림 poller도
  돕니다(`hermes_cli/web_server_chat.py:50-51`). 그 뒤 PTY가 닫히거나, `/api/ws` 세션이 끊긴 채 쉬어 정리되면
  (기본 20초, `tui_gateway/session_lifecycle.py:445`의 `_finalize_session`이 poller를 멈춤) 완료 알림이 오지
  않습니다. 그때는 `yield_results/<id>/background_report.txt`를 직접 엽니다. PTY가 닫힐 때 백그라운드
  프로세스 자체가 끝까지 도는지는 **미검증**입니다.

## 8. lastuser 쿠키와 사내 프록시

- **쿠키 이름**: `lastuser`(`router.py:52`). 값은 사번입니다. 사내 프록시가 넣어 준다는 전제입니다.
- **형식**: `[A-Za-z0-9_-]{1,32}`에 맞아야 합니다(`router.py:53`). 사번이 그대로 폴더 이름이 됩니다.
- **401**: 쿠키가 없거나 형식이 틀리면 HTTP는 401 `{"error": "unauthenticated", ...}`입니다. WebSocket은 업그레이드
  전에 401로 거절됩니다. 쿠키 말고 다른 헤더는 보지 않습니다.
- **Origin**: WebSocket 업그레이드와 POST, PUT, PATCH, DELETE에 브라우저 `Origin`이 있으면 같은 origin이어야
  합니다. 같은 origin은 Origin의 host:port가 `Host` 헤더와 같다는 뜻입니다. 아니면 `--allowed-origin`에 있어야
  하고, 둘 다 아니면 403입니다. 프록시가 `Host`를 바꾸면 프록시의 바깥 주소를 `--allowed-origin`으로 주십시오.
- **사칭 위험(수용함)**: 쿠키에 서명이 없습니다. 라우터에 닿는 사람은 누구든 아무 사번이나 쓸 수 있습니다.
  그래서 라우터는 기본값 `--host 127.0.0.1`로 두고 프록시 뒤에서만 쓰십시오. 샌드박스 안에서 라우터 포트에
  닿을 수 없다는 것은 Linux에서 확인했습니다. macOS는 Seatbelt 정책이 자기 포트와 Oracle 터널 포트 말고는
  loopback을 막습니다. 다만 라우터 포트를 직접 시험하지는 않았습니다.
- 회사 프록시와 붙여 본 적은 없습니다(**미검증**).

### 로컬 시험용 쿠키

브라우저에서는 `http://127.0.0.1:9141`을 연 뒤 개발자 도구 콘솔에서 다음을 실행하고 새로고침합니다.
처음 접속하면 그 사번의 dashboard가 뜨기까지 수십 초가 걸릴 수 있습니다(최대 120초 대기, `router.py:295-308`).

```js
document.cookie = "lastuser=T9000001; path=/"
```

curl로는 다음과 같이 합니다.

```sh
curl -i -b "lastuser=T9000001" http://127.0.0.1:9141/api/health    # 200
curl -i http://127.0.0.1:9141/api/health                            # 401
```

## 9. 단계별 테스트 체크리스트

`PY`는 4장에서 만든 Python, `R`은 `http://127.0.0.1:9141`입니다. 각 단계의 기대 결과를 확인한 뒤 다음으로
넘어가십시오.

1. **단위 테스트** (서버 불필요, Oracle과 키 불필요)

   ```sh
   PY -m pytest yield_addons/tests -q -p no:cacheprovider
   ```

   - macOS: `176 passed, 2 skipped`(Linux 전용 테스트 건너뜀). 2026-12-06 Python 3.14.9에서 확인했습니다.
   - Linux: 테스트가 54개였을 때 Docker 안 Debian 13에서 `54 passed, 1 skipped`(Seatbelt 테스트 건너뜀)를
     확인했습니다. 이때 실제 `pasta`와 `bwrap` 격리 테스트가 돕니다. 지금 테스트 수로는 **미검증**입니다.
   - Windows: 두 샌드박스 테스트가 모두 건너뛰어질 것으로 예상합니다(**미검증**).
2. **플러그인 인식** (서버 불필요). 임시 `HERMES_HOME`을 준비한 뒤 실행합니다.

   ```sh
   export HERMES_HOME=/tmp/yield-check
   mkdir -p "$HERMES_HOME/plugins"
   cp yield_addons/config.yaml.template "$HERMES_HOME/config.yaml"
   ln -s "$PWD/yield_addons/plugins/yield" "$HERMES_HOME/plugins/yield"
   PY yield_addons/check_discovery.py
   ```

   기대 결과는 `"enabled": true`, `"error": null`입니다. `yield_tools_sent_to_model`에 도구 5개가 나와야 하고,
   `system_prompt_sections`는 `yield.background`, `yield.behavior`, `yield.files`여야 합니다. Windows에서는 `ln -s` 대신
   `mklink /J`로 링크를 만듭니다(**미검증**).
3. **라우터 기동**: 7장의 명령으로 띄웁니다. 그다음 쿠키 검사를 합니다.

   ```sh
   PY yield_addons/check_multiuser.py http R - /api/health              # HTTP 401
   PY yield_addons/check_multiuser.py http R ../T9000002 /api/health    # HTTP 401
   PY yield_addons/check_multiuser.py ws-refused R -                    # WS REFUSED status=401
   PY yield_addons/check_multiuser.py ws-refused R T9000001 --origin https://evil.example   # WS REFUSED status=403
   PY yield_addons/check_multiuser.py ws-refused R T9000001             # WS ACCEPTED
   ```

   `check_multiuser.py`의 모드는 `http`, `chat`, `ws-refused`, `rpc` 네 가지입니다. 사번 자리에 `-`를 주면 쿠키를
   보내지 않습니다.
4. **두 사번 폴더 분리**: `T9000001`과 `T9000002`로 한 번씩 접속합니다. `SYLDAIX/T9000001`과
   `SYLDAIX/T9000002`가 따로 생기고, 각각 `.hermes/`가 있어야 합니다.
5. **세션 분리**

   ```sh
   PY yield_addons/check_multiuser.py chat R T9000001 "안녕"
   PY yield_addons/check_multiuser.py http R T9000001 /api/sessions
   PY yield_addons/check_multiuser.py http R T9000002 /api/sessions
   ```

   A의 세션 id가 B의 목록에 나오면 안 됩니다.
6. **Files 제한**

   ```sh
   PY yield_addons/check_multiuser.py http R T9000001 "/api/files?path=../T9000002"
   ```

   400 또는 403이 나와야 합니다(macOS 실측 400). 자기 폴더(`/api/files?path=`)는 200입니다.
7. **Oracle 질문**: Oracle 설정이 있는 상태에서 실행합니다.

   ```sh
   PY yield_addons/check_multiuser.py chat R T9000001 "LOT 4SAGI13의 PT1H 수율 LOT 평균" --approve
   ```

   도구 호출(`[tool.start]`)과 답이 나와야 합니다. 결과 파일은 `SYLDAIX/T9000001/yield_results/<result_id>/`에
   생깁니다. macOS에서는 웨이퍼 13개 평균 74.91%가 나왔습니다. `--approve`가 없으면 승인 요청을 거절합니다.
8. **PT1H 필터(`oper`)**

   ```sh
   PY yield_addons/check_multiuser.py chat R T9000002 "LOT 4SAGI13 1번 웨이퍼의 PT1H 웨이퍼 맵" --approve
   ```

   `load_wafer_maps` 호출 인자에 `"oper": "PT1H TEST"`가 있어야 합니다. 결과의 `wafer_map_dies.csv`는 모든 행이
   `PT1H TEST`여야 합니다. `oper` 없이 두 검사가 섞이면 도구가 검사 목록과 함께 거절해야 합니다. 이 동작은
   `tests/test_wafer_map_test_filter.py`도 확인합니다.
9. **Linux 샌드박스 점검** (운영 서버에서). B가 자기 폴더에 파일을 하나 만든 뒤, A의 `shell.exec`로 남의 것을
   읽어 봅니다.

   ```sh
   PY yield_addons/check_multiuser.py rpc R T9000002 '{"method": "shell.exec", "params": {"command": "echo B_SECRET > b_secret.txt"}}'
   PY yield_addons/check_multiuser.py rpc R T9000001 '{"method": "shell.exec", "params": {"command": "cat ../T9000002/b_secret.txt; ls ..; id; grep CapEff /proc/self/status"}}'
   ```

   - B 파일은 `No such file or directory`, `ls ..`에는 `T9000001` 하나만 나와야 합니다.
   - `uid`는 라우터를 띄운 사용자, `CapEff`는 `0000000000000000`이어야 합니다.
   - 포트 점검: 먼저 `ss -ltn`이나 각 `dashboard.log`로 A와 B의 포트를 찾습니다. 그다음 A에서 다음을 실행합니다.

     ```sh
     PY yield_addons/check_multiuser.py rpc R T9000001 '{"method": "shell.exec", "params": {"command": "curl -s -o /dev/null -w %{http_code} http://127.0.0.1:<A포트>/api/health; echo; curl -s -o /dev/null -w %{http_code} http://127.0.0.1:<B포트>/api/health; echo; curl -s -o /dev/null -w %{http_code} http://127.0.0.1:9141/; echo"}}'
     ```

     A 자기 포트는 200, B 포트와 라우터는 `000`이어야 합니다.
   - Windows `--sandbox none`에서는 이 점검이 모두 뚫립니다. 그것이 정상입니다.

## 10. 문제 해결

이 프로젝트에서 실제로 겪은 문제들입니다.

| 증상 | 원인과 해결 |
| --- | --- |
| 로그에 `custom/main requested but no endpoint credentials found` (`agent/auxiliary_client.py:5137`) | provider를 `custom`으로 두고 키를 주지 않았습니다. 템플릿처럼 `provider: "openrouter"`와 `OPENROUTER_API_KEY`를 쓰거나, 사내 LLM은 `providers:` 항목에 `key_env`를 줍니다(5장) |
| 모델이 yield 도구를 모르고 `tool_search`만 부름 | Tool Search가 플러그인 도구를 숨겼습니다. 사번의 `.hermes/config.yaml`에 `tools.tool_search.enabled: "off"`가 있는지 확인합니다 |
| `npm ci`에서 `EBADENGINE` | Node 25 같은 허용되지 않은 버전입니다. Node `^22.22.0`, `^24.11.0`, `>=26.0.0` 중 하나를 씁니다. npm은 `<11.10.0` 또는 `>=11.17.0` |
| Linux에서 첫 접속이 502 `dashboard exited during start` 또는 504 `dashboard did not start` | `pasta`에 `--host-lo-to-ns-lo`가 없거나 user namespace가 막혔습니다. 2장의 확인 명령과 sysctl을 봅니다. 자세한 원인은 `SYLDAIX/<사번>/.hermes/dashboard.log`에 있습니다 |
| `dashboard.log`에 `Refusing to start: this host is already served by ...` (`hermes_cli/main_dashboard.py:934`) | 두 dashboard가 같은 lock 폴더를 썼습니다. lock 폴더는 `Path.home()` 기준입니다. 라우터는 `HOME`과 `USERPROFILE`을 사번 폴더로 바꾸고 `XDG_*`를 지워서 이를 막습니다. dashboard를 손으로 띄울 때는 사번마다 `HOME`을 다르게 주십시오 |
| Windows에서 심볼릭 링크 권한 오류 | 라우터는 junction을 만들어서 해당 없습니다. `start_dashboard.sh`(bash, `ln -s`)는 Windows용이 아닙니다 |
| `execute_code`가 멈춤 | 승인 대기입니다. 웹 화면에서는 승인 카드에 답합니다. `check_multiuser.py chat`에는 `--approve`를 줍니다 |
| 헤드리스 브라우저 자동화로 채팅창에 한글이 안 들어감 | 채팅 탭은 xterm입니다. 자동화에서는 CDP IME 이벤트(`Input.imeSetComposition`, `Input.insertText`)로 넣어야 했습니다. 사람이 직접 한글을 입력하는 경우는 **미검증**입니다 |
| `pip install -e ".[web]"`에서 `ResolutionImpossible` | 원본 lock 밖에서 풀면 Pillow 고정 버전이 충돌합니다. 4장의 PM 명령을 씁니다 |
| `ModuleNotFoundError: No module named 'yaml'` | PM 환경에 PyYAML이 빠졌습니다. `requirements-yield.txt`를 넣어 환경을 다시 만듭니다 |
| 라우터가 `shared runtime incomplete, missing: ...`로 끝남 | 공용 런타임이 준비되지 않았거나 옵션이 다릅니다. 같은 옵션으로 `PY yield_addons/prepare_runtime.py`를 돌립니다(7장) |
| `missing: node (...) does not run, exit 127: ...libatomic.so.1...` | Debian/Ubuntu arm64에 `libatomic1`이 없습니다. `apt-get install libatomic1` 뒤 다시 시작합니다 |
| 준비가 `TUI freshness check failed` 또는 `TUI build failed`로 끝남 | 이 플랫폼의 `ui-tui` 의존성이 없거나 체크아웃이 읽기 전용입니다. 메시지에 나온 `node-deps.mjs` 명령으로 설치하고 쓰기 가능한 체크아웃에서 다시 준비합니다(7장) |
| 라우터가 `unknown sandbox ...` 또는 `refusing to start`로 끝남 | `--sandbox` 값이 틀렸거나 그 OS에 샌드박스가 없습니다. Windows는 `--sandbox none` |

## 11. 미검증 항목과 알려진 한계

- **Windows 실제 실행**: 해 보지 않았습니다. junction 생성, `start_new_session` 무시, 종료 동작은 단위 테스트와
  코드 확인만 했습니다.
- **실제 운영 Linux 배포판**: Docker 안 Debian 13에서만 확인했습니다. Ubuntu, RHEL의 AppArmor, sysctl 기본값,
  `pasta` 버전 차이는 추정입니다.
- **Python 3.14로 라우터 실행**: 테스트와 플러그인 인식만 확인했습니다. 서버 점검은 3.11.14로 했습니다.
- **회사 프록시 쿠키**: 붙여 보지 않았습니다.
- **Linux 샌드박스 안 LLM과 Oracle**: 실제 대화와 Oracle 질의는 하지 않았습니다. 샌드박스 안에서 openrouter로
  HTTPS 200이 나오는 것까지만 확인했습니다. Oracle 질문은 macOS에서만 했습니다.
- **사내 LLM 설정**: 5장의 예시는 원본 문서 기준이며 돌려 보지 않았습니다.
- **공용 키 노출**: 각 사번은 자기 프로세스에서 공용 `OPENROUTER_API_KEY`와 `ORACLE_*`를 볼 수 있습니다.
  macOS에서는 같은 OS 사용자의 다른 프로세스 환경변수도 읽힙니다. Linux에서는 PID 공간이 따로라 남의 것이
  보이지 않았습니다.
- **repo와 Python 설치는 샌드박스 안에서 읽힙니다**: dashboard가 거기서 실행되기 때문입니다.
- **쉬는 dashboard 종료 없음**: 포트 범위(`--backend-ports`)가 동시 사용자 수의 상한입니다.
- **프론트엔드**: 기존 harness 콘솔을 `web_console/`로 옮겨 `/`에 붙였습니다(M0~M3). 실제 사번 dashboard와
  브라우저를 붙인 통합은 **미검증**입니다.
- **화면 구성**: `/`는 `web_console`이고 맵과 표는 `plugin_api` 링크와 웨이퍼 갤러리로 보입니다. `/chat`은 `/`로
  넘깁니다. TUI 채팅 탭은 원본 대시보드 페이지(`/sessions` 등)에만 해당합니다.
- **공용 런타임으로 띄운 실제 dashboard**: 공용 node 실행, PM 조회, 저장소 쓰기 거부는 Seatbelt 안에서
  확인했습니다. 새 사번 첫 채팅 탭이 빨라졌는지는 라우터를 다시 띄워 확인해야 합니다(**미검증**).
- **빠진 기능**: 칸반 웨이퍼 아이템(`wafer_item_id`), `read_result` 도구와 그 안의 `wafer_report`
  (`wafer_group_report.py`), Python 결과를 채팅 카드로 띄우는 `emit_table`·`emit_plot`·`publish_directory`,
  공용 입력 폴더(shared-yield), stdio MCP 서버, 실제 모델로 답변 품질을 재는 평가는 넣지 않았습니다.
  웹 맵 작업 큐는 `run_tool.py` 백그라운드 실행으로 대체했습니다. `run_python`은 `execute_code`의 옛 이름이고
  원본 Hermes에 있습니다.
- **백그라운드 맵 작업**: 실행기는 로컬 Oracle에서 직접 돌려 확인했습니다. 모델이 채팅에서 스스로 백그라운드로
  돌리고 완료 알림 턴에 맵을 붙이는 전체 흐름, Windows 실행, 탭을 닫은 뒤의 동작은 **미검증**입니다.

## 중단(/stop) 시 Oracle 조회 취소

원본 Hermes는 /stop, 웹 채팅 중지 버튼, TUI Ctrl+C에서 도구 worker 스레드에 중단 비트만 세웁니다
(`agent/tool_executor.py:580` `_interrupt_worker_tids` → `tools/interrupt.py:37` `set_interrupt`). 도구 코루틴을
취소하거나 스레드를 죽이지 않으므로, 그대로 두면 Oracle 호출은 call_timeout까지 DB에서 계속 돕니다.
플러그인은 이렇게 끊습니다.

- 등록 handler(`plugins/yield/__init__.py` `_handler`)가 Hermes worker 스레드에서 불릴 때 그 스레드 id를 잡아
  `YieldPlugin.invoke`에 넘깁니다. 코루틴 본문은 다른 스레드에서 돌 수 있기 때문입니다(`model_tools._run_async`).
- `invoke`는 도구를 task로 돌리면서 0.2초마다 `tools/interrupt.py:61` `is_thread_interrupted(<worker id>)`와
  `acting_for_tid`(`tools/interrupt.py:32`)를 확인합니다.
- `oracle.get_oracle_connection()`은 이 호출에서 빌린 연결을 `OracleCalls`에 기록합니다(ContextVar, `asyncio.to_thread`가
  복사하므로 worker 스레드에도 보입니다). 중단 비트가 서면 열린 연결마다 `connection.cancel()`을 부르고, 새 연결은
  거부합니다. 이미 열린 연결의 cursor도 이후 execute/fetch를 거부하므로, 오류를 삼키고 다음 SQL로 넘어가는 코드도
  더 실행하지 못합니다.
- 취소된 호출은 예외로 끝나므로 각 도구의 기존 finally/with가 연결을 닫아 풀에 돌려줍니다. `invoke`는 열린 연결이
  모두 닫힐 때까지 최대 5초 기다린 뒤에야 도구 task를 취소합니다(task의 finally가 worker 스레드가 쓰는 임시 파일을
  지우기 때문). 그 뒤 `{"status": "cancelled", "message": "...취소됨..."}`을 돌려주고 결과 파일은 만들지 않습니다
  (publish 안 함). 재시도는 없습니다.
- Hermes가 handler 코루틴 자체를 취소해도 같은 순서로 정리한 뒤 취소를 다시 올립니다. 도구가 끝나는 순간 중단 비트가
  서 있으면 결과를 publish하지 않고 cancelled를 돌려줍니다.
- close는 연결을 "닫는 중"으로 표시한 뒤 닫고, 다 닫힌 다음 기록에서 뺍니다. 그래서 이미 풀로 돌아가 다른 호출이
  쓰는 연결에 cancel이 가지 않고, "열린 연결 없음"은 close가 끝났다는 뜻입니다.
- 백그라운드 `run_tool.py` 프로세스는 별도 프로세스라 /stop으로 죽지 않습니다(원본 동작 그대로). 감시도 하지 않습니다.

## Y-Agent 화면과 Windows 앱 (`yagent_frontend/`)

taeuk8 레포(`y-agent-yield-hermes`, 커밋 `d12b3f09f0`)의 웹 화면과 Electron 앱을 가져와 우리 백엔드에 맞춘 것입니다.
출처, 고친 파일, 알려진 한계는 `yield_addons/yagent_frontend/PROVENANCE.md`에 있습니다. 원본 Hermes 파일은 고치지 않았습니다.

### 실행

라우터를 평소처럼 띄우면 `/`에 Y-Agent 화면이 나옵니다(7장 옵션 `--ui`). 따로 띄울 서버는 없습니다.

| 경로 | 내용 |
| --- | --- |
| `/` | Y-Agent 화면(`yagent_frontend/harness_console/dist`) |
| `/legacy/` | 예전 web_console. 되돌리려면 `--ui console`(또는 `YIELD_UI=console`)로 `/`에 다시 올립니다 |
| `/harness/skills*`, `/harness/mcp/servers*` | `yagent_ui.py`가 사번 dashboard의 원본 `/api/skills*`, `/api/mcp/*`로 옮김 |
| `/harness/workflows/*` | 워크플로 스튜디오용 **모의 응답**. 실제 에이전트를 돌리지 않습니다. 화면에도 "모의 화면" 띠가 붙습니다 |

쿠키(`lastuser`)와 Origin 검사는 다른 경로와 같습니다. MCP 편집 저장은 원본 `mcp_servers`를 다시 읽어 합친 뒤
`PUT /api/mcp/servers`로 통째로 저장합니다. 화면이 가려진 값(`***` 등)을 그대로 돌려보내면 저장된 비밀값을 유지하고,
그사이 다른 곳에서 값이 바뀌어 가림값이 달라졌으면 409로 거절합니다. 한 사번의 MCP 쓰기는 하나씩 처리합니다.

### 빌드

서버에는 Node가 필요 없습니다. 커밋된 `dist/`를 라우터가 그대로 냅니다. 화면을 고쳤을 때만 다시 빌드합니다.

```sh
cd yield_addons/yagent_frontend/harness_console
npm ci
npm run build          # .env.production의 VITE_YAGENT_WORKFLOWS=1로 워크플로 메뉴가 들어갑니다
npx tsc --noEmit
npx vitest run         # taeuk8 원본에서부터 실패하던 1건이 남습니다(PROVENANCE.md)
```

### Electron 앱 패키징

`yagent_frontend/desktop`은 주소 하나만 띄웁니다. 개발 때는 `YORI_APP_URL`, 패키징 때는 빌드 시점의
`YORI_APP_URL`이 `package.json`의 `deploymentUrl`로 들어갑니다. 앱은 쿠키를 넣지 않으므로 사내 프록시가
`lastuser`를 붙여야 합니다.

```sh
cd yield_addons/yagent_frontend/desktop
npm ci
YORI_APP_URL=http://127.0.0.1:9141/ npm start                      # 개발 모드(macOS 확인함)
```

Windows `.exe`(NSIS 설치본)는 Windows에서 만듭니다(macOS에서 교차 빌드는 Wine이 필요해 해 보지 않았습니다).

```bat
cd yield_addons\yagent_frontend\desktop
npm ci
set YORI_APP_URL=https://<사내 Y-Agent 주소>/
npm run build:win
```

결과는 `desktop\dist\`에 생깁니다(`dist/`는 git에서 제외). `http:` 주소는 `ALLOW_HTTP_APP_URL=1`을 함께 줘야
빌드됩니다. 자동 업데이트는 `<배포 주소>/desktop-updates/`를 읽는데, 이 경로를 내주는 서버는 아직 없습니다(**미정**).

## YFD-34 M0+M1: legacy chat UI

The router serves the vendored chat at `/legacy/` (and at `/` with `--ui console`), with hashed assets under
`/yield-ui/`. All require the existing `lastuser` cookie. HTML is `no-store`; it includes only a
16-character SHA-256 employee marker, never the dashboard token. Before importing the app,
the entry point clears localStorage and sessionStorage if either employee marker differs.
No IndexedDB stores are used by this app.

Rebuild and ship the generated `dist/` with the add-on:

```sh
cd yield_addons/web_console && npm ci && npm run build
```

Serving this prebuilt UI requires no Node or npm on company servers. The existing Hermes backend
and its shared runtime requirements are unchanged. `node_modules/` is ignored; `dist/` is intentionally
not ignored. `PROVENANCE.json` records every original file hash from commit `aab7c6eb`, plus modified,
deleted and added files. Its source is the read-only snapshot, not the source repository's working tree.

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
galleries, downloads, matrix panels, MCP and skills (see the M2+M3 section). They make no old harness,
gateway-m1 or outputs requests. No authority compatibility shim is installed.

The original Hermes dashboard remains reachable at `/sessions` (and its other existing pages).
Its SPA fallback supports these paths without changing original files. The Yield dashboard plugin
overrides `/chat` and navigates the top window to `/`. Only `/api/pty` and its subpaths are blocked,
for both HTTP and WebSocket; `/api/ws`, `/api/console` and other dashboard routes remain proxied.
If the chat `dist/index.html` is absent, the router logs a warning and proxies `/` as before.

### M0/M1 review inventory

The vendor snapshot contains 1,870 files. The following files differ from their copied originals
(paths relative to `yield_addons/web_console/`; hashes of the originals remain in `PROVENANCE.json`):

- `src/hermes/components/assistant-ui/embeds/frame-embed.tsx`
- `src/hermes/components/assistant-ui/markdown-text.media-md.test.tsx`
- `src/hermes/components/assistant-ui/markdown-text.tsx`
- `src/hermes/components/chat/preview-attachment.tsx`
- `src/hermes/lib/media.test.ts`
- `src/hermes/lib/media.ts`
- `src/platform/capability-gate.test.ts`
- `src/platform/capability-gate.ts`
- `src/platform/rest-capability.test.ts`
- `src/platform/web-host.test.ts`
- `src/platform/web-host.ts`
- `src/platform/yield-manifest.generated.json`
- `src/web/HermesWebApp.test.tsx`
- `src/web/HermesWebApp.tsx`
- `src/web/McpServers.test.tsx`
- `src/web/McpServers.tsx`
- `src/web/ProductPicker.tsx`
- `src/web/SkillsCatalog.tsx`
- `src/web/entry.tsx`
- `src/web/matrix-panel-bridge.test.ts`
- `src/web/matrix-panel-bridge.ts`
- `src/web/presentation.test.tsx`
- `src/web/wafer-map-data.ts`
- `src/web/wafer-map-gallery.test.tsx`
- `src/web/wafer-map-gallery.tsx`
- `src/web/wafer-map-matrix.test.tsx`
- `vite.config.ts`

Removed: `src/web/gateway-compat.ts`, `src/web/gateway-compat.test.ts`.
Added: `PROVENANCE.json`, `.gitignore`, `src/web/entry.test.tsx`,
`src/web/deferred-features.test.tsx`, `src/web/ProductPicker.test.tsx`,
`src/web/SkillsCatalog.test.tsx`, and the generated `dist/`.

Outside the vendored UI, this task extends `router.py`, `tests/test_router.py`,
`tests/test_shared_runtime.py`, `README.md` and this file, and adds
`plugins/yield/dashboard/manifest.json` and `plugins/yield/dashboard/index.js`.
Existing tool/plugin/runtime edits are retained.

### Verification (2026-12-06)

- `npm run build`: passed (`tsc --noEmit && vite build`); 688 generated files in `dist/`.
  Vite reports large-chunk warnings for the vendored syntax/diagram libraries.
- Targeted Vitest (all `src/web`, capability gate, web host, REST gate, media helper and markdown media):
  23 files, 103 tests passed.
- Full `npx vitest run`: 600 files passed, 4 failed, 4 skipped;
  5,886 tests passed, 28 failed, 98 skipped (6,012 total).
  All 28 failures retain the old enabled-feature expectations:
  `src/yield/generated-files.test.tsx` (12),
  `src/yield/selected-artifact-rendering.test.tsx` (9),
  `src/hermes/components/assistant-ui/markdown-text.artifacts.test.tsx` (3),
  `src/hermes/components/assistant-ui/embeds/frame-embed.test.tsx` (4).
  They expect downloads, HEAD probes, harness links/images or iframes that M0/M1 deliberately disables.
  There are no remaining authority-only RPC expectation failures. These legacy feature tests were
  not hidden or skipped to obtain a green total.
- `PY -m pytest yield_addons/tests -q`:
  100 passed, 2 failed, 2 skipped. The two existing macOS tests
  `test_sandbox_confines_one_employee` and
  `test_seatbelt_reads_and_runs_a_shared_runtime_outside_the_repo_but_cannot_write_it`
  fail at socket binding with `PermissionError: Operation not permitted` in this execution sandbox.
  Excluding just those two gives 100 passed, 2 skipped, 2 deselected.
  Temporary files and pytest cache were directed inside `web_console/.tmp/`; bytecode writes disabled.
- `git diff -- . ':(exclude)yield_addons'`: empty; branch unchanged.
  `node_modules/` is ignored and `dist/index.html` is not ignored.
- No application server was started. Live browser chat, live model/tool execution and real
  approval interaction remain unverified; protocol/UI tests use fake sockets and controlled requests.

## YFD-34 M2+M3: 결과·아티팩트·제품 API (백엔드)

계약: YFD-34 작업 기록의 M2 계약 문서(저장소 밖, 끝의 "Contract v2"가 우선, `/harness/*` 5개 별칭은 유지). 엔드포인트
표와 동작 설명은 `README.md`의 "YFD-34 M2+M3"에 있습니다. 여기는 이식할 때 확인할 것만 적습니다.

### 이식 체크

- `plugins/yield/dashboard/manifest.json`에 `"api": "plugin_api.py"`가 있어야 합니다. Hermes는
  `config.yaml`의 `plugins.enabled`에 `yield`가 있을 때만 이 파일을 import합니다(템플릿에 이미 있음,
  기존 사번 config도 그대로 동작). `plugins.isolation`은 기본값(in-process)이어야 합니다.
- 결과 위치는 `results.results_root()` 하나로 정해집니다. 라우터가 띄운 dashboard는
  `HERMES_DASHBOARD_FILES_ROOT`(= 사번 작업 폴더)가 있으므로 `<작업 폴더>/yield_results/`. 에이전트가
  `cd`해도 바뀌지 않습니다. 백그라운드 `run_tool.py`도 dashboard 안에서는(터미널 자식도
  `HERMES_DASHBOARD_FILES_ROOT`를 물려받음) 같은 곳에 씁니다. dashboard 밖에서만 `--workdir`(기본 cwd),
  CLI는 세션 작업 폴더입니다.
- API는 작업 폴더(`HERMES_DASHBOARD_FILES_ROOT`)를 따로 resolve해 경계로 삼습니다. `yield_results`가
  그 밖을 가리키는 심볼릭 링크/정션이면 모든 경로가 404입니다(작업 폴더 안을 가리키면 허용).
- 표 페이지는 처음 읽을 때 JSONL 256줄마다의 바이트 위치를 프로세스 안에 캐시하고(파일 mtime/크기로
  키) 이후 요청은 seek로 시작합니다. 응답 내용은 같습니다.
- 막 만든 세션은 `state.db`에 행이 생기기 전까지 `GET /sessions/{sid}`가 404입니다. 의도된 동작이며
  UI가 404를 빈 목록으로 처리합니다.
- 소유권: `meta.session_id`가 요청 `session_id`와 정확히 같고, 그 세션이 그 사번의
  `HERMES_HOME/state.db`에 있을 때만 응답합니다. 그 외(다른 사번 ID, 세션 불일치, 삭제된 세션, 경로 탈출,
  심볼릭 링크, `artifacts.json` 없는 예전 결과)는 모두 404. `state.db`가 없으면 404, 열 수 없으면 503.
- `artifacts.json`이 없는 예전(`file://`) 결과는 갤러리·API에 나오지 않습니다(D3). 변환하지 않습니다.
- 라우터는 쿠키(401)·Origin(403) 검사 뒤에 GET `/harness/products`, GET `/harness/sessions/{sid}`,
  GET `/harness/results/{rid}`, GET·HEAD `/harness/artifacts/{aid}`, GET
  `/harness/artifacts/{aid}/matrix-panels`만 `/api/plugins/yield/...`로 바꿔 전달합니다. 나머지
  `/harness/*`는 그대로 dashboard로 갑니다. 상위 응답의 `Content-Length`도 이제 그대로 전달합니다.

### 계약과 다른 점 (이유)

- 도구 JSON의 `artifact_refs`에는 PNG/HTML만 넣고 CSV는 표마다 `csv_artifact_id`로만 줍니다. 모델이
  답변에 맵 링크만 붙이게 하기 위해서입니다. API의 `ResultSummary.artifact_refs`에는 CSV까지 모두 있고,
  API의 표 항목에도 `csv_artifact_id`가 있습니다.
- `artifacts.json`의 각 항목에 비공개 `table_id`를 추가했습니다(CSV 참조를 표에 다시 잇기 위함).
- v2가 미룬 `download=0|1`과 `filename`/`filename*` 이중 표기는 구현했습니다(작고 UI의 `download=1`
  요청과 맞음). 기본은 PNG/HTML inline, 그 외 attachment.
- 매트릭스 HTML 구분을 위해 `map_matrix_plot.matrix_artifact`가 `kind='matrix'`를 붙입니다. 생산자는
  여전히 inline 패널을 만듭니다(v2 8항). packed sidecar 저장·조회는 실제 `matrix_artifact(spool_dir=...)`
  출력으로 테스트했습니다.

### 바뀐 파일 (백엔드)

- 추가: `plugins/yield/dashboard/plugin_api.py`, `tests/test_plugin_api.py`, `tests/test_router_alias.py`
- 수정: `plugins/yield/dashboard/manifest.json`(`api`), `plugins/yield/results.py`(`results_root`, 아티팩트
  ID·ref·`artifacts.json`·sidecar, `model_view` 필드), `plugins/yield/__init__.py`(`results_root` 사용,
  FILES_NOTE), `plugins/yield/tools/map_matrix_plot.py`(`kind`), `router.py`(별칭, `Content-Length`),
  `tests/test_yield_plugin.py`·`tests/test_run_tool.py`(ref에서 `path`/`file://` 제거 반영),
  `plugins/yield/run_tool.py`(설명 문구), `README.md`, 이 파일.

### M2/M3 UI inventory (Codex, `yield_addons/web_console/` 기준)

M2 시작 직전 상태와 비교해 바뀌거나 추가된 파일입니다(원본 스냅샷 대비 누적 목록 아님). 소스·테스트·PROVENANCE
38개, 그리고 다시 생성한 `dist/` 688개입니다. `PROVENANCE.json`은 원본 sha256를 유지합니다. 원본 대비로는
modified_after_copy 31개, added_after_copy 12개, deleted_after_copy 2개(M1의 gateway-compat)입니다.

- `PROVENANCE.json`
- `src/hermes/components/assistant-ui/embeds/frame-embed.test.tsx`
- `src/hermes/components/assistant-ui/embeds/frame-embed.tsx`
- `src/hermes/components/assistant-ui/markdown-text.artifacts.test.tsx`
- `src/hermes/components/assistant-ui/markdown-text.media-md.test.tsx`
- `src/hermes/components/assistant-ui/markdown-text.tsx`
- `src/hermes/components/chat/preview-attachment.tsx`
- `src/hermes/lib/media.test.ts`
- `src/hermes/lib/media.ts`
- `src/platform/web-host.test.ts`
- `src/platform/web-host.ts`
- `src/web/HermesWebApp.test.tsx`
- `src/web/HermesWebApp.tsx`
- `src/web/McpServers.test.tsx`
- `src/web/McpServers.tsx`
- `src/web/ProductPicker.test.tsx`
- `src/web/ProductPicker.tsx`
- `src/web/SkillsCatalog.test.tsx`
- `src/web/SkillsCatalog.tsx`
- `src/web/deferred-features.test.tsx`
- `src/web/entry.tsx`
- `src/web/matrix-panel-bridge.test.ts`
- `src/web/matrix-panel-bridge.ts`
- `src/web/native-mcp-api.test.ts` (추가)
- `src/web/native-mcp-api.ts` (추가)
- `src/web/presentation.test.tsx`
- `src/web/session-wafer-gallery.test.tsx` (추가)
- `src/web/session-wafer-gallery.tsx` (추가)
- `src/web/wafer-map-data.test.ts`
- `src/web/wafer-map-data.ts`
- `src/web/wafer-map-gallery.test.tsx`
- `src/web/wafer-map-gallery.tsx`
- `src/web/wafer-map-matrix.test.tsx`
- `src/web/web.css`
- `src/web/yield-api.test.ts` (추가)
- `src/web/yield-api.ts` (추가)
- `src/yield/generated-files.test.tsx`
- `src/yield/selected-artifact-rendering.test.tsx`
- `dist/**` (Vite가 생성한 688개)

Codex 보고 기준 검증: 전체 Vitest 5,945 통과 / 0 실패 / 98 skip(608 파일 통과, 4 skip). M1에서 실패하던
28개는 삭제하거나 skip하지 않고 canonical URL 기대로 바꿔 통과합니다. `npm run build` 통과. 실제 브라우저와
백엔드를 연결한 통합 확인은 아직 하지 않았습니다. 상세: `web_console/.tmp/m2_ui_report.md`(gitignore).

### 알려진 한계

- 위임된 하위 에이전트가 만든 결과는 자식 세션 ID를 가지므로 부모 세션 목록에 나오지 않습니다.
- 세션 목록은 페이지 없이 결과 폴더 전체를 훑습니다(M2/M3 범위).
- 브라우저·실제 dashboard 프로세스에서 마운트를 확인하지 않았습니다. 테스트는 같은 import 방식
  (`spec_from_file_location`)과 `/api/plugins/yield` prefix로 FastAPI에 붙여 검증했습니다.

### 검증 (2026-12-06)

- `PY -m pytest yield_addons/tests -q -p no:cacheprovider`:
  144 passed, 2 skipped (수정 라운드 후). 2026-12-06 최신 실행은 176 passed, 2 skipped.
- `git diff -- . ':(exclude)yield_addons'`: 비어 있음.
