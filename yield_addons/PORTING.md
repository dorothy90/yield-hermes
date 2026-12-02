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
  `check_discovery.py`, `check_multiuser.py`(점검 스크립트), `tests/`가 있습니다.

## 2. 준비물

### 공통

- **Git**.
- **Python 3.14**. 원본 `CONTRIBUTING.md`는 Python 3.14만 지원합니다. `pyproject.toml`의 `requires-python`은
  `>=3.11,<3.15`이지만, 이 범위는 예전 설치본의 업데이트를 위한 것입니다. 실제 의존성은 모두
  `python_version >= '3.14'` 조건으로 묶여 있습니다.
  - 지금까지의 서버 점검(사번 분리, Oracle 질문, Linux 컨테이너)은 모두 Python 3.11.14로 했습니다.
  - Python 3.14에서는 4장의 설치 방법으로 테스트(54 passed, 1 skipped), `check_discovery.py`,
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
- 웹 화면의 채팅 탭은 `node ui-tui/dist/entry.js`를 PTY로 띄웁니다. 그래서 `node`가 샌드박스 안에서 보이는
  위치에 있어야 합니다. Linux는 `/usr` 아래(예: `/usr/bin/node`, `/usr/local/bin/node`), macOS는 `/Users`나
  `/private/tmp` 밖입니다. 홈 폴더의 nvm 설치본은 샌드박스 안에서 보이지 않습니다(추정, **미검증**).

### Windows (로컬 테스트)

- 샌드박스가 없습니다. 라우터는 `--sandbox none`(또는 환경변수 `YIELD_SANDBOX=none`)을 줄 때만 시작합니다.
- 이 모드에서는 모든 사번의 dashboard가 같은 OS 사용자로 갇히지 않고 돕니다. 서로의 폴더를 읽을 수 있습니다.
- 플러그인 링크는 심볼릭 링크 대신 디렉터리 junction으로 만듭니다(`router.py:223-225`). 관리자 권한이나 개발자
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

### git 원격에서 받기

원격 주소는 대환님이 정합니다. 아래 `<REMOTE_URL>`을 그 주소로 바꾸십시오.

```sh
mkdir -p /srv/yield && cd /srv/yield          # 예시 위치. Windows는 예: C:\yield
git clone --branch yield/original-plus-tools <REMOTE_URL> yield-hermes
cd yield-hermes
git log --oneline -2                           # 맨 아래가 원본 커밋 5894e750
```

- 브랜치 `yield/original-plus-tools`는 원본 `NousResearch/hermes-agent`의 커밋 `5894e750` 위에 커밋 하나를 더한
  것입니다.
- 원본 저장소: `https://github.com/NousResearch/hermes-agent.git`

### 오프라인으로 옮기기 (git bundle)

회사망에서 원격에 닿지 않으면 bundle 파일로 옮깁니다. 지금 PC에서 다음 중 하나를 만듭니다.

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

사번 폴더의 기본값은 repo의 **상위 폴더** 아래 `SYLDAIX`입니다(`router.py:161-164`). 예를 들면 다음과 같습니다.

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
| `PyYAML` (`import yaml`) | `router.py:38`. 원본 Hermes는 `ruamel.yaml`을 써서 PyYAML이 없습니다 |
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

라우터가 사번의 첫 요청 때 다음을 만듭니다(`router.py:211-228`).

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
  (`router.py:233-235`). 그래서 `COMPANY_LLM_API_KEY`를 라우터의 환경에 두면 됩니다.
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
| `YIELD_SANDBOX` | `router.py:378` | `--sandbox`의 기본값. `auto`, `seatbelt`, `bwrap`, `none` |
| `YIELD_USERS_ROOT` | `router.py:163` | 사번 폴더 루트. 기본은 `<repo 상위>/SYLDAIX` |
| `HARNESS_MAP_MATRIX_MAX_COORDINATES` | `plugins/yield/tools/map_matrix.py:163` | 선택. 누적 맵 매트릭스 좌표 상한. 기본 500000 |
| `HERMES_HOME`, `PORT`, `PYTHON` | `start_dashboard.sh:8-10` | 한 사람용 `start_dashboard.sh`에서만 씁니다. 라우터는 쓰지 않습니다 |

- 라우터는 시작할 때 `oracle_settings()`로 `ORACLE_*`를 한 번 읽어 각 dashboard 환경에 넣습니다
  (`router.py:177-182`, `:236`). `.env` 파일 자체는 샌드박스 안에서 보이지 않습니다.
- `ORACLE_DSN`이 `localhost`나 `127.0.0.1`을 가리키면(SSH 터널) 그 포트만 샌드박스 안에서 열립니다
  (`router.py:167-174`).

### 라우터가 dashboard마다 정하는 것 (지정하지 마십시오)

`HOME`, `USERPROFILE`, `HERMES_HOME`, `TMPDIR`, `TEMP`, `TMP`, `HERMES_DASHBOARD_SESSION_TOKEN`,
`HERMES_DASHBOARD_FILES_ROOT`, `PATH`(`router.py:237-240`). 라우터 환경의 `HERMES_*`, `YIELD_*`, `XDG_*`는
dashboard로 넘기지 않습니다(`router.py:233-235`).

## 7. 실행

라우터 옵션은 `PY yield_addons/router.py --help`로 확인할 수 있습니다(`router.py:371-380`).

| 옵션 | 기본값 | 뜻 |
| --- | --- | --- |
| `--host` | `127.0.0.1` | 라우터가 받는 주소 |
| `--port` | `9141` | 라우터 포트 |
| `--backend-ports` | `9142-9149` | 사번 dashboard 포트 범위. 범위 크기가 동시 사용자 수의 상한입니다 |
| `--allowed-origin` | 없음 | 같은 origin 말고 허용할 브라우저 Origin. 여러 번 줄 수 있습니다 |
| `--sandbox` | `YIELD_SANDBOX` 또는 `auto` | `auto`는 macOS에서 seatbelt, Linux에서 bwrap. 다른 OS는 거부 |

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
- 사번 dashboard: `SYLDAIX/<사번>/.hermes/dashboard.log`(`router.py:244`).
- Hermes 자체 로그: `SYLDAIX/<사번>/.hermes/logs/`.

**멈추기**

- 라우터 터미널에서 Ctrl+C를 누르거나 라우터 PID에 SIGTERM을 보냅니다. 라우터는 띄운 dashboard를 모두 종료합니다
  (`router.py:287-295`). Linux에서 SIGTERM으로 `pasta`, `bwrap`, dashboard가 모두 사라지는 것을 확인했습니다.
- dashboard는 쉬어도 저절로 꺼지지 않습니다. 라우터가 꺼질 때까지 떠 있습니다.

## 8. lastuser 쿠키와 사내 프록시

- **쿠키 이름**: `lastuser`(`router.py:43`). 값은 사번입니다. 사내 프록시가 넣어 준다는 전제입니다.
- **형식**: `[A-Za-z0-9_-]{1,32}`에 맞아야 합니다(`router.py:44`). 사번이 그대로 폴더 이름이 됩니다.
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
처음 접속하면 그 사번의 dashboard가 뜨기까지 수십 초가 걸릴 수 있습니다(최대 120초 대기, `router.py:272-285`).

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

   - macOS: `54 passed, 1 skipped`(Linux 전용 테스트 건너뜀). Python 3.11.14와 3.14.9 둘 다 확인했습니다.
   - Linux: `54 passed, 1 skipped`(Seatbelt 테스트 건너뜀). 이때 실제 `pasta`와 `bwrap` 격리 테스트가 돕니다.
     Docker 안 Debian 13에서 확인했습니다.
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
   `system_prompt_sections`는 `yield.behavior`와 `yield.files`여야 합니다. Windows에서는 `ln -s` 대신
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
- **프론트엔드 미이식**: 기존 harness 콘솔은 연결하지 않았습니다. 지금은 원본 웹 화면을 그대로 씁니다.
- **원본 웹 화면은 TUI를 보여 줍니다**: 채팅 탭이 터미널 화면이라 웨이퍼 맵과 표가 그림으로 바로 보이지 않고 파일
  링크로 나옵니다. 파일은 Files 탭의 `yield_results/`에서 엽니다.
- **빠진 기능**: 칸반 웨이퍼 아이템(`wafer_item_id`)과 웹 맵 작업 큐, `run_python`은 넣지 않았습니다.
