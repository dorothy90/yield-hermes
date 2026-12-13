# Y-Agent 화면과 Windows 앱 사내 이식 설명서

이 문서는 사내 코딩 에이전트(사내 LLM)가 혼자 읽고 Y-Agent 웹 화면과 Windows 앱(Electron)을 사내 환경으로 옮기도록 쓴 설명서입니다. 백엔드(FastAPI 게이트웨이와 Hermes 엔진) 이식은 범위가 아닙니다. 백엔드는 `yield_addons/docs/INTERNAL_BACKEND_PORTING_GUIDE.md`(이하 "백엔드 설명서")로 따로 진행합니다.

사람이 사내 LLM에게 붙여 넣는 프롬프트는 `yield_addons/docs/INTERNAL_FRONTEND_PORTING_PROMPTS.md`에 따로 있습니다.

- 원본 코드: `yield-hermes` 저장소, 브랜치 `yield/original-plus-tools`, 2026-12-09 기준.
- 화면과 앱의 출처와 우리가 고친 점: `yield_addons/yagent_frontend/PROVENANCE.md`.
- 바뀐 점(12월 13일 판): 원본 웹 화면과 TUI를 지워 라우터의 `--tui-dir` 인자가 없어졌습니다. 라우터를 띄우는 명령에서 뺐습니다. 단계 번호와 프롬프트 이름은 그대로입니다.
- 경로 규칙:
  - `<템플릿 루트>`는 사내 FastAPI 템플릿 저장소의 맨 위 폴더(`Y-agent/`)입니다.
  - `<HERMES 루트>`는 그 안에서 Hermes 엔진과 Yield 플러그인이 든 폴더입니다. 사내 구조에서는 `<템플릿 루트>/third_party/hermes`입니다. 백엔드 설명서가 `vendor/yield-hermes`라고 부르는 폴더와 같은 것입니다. W0에서 실제 폴더 이름을 확인하고 진행 기록에 적은 뒤 그 이름을 씁니다.
  - `yield_addons/...`로 시작하는 경로는 `<HERMES 루트>` 기준입니다.
  - `docs/porting/...`, `src/...`는 `<템플릿 루트>` 기준입니다.
- 행 번호는 2026-12-09 작업 트리 기준입니다. 행이 조금 밀렸으면 같은 함수 이름으로 찾습니다.
- 표시 규칙:
  - **미확정**: 우리가 확인하지 못한 회사 환경 사실입니다. 추측하지 말고 사람에게 묻습니다(0.4절). 목록은 7장에 있습니다.
  - **(실측)**: 개발 환경에서 실제로 돌려서 확인한 것입니다. **(코드)**: 코드를 읽고 판단한 것입니다.

### 백엔드 설명서와 이름 나누기

두 설명서의 번호가 섞이지 않도록 이 문서는 모든 번호에 W를 붙입니다.

| 구분 | 백엔드 설명서 | 이 문서 |
| --- | --- | --- |
| 단계 | S0~S17 | W0~W8 |
| 시작, 단계, 이어서 하기 프롬프트 | F-1, F-S0~F-S17, F-0 | FW-1, FW-W0~FW-W8, FW-0 |
| 사람이 정할 것 | D-1~D-15 | WD-1~WD-9 |
| 질문 번호 | Q-번호 | WQ-번호 |
| 수용 테스트 | R-번호 | WR-번호 |
| 진행 기록 파일 | `docs/porting/PROGRESS.md` 등 | `docs/porting/FRONTEND_PROGRESS.md` 등 |

## 목차

- 0. 이 문서를 읽는 사내 LLM에게
- 1. 전체 구조
- 2. 화면이 부르는 백엔드 경로
- 3. 단계별 이식 계획 (W0~W8)
- 4. 수용 테스트 (WR-1~WR-12)
- 5. 알려진 한계
- 6. 자주 나는 문제와 대처
- 7. 사람이 정해야 할 것 (미확정 사항)
- 부록 A. React pod nginx 설정 원문
- 부록 B. 진행 기록 양식

---

## 0. 이 문서를 읽는 사내 LLM에게

### 0.1 역할

당신은 화면 이식 담당 코딩 에이전트입니다. 할 일은 다음과 같습니다.

1. 화면과 앱 파일이 빠짐없이 들어왔는지 확인합니다.
2. 화면을 빌드하고 Windows PC에서 시험합니다.
3. React pod(nginx)의 설정과 이미지를 만듭니다.
4. 사내 FastAPI 게이트웨이가 화면이 부르는 경로를 모두 받는지 확인합니다. 고치지는 않습니다.
5. 쿠버네티스에 배포하고, Windows 앱을 만들고, 수용 테스트를 합니다.

사람(이식 책임자)은 당신의 질문에 답하고 7장의 결정을 내립니다.

### 0.2 원칙

- 한 번에 한 단계만 합니다. 단계의 완료 조건을 모두 확인한 뒤에만 다음 단계로 갑니다.
- 추측하지 않습니다. 모르는 값은 0.4절대로 묻습니다.
- 단계마다 확인 명령을 실제로 실행합니다. 출력의 핵심 줄을 진행 기록에 붙입니다. "될 것이다"는 완료가 아닙니다.
- 테스트를 지우거나 skip으로 바꾸지 않습니다. 기대값을 실제 출력에 맞춰 고치지 않습니다.
- **백엔드 코드를 고치지 않습니다.** 백엔드 코드는 `<템플릿 루트>/src/`(게이트웨이)와 `<HERMES 루트>` 안에서 `yield_addons/yagent_frontend/` 밖의 모든 파일입니다. 백엔드를 고쳐야 화면이 돌 것 같으면 멈추고 `FRONTEND_QUESTIONS.md`에 적습니다. 백엔드 수정은 백엔드 이식 담당이 합니다.
- 화면 소스(`yield_addons/yagent_frontend/harness_console/src`)도 고치지 않습니다. 이 이식은 화면 코드를 바꾸지 않고 배포 설정만으로 끝나도록 설계했습니다(1.3절). 화면을 고쳐야 할 것 같으면 멈추고 묻습니다.
- 커밋된 빌드 결과(`harness_console/dist`)를 덮어쓰지 않습니다. 시험 빌드는 다른 폴더에 만듭니다(W2).

### 0.3 금지 사항

다음은 어떤 경우에도 하지 않습니다.

- 모르는 값을 추측으로 채우기. 예: 사내 npm 미러 주소, 사내 도메인, FastAPI 서비스 이름과 포트, 이미지 레지스트리, 코드 서명 인증서.
- 비밀값을 출력하거나 파일에 쓰기. 비밀값은 LLM API 키, 세션 토큰, 쿠키 값, npm 인증 토큰, 코드 서명 인증서와 그 비밀번호입니다. 로그, 진행 기록, 커밋, Dockerfile, 오류 메시지 어디에도 넣지 않습니다. 확인할 때는 "설정됨/없음"만 출력합니다.
- 실제 사번을 쓰기. 시험용 사번은 `TEST0001`, `TEST0002`처럼 만든 값만 씁니다.
- 브라우저 쪽에서 `lastuser` 쿠키를 만드는 코드를 화면이나 앱에 넣기. 쿠키는 사내 프록시가 붙입니다. 로컬 시험에서만 개발자 도구로 직접 넣습니다(W3).
- nginx가 `/api/`, `/harness/` 응답을 캐시하게 하기.
- CORS를 열어 교차 출처로 바꾸기. 같은 출처 중계가 이 설계의 전제입니다(1.3절).
- `npm install`로 `package-lock.json`을 바꾸기. 의존성은 `npm ci`로만 설치합니다.

### 0.4 미확정 사항 처리

1. **미확정** 표시를 만나면 먼저 사내 문서, 템플릿 저장소, 백엔드 진행 기록(`docs/porting/PROGRESS.md`, `DECISIONS.md`)에서 답을 찾습니다.
2. 찾으면 근거(파일 이름 또는 문서 이름)와 함께 `FRONTEND_PROGRESS.md`에 적습니다.
3. 못 찾으면 `FRONTEND_QUESTIONS.md`에 질문을 쓰고 그 단계를 멈춥니다. 그 답과 상관없는 다른 단계만 먼저 진행할 수 있습니다.

질문 양식은 다음과 같습니다.

```markdown
## WQ-<번호>: <한 줄 질문>
- 단계: W<번호>
- 관련 결정: WD-<번호> (있으면)
- 왜 필요한가: <이 답이 없으면 무엇을 못 하는가>
- 찾아본 곳: <파일, 문서>
- 선택지와 추천: <있다면. 추천 이유 한 줄>
- 답: (사람이 적음)
```

### 0.5 진행 기록

백엔드 진행 기록과 같은 폴더 `<템플릿 루트>/docs/porting/`에 다음 파일을 만들고 유지합니다. 백엔드 파일(`PROGRESS.md` 등)은 읽기만 하고 고치지 않습니다.

| 파일 | 내용 |
| --- | --- |
| `docs/porting/FRONTEND_PROGRESS.md` | 단계별 기록. 단계를 시작할 때와 끝낼 때 씁니다. 양식은 부록 B |
| `docs/porting/FRONTEND_QUESTIONS.md` | 사람에게 묻는 질문(WQ-번호)과 답 |
| `docs/porting/FRONTEND_DECISIONS.md` | 사람이 내린 결정(WD-번호)과 날짜 |

진행 기록에는 실행한 명령, 결과 요약(통과/실패 수, HTTP 상태), 바꾼 파일, 남은 문제를 적습니다. 비밀값은 적지 않습니다.

진행 방식은 하나씩 진행이 기본입니다. 사람이 FW-1을 처음 한 번 붙이고, 단계마다 FW-W0~FW-W8을 하나씩 붙입니다. 세션이 바뀌면 FW-0을 붙입니다.

### 0.6 명령 표기

- Windows PC에서 실행하는 명령은 PowerShell로 적습니다. PowerShell 5에서 `curl`은 `Invoke-WebRequest`의 별칭이므로 반드시 `curl.exe`라고 씁니다.
- 컨테이너나 Linux 빌드 서버에서 실행하는 명령은 `sh`로 적습니다.
- `PY`는 Hermes 환경의 Python입니다. 백엔드 설명서 S3에서 만든 `<HERMES_VENV>`의 `Scripts\python.exe`(Windows) 또는 `bin/python`(Linux)입니다. 명령을 실행하기 전에 다음처럼 정의합니다. `py`(Windows Python 런처)를 대신 쓰지 않습니다.
  - PowerShell: `$PY = '<HERMES_VENV>\Scripts\python.exe'`를 한 번 실행하고, 명령의 `PY`를 `& $PY`로 바꿔 씁니다. 예: `& $PY yield_addons/check_multiuser.py http $R TEST0001 /api/health`.
  - sh: `PY=<HERMES_VENV>/bin/python`을 한 번 실행하고, 명령의 `PY`를 `"$PY"`로 바꿔 씁니다.
- `check_multiuser.py`는 `--origin`을 주지 않으면 `Origin` 헤더를 보내지 않고, 게이트웨이는 `Origin`이 없는 요청을 통과시킵니다(`router.py:103-104`). 그래서 같은 출처 통과를 증명하는 `chat` 확인에는 반드시 `--origin <브라우저가 여는 주소의 scheme://host:port>`를 붙입니다.
- `R`은 확인 대상 주소입니다. 예: 로컬 라우터 `http://127.0.0.1:9141`, 사내 주소 `https://<사내 Y-Agent 주소>`.

---

## 1. 전체 구조

### 1.1 무엇을 옮기는가

| 구성 요소 | 위치 | 내용 |
| --- | --- | --- |
| Y-Agent 웹 화면 소스 | `yield_addons/yagent_frontend/harness_console/src`, `public` | React 19, Vite. 채팅, 웨이퍼 맵, 스킬, MCP, 워크플로 스튜디오 화면 |
| Y-Agent 웹 화면 빌드 결과 | `yield_addons/yagent_frontend/harness_console/dist` | 저장소에 커밋되어 있습니다. 약 57MB이고 그중 워크플로 스튜디오 번들이 약 21MB입니다 |
| 워크플로 스튜디오 | `harness_console/public/workflow-studio/` | 소스가 없는 빌드 결과입니다. 백엔드는 모의 응답뿐입니다(5장) |
| Windows 앱 | `yield_addons/yagent_frontend/desktop` | Electron 45.4.1 셸. 주소 하나를 창에 띄웁니다 |
| 화면용 백엔드 브리지 | `yield_addons/yagent_ui.py` | 화면이 부르는 `/harness/skills*`, `/harness/mcp/servers*`, `/harness/workflows/*`를 받습니다. 백엔드 쪽 코드입니다 |
| 지금의 서빙 | `yield_addons/router.py:413-448` `handle` | 개발 환경에서는 라우터가 화면 정적 파일과 백엔드를 한 주소에서 냅니다 |

화면을 고치지 않았다면 React pod(nginx)에는 Node가 필요 없습니다. 커밋된 `dist`를 그대로 씁니다. FastAPI pod의 Hermes 공용 런타임에는 Node가 필요하며, 이것은 백엔드 설명서 S3을 따릅니다. Node는 화면을 다시 빌드할 때(W2)와 Windows 앱을 만들 때(W7)만 필요합니다.

### 1.2 구조 그림

```mermaid
flowchart LR
  U[브라우저<br/>또는 Windows 앱 Electron] -->|https| P[사내 프록시<br/>lastuser 쿠키 추가]
  P --> I[쿠버네티스 Ingress]
  I --> N
  subgraph RP[React pod]
    N[nginx<br/>정적 파일: /, /assets, /fonts,<br/>/icons, /workflow-studio, /y-agent-*.png<br/>index.html에 사번 표시 삽입]
  end
  N -->|/api/*, /harness/*<br/>WebSocket /api/ws 업그레이드 포함<br/>Host 헤더 그대로| G
  subgraph FP[FastAPI pod]
    G[사내 FastAPI 게이트웨이 src/<br/>쿠키 검사 401, Origin 검사 403<br/>/harness 별칭과 화면 브리지]
    G --> H[Hermes 엔진 third_party/hermes<br/>/api/ws JSON-RPC, /api/sessions,<br/>/api/plugins/yield/*]
  end
  H --> O[(사내 Oracle)]
  H --> L[사내 LLM]
```

### 1.3 왜 같은 출처 중계인가

화면 코드는 페이지와 백엔드가 같은 출처(scheme, host, port가 같음)라고 전제합니다(코드).

- `/api/ws`가 페이지와 출처가 다르면 연결을 거부합니다. `harness_console/src/web/connection.ts:9` `Expected same-service /api/ws connection`.
- API 호출은 페이지와 같은 출처의 `/api/`만 받습니다. `src/platform/web-host.ts:168` `Invalid web API path`.
- 아티팩트 링크와 미리보기도 `window.location.origin`과 비교합니다.

개발 중 조사에서 이런 곳을 9개 파일 19곳 찾았습니다. 그래서 React pod의 nginx가 백엔드 경로를 FastAPI pod로 넘기면 화면 코드를 하나도 바꾸지 않아도 됩니다. 브라우저 입장에서는 모든 요청이 한 주소로 갑니다. 그래서 다음이 그대로 통합니다.

- 사내 프록시가 붙인 `lastuser` 쿠키가 백엔드 요청에도 실립니다.
- 게이트웨이의 Origin 검사(WebSocket과 POST/PUT/PATCH/DELETE)가 같은 출처로 통과합니다.
- CORS 설정이 필요 없습니다.

개발 환경에서 nginx 1.27 컨테이너로 이 구조를 시험했습니다(실측). 화면 로드, 사번 표시 삽입, WebSocket 채팅 스트리밍, 두 사번의 세션 분리, 다른 Origin의 WebSocket과 POST 거부(403)가 모두 기대대로 나왔습니다. 시험한 설정이 부록 A입니다.

### 1.4 Origin 검사와 Host 헤더

게이트웨이의 Origin 검사는 브라우저가 보낸 `Origin`의 `host:port`가 요청의 `Host` 헤더와 글자 그대로 같은지 봅니다(`yield_addons/router.py:101-108` `origin_allowed`). 그래서 nginx와 Ingress는 `Host` 헤더를 브라우저가 보낸 값 그대로 넘겨야 합니다.

- nginx에서 `proxy_set_header Host $http_host;`를 씁니다. `$host`는 포트를 떼어 냅니다. 개발 환경에서 `$host`로 바꾸면 같은 출처 WebSocket과 POST가 모두 403이 났습니다(실측).
- Ingress나 사내 프록시가 `Host`를 바꾸면 바깥 주소를 게이트웨이의 허용 Origin 목록에 넣어야 합니다. 이것은 백엔드 설정입니다(백엔드 설명서 S17 할 일 4). 화면 담당은 고치지 않고 묻습니다.

### 1.5 사번 표시(`yield-employee`)

화면은 첫 HTML의 `<meta name="yield-employee" content="...">` 값이 브라우저 저장소의 값과 다르면 `localStorage`와 `sessionStorage`를 비웁니다(`harness_console/src/web/entry.tsx:6-15` `resetEmployeeStorage`). 한 PC를 두 사람이 쓸 때 앞사람의 화면 상태가 남지 않게 하는 장치입니다. 이 meta가 없으면 화면은 아무것도 지우지 않습니다.

- 지금은 라우터가 `index.html`을 낼 때 사번의 SHA-256 앞 16글자를 넣습니다(`router.py:398-405` `_index`).
- React pod에서는 nginx가 `index.html`을 직접 내므로 nginx가 넣어야 합니다. 부록 A는 `lastuser` 쿠키 값을 그대로 넣습니다. 쿠키 형식이 `[A-Za-z0-9_-]{1,32}`가 아니면 빈 값을 넣습니다. 화면은 값이 같은지만 보므로 해시가 아니어도 동작합니다(실측). 사번 원문이 HTML에 들어가는 것을 허용할지는 사람이 정합니다(WD-7).

---

## 2. 화면이 부르는 백엔드 경로

### 2.1 전체 목록

"지금 응답"은 개발 환경(라우터 구성)에서 누가 응답하는지입니다. "사내 FastAPI 게이트웨이(`src/`)"는 사내 구조에서 무엇을 해야 하는지입니다. 모든 백엔드 경로는 게이트웨이의 쿠키 검사(없으면 401)와 Origin 검사(다르면 403) 뒤에 있습니다.

| 경로 | 방식 | 지금 응답 | 사내 FastAPI 게이트웨이(`src/`) |
| --- | --- | --- | --- |
| `/api/ws` | WebSocket, JSON-RPC 2.0 | 원본 Hermes `tui_gateway` | 중계. 백엔드 설명서 S12 할 일 3 |
| `/api/sessions`, `/api/sessions/{id}`, `/api/sessions/{id}/messages`, `/api/sessions/search` | HTTP GET | 원본 Hermes | 중계(catch-all). 백엔드 S12 |
| `/api/config`, `/api/config/defaults`, `/api/status`, `/api/health`, `/api/model/*` | HTTP | 원본 Hermes | 중계(catch-all) |
| `/api/files*` | HTTP | 원본 Hermes, 자기 작업 폴더만 | 중계(catch-all) |
| `/api/skills`, `/api/skills/content`, `/api/skills/toggle` | HTTP | 원본 Hermes | 중계(catch-all). 화면 브리지가 안에서 부릅니다 |
| `/api/mcp/servers*` | HTTP | 원본 Hermes | 중계(catch-all). 화면 브리지가 안에서 부릅니다 |
| `/api/plugins/yield/products`, `/sessions/{sid}`, `/results/{rid}`, `/artifacts/{aid}`, `/artifacts/{aid}/matrix-panels` | HTTP GET, HEAD | Yield 플러그인 API(`plugins/yield/dashboard/plugin_api.py`) | 중계(catch-all). 백엔드 S8, S12 |
| 그 밖의 `/api/*` | HTTP, WebSocket | 원본 Hermes. 화면 공통 코드가 설정 화면에서 부릅니다 | 중계(catch-all) |
| `/api/pty`, `/api/pty/*` | 모두 | 라우터가 403 | 403 유지. 백엔드 S9, S12 |
| `/harness/products`, `/harness/sessions/{sid}`, `/harness/results/{rid}`, `/harness/artifacts/{aid}`(GET, HEAD), `/harness/artifacts/{aid}/matrix-panels` | HTTP | 라우터 별칭 → `/api/plugins/yield/...` (`router.py:83-92`, `:390-395`) | 별칭 유지. 백엔드 S12 할 일 2 |
| `/harness/skills` GET, `/harness/skills/{name}/enabled` PUT | HTTP | `yagent_ui.py:71-96` `_skills` | **화면 브리지를 게이트웨이로 옮겨야 함** (2.2절) |
| `/harness/mcp/servers` GET, POST. `/harness/mcp/servers/{name}` PUT, DELETE. `/harness/mcp/servers/{name}/test` POST. `/harness/mcp/servers/{name}/enabled` PUT | HTTP | `yagent_ui.py:99-147` `merge_mcp_edit`, `_mcp_edit`, `_mcp` | **화면 브리지를 게이트웨이로 옮겨야 함** (2.2절) |
| `/harness/workflows/agents` GET, `/harness/workflows/execute-step` POST | HTTP | `yagent_ui.py:150-197` 모의 응답 | **화면 브리지를 게이트웨이로 옮겨야 함**. 모의 그대로 |
| `/harness/workflows/hooks/*`, `/harness/workflow-demo/*` | HTTP | `yagent_ui.py` 501 | 501 유지 |
| `/`, `/index.html` | HTTP GET | 라우터가 dist의 `index.html`에 사번 표시를 넣어 냄(`router.py:427-432`) | **옮기지 않음**. React pod nginx가 냄 |
| `/assets/*`, `/fonts/*`, `/icons/*`, `/workflow-studio/*`, `/y-agent-*.png`, `/y-agent-reply-progress-mask.svg` | HTTP GET | `yagent_ui.py:40-53` `static_asset` | **옮기지 않음**. React pod nginx가 냄 |
| `/legacy/`, `/yield-ui/*` | HTTP GET | 예전 web_console | **옮기지 않음**. 사내 배포에서는 내지 않습니다 |
| `/desktop-updates/*` | HTTP GET | 없음 | Windows 앱 자동 업데이트 경로. **미확정**(WD-5) |

화면은 `/gateway-m1/*`과 `/api/auth/ws-ticket`도 코드에 갖고 있지만 운영 빌드에서는 부르지 않습니다. `/gateway-m1`은 접두어를 없앴고(`PROVENANCE.md`), `ws-ticket`은 개발 서버 전용입니다(`src/web/dev-connection.ts`).

### 2.2 게이트웨이로 옮겨야 하는 것: `yagent_ui.py` 브리지

화면은 스킬과 MCP 화면에서 원본 Hermes와 다른 모양의 `/harness/*` 경로를 부릅니다. 지금은 `yagent_ui.py`가 이 경로를 받아 원본 `/api/skills*`, `/api/mcp/*`로 바꿉니다. 사내 구조에서는 이 브리지가 FastAPI 게이트웨이 안에 있어야 합니다. 정적 파일 서빙(`static_asset`)과 `DIST` 상수는 옮기지 않습니다.

옮길 동작은 다음과 같습니다. 이 목록은 백엔드 담당에게 넘길 계약입니다.

| 동작 | 원본 위치 | 지켜야 할 것 |
| --- | --- | --- |
| 경로 판정 | `yagent_ui.py:200-201` `owns` | `/harness/skills`, `/harness/mcp/`, `/harness/workflows/`, `/harness/workflow-demo/`로 시작하는 WebSocket 아닌 요청. 쿠키 검사와 Origin 검사 뒤, dashboard 중계보다 앞(`router.py:424-425`) |
| 스킬 목록 | `_skills` | 원본 `GET /api/skills` 목록과 항목마다 `GET /api/skills/content?name=`을 합쳐 `{"skills":[{name,title,description,category,artwork,enabled,content}]}` |
| 스킬 켜고 끄기 | `_skills` | `PUT /harness/skills/{name}/enabled {"enabled":bool}` → `PUT /api/skills/toggle {"name","enabled"}` |
| MCP 읽기, 추가, 삭제, 시험, 토글 | `_mcp` | `/harness/mcp` 접두어를 `/api/mcp`로 바꿔 같은 메서드로 넘김 |
| MCP 편집 저장 | `_mcp_edit`, `merge_mcp_edit` | 원본 `mcp_servers`를 다시 읽어 합친 뒤 `PUT /api/mcp/servers {"servers":{...}}`로 통째로 저장. 화면이 가려진 값(`***`, `abcd...wxyz`)을 그대로 보내면 저장된 비밀값 유지. 기존 환경 변수 키에 가림값 모양의 값이 왔는데 지금 저장된 값의 가림값과 다르면 409. 모든 동시 변경을 감지하지는 않음(command, args는 비교하지 않음) |
| MCP 쓰기 직렬화 | `MCP_WRITE_LOCKS` | 한 사번의 MCP 쓰기는 하나씩 |
| 워크플로 | `_workflows`, `mock_step` | `[모의] `로 시작하는 고정 답. `agents` 응답에 `"mock": true`. 실제 에이전트를 돌리지 않음 |

이 브리지의 테스트는 `yield_addons/tests/test_yagent_ui.py`입니다. 백엔드 설명서 S12 할 일 7에 이 브리지를 옮기는 일이 들어가 있고, 테스트는 `test_gateway_yagent_ui.py`로 옮깁니다(WD-9). W5를 시작하기 전에 백엔드 진행 기록에서 S12가 끝났는지 확인합니다. 아니면 W5는 시작하지 않습니다.

---

## 3. 단계별 이식 계획 (W0~W8)

각 단계는 목표, 입력, 할 일, 완료 조건, 확인 명령, 하지 말 것, 프롬프트 순서로 적었습니다.

### 선행 조건

| 단계 | 먼저 끝나야 하는 것 |
| --- | --- |
| W0 | 백엔드 S0(반입). `<HERMES 루트>`가 템플릿 안에 있어야 합니다 |
| W1, W2 | W0. 사내 npm 미러 답(WD-1). 답이 없으면 W1, W2를 건너뛰고 커밋된 `dist`로 W3부터 갈 수 있습니다 |
| W3 | W0. 백엔드 S3(Hermes 환경)과 S6(사내 LLM 연결)이 Windows PC에서 끝나 있어야 합니다 |
| W4 | W0. WD-2(Ingress), WD-3(FastAPI 서비스 주소) 답 |
| W5 | 백엔드 S12(HTTP와 WebSocket 중계, 할 일 7 화면 브리지 포함)까지 끝난 사내 게이트웨이 |
| W6 | W4, W5. 백엔드 S17(배포) |
| W7 | W6(사내 주소가 열려 있어야 함). WD-4(코드 서명), WD-5(업데이트 경로) |
| W8 | W6. W7은 앱 항목(WR-12)에만 필요 |

백엔드 설명서는 지금 S9 이후를 보류 중입니다. W0~W4는 백엔드 S9 이후와 상관없이 진행할 수 있습니다.

```mermaid
flowchart LR
  W0[W0 반입 확인] --> W1[W1 의존성] --> W2[W2 빌드]
  W0 --> W3[W3 Windows 로컬 시험]
  W2 -.화면을 고쳤을 때.-> W3
  W0 --> W4[W4 nginx 설정과 이미지]
  W4 --> W6[W6 쿠버네티스 배포]
  W5[W5 게이트웨이 경로 확인] --> W6
  W6 --> W7[W7 Windows 앱]
  W6 --> W8[W8 수용 테스트]
  W7 --> W8
```

---

### W0. 반입 확인과 기준선

**목표.** 화면과 앱 파일이 빠짐없이 들어왔는지, 개발용 찌꺼기가 섞이지 않았는지 확인합니다.

**입력.** `<HERMES 루트>/yield_addons/yagent_frontend/`, `yield_addons/yagent_ui.py`, `yield_addons/yagent_frontend/PROVENANCE.md`.

**할 일.**

1. `<HERMES 루트>`의 실제 경로를 확인해 `FRONTEND_PROGRESS.md` 맨 위에 적습니다. 이후 모든 명령은 이 경로를 씁니다.
2. 필수 파일이 있는지 확인합니다(확인 명령 1).
3. 들어 있으면 안 되는 것이 없는지 확인합니다. `node_modules`, `desktop/dist`, `.env` 파일입니다. 있으면 지우지 말고 이름만 기록하고 묻습니다.
4. `harness_console/src/hermes/app/capabilities/connectors/data/`에 파일 6개가 있는지 확인합니다. 이 폴더는 원 출처에서 `.gitignore`의 `data/` 규칙 때문에 빠진 적이 있습니다(`PROVENANCE.md` "빠져 있던 소스 복원"). 없으면 빌드가 실패합니다.
5. 커밋된 `dist`의 기준선을 남깁니다. `index.html`이 가리키는 `/assets/...` 파일 이름과 `dist` 전체 파일 수를 기록합니다.
6. `docs/porting/` 폴더에 `FRONTEND_PROGRESS.md`, `FRONTEND_QUESTIONS.md`, `FRONTEND_DECISIONS.md`가 없으면 빈 양식으로 만듭니다.

**완료 조건.**

- 필수 파일이 모두 있습니다.
- `node_modules`, `desktop/dist`, `.env`가 없습니다. 있으면 질문으로 올렸습니다.
- `connectors/data/`의 파일 수가 6입니다.
- `index.html`이 가리키는 `/assets/` 파일이 모두 `dist/assets/`에 있습니다.

**확인 명령.** Windows PowerShell, `<HERMES 루트>`에서 실행합니다.

```powershell
# 1. 필수 파일 (모두 True)
$need = 'yield_addons/yagent_ui.py','yield_addons/yagent_frontend/PROVENANCE.md',
  'yield_addons/yagent_frontend/harness_console/package.json',
  'yield_addons/yagent_frontend/harness_console/package-lock.json',
  'yield_addons/yagent_frontend/harness_console/.env.production',
  'yield_addons/yagent_frontend/harness_console/dist/index.html',
  'yield_addons/yagent_frontend/harness_console/dist/workflow-studio/index.html',
  'yield_addons/yagent_frontend/harness_console/dist/fonts/PretendardVariable.woff2',
  'yield_addons/yagent_frontend/desktop/package.json',
  'yield_addons/yagent_frontend/desktop/package-lock.json',
  'yield_addons/yagent_frontend/desktop/main.cjs',
  'yield_addons/yagent_frontend/desktop/electron-builder.cjs',
  'yield_addons/tests/test_yagent_ui.py'
$need | ForEach-Object { "{0} {1}" -f (Test-Path $_), $_ }

# 2. 들어 있으면 안 되는 것. 첫째와 셋째 명령은 출력 없음, 둘째 Test-Path는 False가 정상 (이름만 출력)
Get-ChildItem yield_addons/yagent_frontend -Directory -Recurse -Depth 2 -Filter node_modules | Select-Object -ExpandProperty FullName
Test-Path yield_addons/yagent_frontend/desktop/dist
Get-ChildItem yield_addons/yagent_frontend -Recurse -Force -Filter '.env' -File -ErrorAction SilentlyContinue | Select-Object -ExpandProperty FullName

# 3. connectors/data 파일 수 (6)
(Get-ChildItem yield_addons/yagent_frontend/harness_console/src/hermes/app/capabilities/connectors/data -File).Count

# 4. dist 기준선
$dist = 'yield_addons/yagent_frontend/harness_console/dist'
(Get-ChildItem $dist -Recurse -File).Count
Select-String -Path "$dist/index.html" -Pattern '/assets/[^"]+' -AllMatches | ForEach-Object { $_.Matches.Value } |
  ForEach-Object { "{0} {1}" -f (Test-Path "$dist$_"), $_ }
```

`.env.production`은 비밀값이 아닙니다. 내용은 `VITE_YAGENT_WORKFLOWS=1` 한 줄이고, 이 값이 있어야 빌드에 워크플로 메뉴가 들어갑니다.

**하지 말 것.** 빠진 파일을 다른 곳에서 찾아 채우지 않습니다. 묻습니다. `.env` 같은 비밀 파일은 이름만 확인하고 열지 않습니다.

**프롬프트.** FW-W0.

---

### W1. 의존성 설치

**목표.** 화면 빌드와 시험에 필요한 npm 패키지를 사내 환경에서 설치합니다.

**입력.** `harness_console/package.json`, `harness_console/package-lock.json`, WD-1의 답.

**할 일.**

1. Node 버전을 확인합니다. Vite 7이 요구하는 Node 22.12 이상 또는 20.19 이상이어야 합니다(`yield_addons/README.md` "Y-Agent screen" 절).
2. 사내 npm 미러가 있는지 확인합니다(**미확정**, WD-1).
   - 미러가 있으면: npm 설정에 미러 주소를 넣습니다. 인증 토큰이 필요하면 사람이 사용자 `.npmrc`에 넣게 합니다. 당신은 토큰을 보거나 쓰지 않습니다. 저장소 안 `.npmrc`에 토큰을 넣지 않습니다.
   - 미러가 없으면: 오프라인 대안을 사람에게 제안합니다. 인터넷이 되는 PC에서 같은 `package-lock.json`으로 `npm ci`를 한 뒤 npm 캐시 폴더를 반입하고 `npm ci --offline`으로 설치하는 방법입니다. 캐시는 대상과 같은 OS와 아키텍처(Windows x64)에서 준비합니다. 다른 OS에서 채운 캐시에는 Windows용 플랫폼 패키지가 빠질 수 있습니다. 반입 전에 준비 PC의 네트워크를 끊고 `npm ci --offline`이 성공하는지 확인합니다. 정할 때까지 W1, W2를 멈추고 W3로 갑니다. 커밋된 `dist`로 W3~W6을 진행할 수 있습니다.
3. `harness_console`에서 `npm ci`를 실행합니다.
4. Windows에서 `node_modules` 아래 경로가 260자를 넘으면 설치가 실패합니다. 실패하면 Windows 긴 경로 설정(`LongPathsEnabled`)과 `git config core.longpaths true`를 확인합니다(**미확정**, 사내 PC 정책). 짧은 경로에 저장소를 두는 것도 방법입니다.

**완료 조건.**

- `npm ci`가 오류 없이 끝납니다.
- `git status`에 `package-lock.json` 변경이 없습니다.

**확인 명령.**

```powershell
node -v
npm -v
npm config get registry          # 미러 주소가 맞는지. 토큰은 출력하지 않습니다
cd yield_addons/yagent_frontend/harness_console
npm ci
git status --short -- package.json package-lock.json   # 출력 없음
```

**하지 말 것.** `npm install`을 쓰지 않습니다. `package-lock.json`을 고치지 않습니다. 공개 레지스트리가 막혔다고 다른 공개 미러를 추측해 넣지 않습니다.

**프롬프트.** FW-W1.

---

### W2. 빌드와 화면 테스트

**목표.** 사내 환경에서 화면을 소스로부터 빌드할 수 있음을 증명합니다. 커밋된 `dist`는 덮어쓰지 않습니다.

**입력.** W1의 `node_modules`, `harness_console/vite.config.ts`, `.env.production`.

**할 일.**

1. 타입 검사를 합니다: `npx tsc --noEmit`.
2. 화면 단위 테스트를 돌립니다: `npx vitest run`. 전체 출력을 저장소 밖 파일에 저장하고, 바로 `$LASTEXITCODE`를 봅니다. 0이 아니면 저장한 출력에서 실패한 테스트 이름(`FAIL`, `×`로 시작하는 줄)을 기록하고 멈춥니다. 빌드로 넘어가지 않습니다. 2026-12-09 기준 결과는 5963 passed, 0 failed, 98 skipped입니다(실측).
3. 커밋된 `dist`가 아닌 임시 폴더로 빌드합니다. `npm run build`의 스크립트는 `tsc --noEmit && vite build`이고, 뒤에 붙인 인자는 `vite build`로 갑니다.
4. 임시 빌드의 파일 수와 `index.html`을 커밋된 `dist`와 비교합니다. 해시가 붙은 파일 이름은 같은 PC에서 다시 빌드해도 일부 다를 수 있습니다(실측: 파일 수는 934개로 같고, `assets/` 아래 일부 이름이 달랐습니다). 그래서 이름은 비교하지 않습니다. 파일 수, `workflow-studio/`와 `fonts/`의 존재, 그리고 임시 빌드의 `index.html`이 가리키는 파일이 임시 빌드 안에 있는지를 봅니다.
5. 운영에 쓸 `dist`를 정합니다. 화면을 고치지 않았으면 커밋된 `dist`를 씁니다. 사내에서 다시 빌드한 `dist`를 쓰려면 사람이 정합니다(WD-8).

**완료 조건.**

- `tsc`가 통과합니다.
- `vitest`의 failed가 0입니다.
- 임시 빌드가 끝나고, 그 `index.html`이 가리키는 파일이 모두 있습니다.
- `git status`에 `harness_console/dist` 변경이 없습니다.

**확인 명령.** `harness_console`에서 실행합니다. `<임시 폴더>`는 저장소 밖 경로입니다.

```powershell
npx tsc --noEmit; "tsc exit=$LASTEXITCODE"                       # 0
npx vitest run *> <임시 폴더>\vitest.txt; "vitest exit=$LASTEXITCODE"   # 0
Select-String -Path <임시 폴더>\vitest.txt -Pattern 'Test Files|Tests |FAIL'
npm run build -- --outDir <임시 폴더>\dist-check --emptyOutDir
(Get-ChildItem <임시 폴더>\dist-check -Recurse -File).Count
(Get-ChildItem dist -Recurse -File).Count
Select-String -Path <임시 폴더>\dist-check\index.html -Pattern '/assets/[^"]+' -AllMatches |
  ForEach-Object { $_.Matches.Value } | ForEach-Object { "{0} {1}" -f (Test-Path "<임시 폴더>\dist-check$_"), $_ }
git status --short -- dist      # 출력 없음
```

**하지 말 것.** `npm run build`를 인자 없이 실행해 커밋된 `dist`를 덮어쓰지 않습니다. 실패한 테스트를 skip으로 바꾸지 않습니다. `.env.production`을 지우지 않습니다(지우면 워크플로 메뉴가 빠집니다).

**프롬프트.** FW-W2.

---

### W3. Windows PC 로컬 시험

**목표.** 기존 라우터(`router.py`)로 Windows PC의 `/`에서 화면이 뜨고 채팅이 되는지 확인합니다. 사내 게이트웨이와 nginx가 없어도 화면과 Hermes 엔진의 계약을 먼저 증명하는 단계입니다.

**입력.** 백엔드 S3, S6의 진행 기록(`docs/porting/PROGRESS.md`). `yield_addons/router.py`의 `--sandbox`, `--ui` 옵션.

**할 일.**

1. 백엔드 진행 기록에서 S3(Hermes 환경, 공용 런타임)과 S6(사내 LLM 연결)이 끝났는지 확인합니다. 끝나지 않았으면 멈추고 보고합니다.
2. 라우터를 띄웁니다. Windows에는 샌드박스가 없으므로 `--sandbox none`만 됩니다. 이 모드는 로컬 시험 전용입니다(`router.py`가 시작할 때 `NO SANDBOX, LOCAL TEST MODE` 경고를 냅니다). 아래 명령을 `<HERMES 루트>`에서 실행합니다. `<...>` 값은 백엔드 진행 기록 S3(공용 런타임 폴더, node 경로), S5(Oracle 설정 파일), S6(사내 LLM 키 환경 변수 이름)에서 가져옵니다. 기록에 없는 값은 묻습니다. 키 값은 사람이 넣고 당신은 출력하지 않습니다.

   ```powershell
   $PY = '<HERMES_VENV>\Scripts\python.exe'
   $env:YIELD_UI = 'yagent'                                  # 다른 값이 남아 있으면 예전 화면이 뜹니다
   $env:YIELD_USERS_ROOT = '<저장소 밖 시험 폴더>\users'      # 시험 사번 폴더가 생기는 곳
   $env:YIELD_ORACLE_ENV_FILE = '<S5의 Oracle 설정 파일 경로>'
   # 사내 LLM 키 환경 변수(S6에서 정한 이름)는 사람이 이 창에 넣습니다.
   & $PY yield_addons/router.py --port <포트> --backend-ports <포트+1>-<포트+8> `
     --sandbox none --ui yagent `
     --tools-dir '<S3의 공용 런타임 tools 폴더>' --node '<S3의 node.exe 경로>'
   ```

   시작 로그에 `NO SANDBOX, LOCAL TEST MODE` 경고가 보이고 오류 없이 대기하면 됩니다. 공용 런타임 인자가 틀리면 시작할 때 빠진 항목을 알려 주고 멈춥니다.
3. 쿠키 없이 `/`를 열면 401이 나와야 합니다.
4. 브라우저에서 `http://127.0.0.1:<포트>/`를 열고, 개발자 도구 콘솔에서 시험용 쿠키를 넣은 뒤 새로 고칩니다.

   ```js
   document.cookie = "lastuser=TEST0001; path=/"
   ```

5. 4장의 WR-2(일반 질문), WR-3(맵), WR-6(스킬), WR-7(MCP), WR-8(워크플로) 항목을 해 보고 결과를 기록합니다.
6. 화면을 다시 빌드한 `dist`로 시험하려면 그 `dist`를 사람이 정한 방법으로 놓습니다(WD-8). 라우터는 항상 `yield_addons/yagent_frontend/harness_console/dist`를 냅니다(`yagent_ui.py:27` `DIST`).

**완료 조건.**

- 쿠키 없음 401, 쿠키 있음 200과 화면.
- 일반 질문의 답이 글자 단위로 늘어나며 표시됩니다.
- 브라우저 개발자 도구 네트워크 탭에 `/fonts/`, `/icons/`, `/assets/`, `/workflow-studio/`의 404가 없습니다.

**확인 명령.** 라우터를 띄운 뒤 다른 PowerShell 창에서 `<HERMES 루트>`에 서서 실행합니다.

```powershell
$R = "http://127.0.0.1:<포트>"
curl.exe -s -o NUL -w "%{http_code}`n" "$R/"                                  # 401
curl.exe -s -o NUL -w "%{http_code}`n" -H "Cookie: lastuser=TEST0001" "$R/"   # 200
curl.exe -s -H "Cookie: lastuser=TEST0001" "$R/" | Select-String 'yield-employee'   # meta 한 줄
& $PY yield_addons/check_multiuser.py http $R TEST0001 /harness/products         # HTTP 200
& $PY yield_addons/check_multiuser.py http $R TEST0001 /harness/skills           # HTTP 200
& $PY yield_addons/check_multiuser.py chat $R TEST0001 "한 문장으로 인사해 줘" --origin $R   # 끝에 답 한 줄
& $PY yield_addons/check_multiuser.py ws-refused $R TEST0001 --origin http://evil.example   # WS REFUSED status=403
```

**하지 말 것.** `--sandbox none`을 로컬 시험 밖에서 쓰지 않습니다. 라우터나 `yagent_ui.py`를 고치지 않습니다. 실제 사번 쿠키를 쓰지 않습니다.

**프롬프트.** FW-W3.

---

### W4. React pod nginx 설정과 이미지

**목표.** React pod 이미지를 만듭니다. nginx가 정적 파일을 내고, 백엔드 경로를 FastAPI pod로 같은 출처 중계하게 합니다.

**입력.** 부록 A(시험한 nginx 설정), WD-2(Ingress), WD-3(FastAPI 서비스 주소), WD-6(base 경로), WD-7(사번 표시), 백엔드 S1의 `TEMPLATE_MAP.md`(배포 설정 폴더 위치).

**이 단계의 전제.** 아래 절차는 WD-6이 "전용 호스트 이름의 `/`"이고 WD-7이 "쿠키 원문을 meta에 넣어도 됨"일 때만 그대로 적용합니다. 다른 결정이면 부록 A를 바꿔야 합니다. 그때는 바꿀 파일, 바꿀 줄, 대신 실행할 확인 명령을 사람에게 받아 `FRONTEND_DECISIONS.md`에 적은 뒤 진행합니다. 받기 전에는 멈춥니다.

**할 일.**

1. 배포 설정을 둘 곳을 정합니다. 백엔드 `TEMPLATE_MAP.md`에서 템플릿의 배포·설치 설정 폴더를 찾습니다. 그 아래 `yagent-web/` 폴더를 만드는 것을 추천합니다. 자리가 없으면 묻습니다.
2. 부록 A를 `yagent-web/default.conf`로 복사합니다. `<FASTAPI_SERVICE>:<PORT>`만 WD-3의 답으로 바꿉니다. 그 밖의 줄은 바꾸지 않습니다. 각 줄이 왜 필요한지는 부록 A 아래 표에 있습니다.
3. 이미지를 만드는 Dockerfile을 씁니다. 기반 이미지는 사내 표준 nginx 이미지입니다(**미확정**, WD-2). 예시는 다음과 같습니다.

   ```dockerfile
   FROM <사내 nginx 이미지>
   COPY <배포 설정 폴더>/yagent-web/default.conf /etc/nginx/conf.d/default.conf
   COPY third_party/hermes/yield_addons/yagent_frontend/harness_console/dist/ /usr/share/nginx/html/
   EXPOSE 8080
   ```

   `COPY`의 원본 경로는 빌드 컨텍스트 기준입니다. 빌드 컨텍스트는 `<템플릿 루트>`로 고정합니다. 그래서 두 원본 경로 모두 `<템플릿 루트>` 기준 상대 경로로 씁니다(`<배포 설정 폴더>`도 상대 경로). Windows 절대 경로를 넣지 않습니다. `<템플릿 루트>/.dockerignore`가 `third_party/`나 `dist/`를 빼면 이미지에 화면이 들어가지 않습니다. 그때는 바꾸지 말고 묻습니다. 빌드 명령은 `<템플릿 루트>`에서 `docker build -f <배포 설정 폴더>/yagent-web/Dockerfile -t <이미지> .`입니다.

   사내 이미지가 설정 파일을 다른 곳에서 읽으면 그 위치를 따릅니다. 이미지가 루트가 아닌 사용자로 돌면 8080처럼 1024 이상 포트를 씁니다.
4. 설정 문법을 확인합니다. `nginx -t`는 `upstream`의 서버 이름을 실제로 해석합니다. 그래서 `*.svc.cluster.local` 주소를 넣은 운영 설정은 클러스터 밖(Windows Docker, 외부 빌드 서버)에서 `host not found`로 실패합니다. 문법이 틀린 것이 아닙니다. 클러스터 밖에서는 `<FASTAPI_SERVICE>:<PORT>` 자리에 그 자리에서 해석되는 주소(예: 아래 5번의 시험 주소)를 넣은 시험용 사본으로 `nginx -t`를 합니다. 운영 설정의 `nginx -t`는 W6에서 배포한 pod 안에서 합니다.
5. 가능하면 이미지를 띄워 W3의 라우터(또는 사내 게이트웨이 시험 주소)로 중계해 봅니다. 이때는 `<FASTAPI_SERVICE>:<PORT>` 자리에 그 주소를 넣은 시험용 설정을 따로 만듭니다. 시험 장소(사내 Linux 서버, Windows의 Docker 등)는 사람이 정합니다.

**완료 조건.**

- 시험용 사본의 `nginx -t`가 `syntax is ok`와 `test is successful`을 출력합니다.
- 중계 시험을 했다면 확인 명령의 기대값이 모두 맞습니다. 못 했다면 그 사실과 이유를 기록하고, W6에서 같은 명령을 실행합니다.

**확인 명령.** `N`은 nginx 주소(예: `http://127.0.0.1:8080`)입니다. 시험 사번 쿠키를 직접 보내므로 사내 프록시를 거치지 않는 주소에서만 실행합니다(W6 할 일 5).

```sh
docker run --rm -v <시험용 사본 경로>:/etc/nginx/conf.d/default.conf:ro <이미지> nginx -t
N=<nginx 주소>
curl -s -o /dev/null -w '%{http_code}\n' "$N/healthz"                                    # 200
curl -s -H 'Cookie: lastuser=TEST0001' "$N/" | grep -o '<meta name="yield-employee"[^>]*>'  # content="TEST0001"
curl -sI -H 'Cookie: lastuser=TEST0001' "$N/" | grep -i cache-control                    # no-store
curl -s -o /dev/null -w '%{http_code}\n' "$N/fonts/PretendardVariable.woff2"              # 200
curl -s -o /dev/null -w '%{http_code}\n' "$N/workflow-studio/index.html"                  # 200
curl -s -o /dev/null -w '%{http_code}\n' "$N/fonts/없는파일.woff2"                         # 404
curl -s -w ' %{http_code}\n' "$N/api/health"                                             # 401 (게이트웨이가 답함)
curl -s -w ' %{http_code}\n' -H 'Cookie: lastuser=TEST0001' "$N/api/health"              # 200
PY yield_addons/check_multiuser.py ws-refused "$N" TEST0001 --origin http://evil.example # WS REFUSED status=403
PY yield_addons/check_multiuser.py chat "$N" TEST0001 "한 문장으로 인사해 줘" --origin "$N" # 끝에 답 한 줄
PY yield_addons/check_multiuser.py chat "$N" TEST0002 "한 문장으로 인사해 줘" --origin "$N" # 끝에 답 한 줄
PY yield_addons/check_multiuser.py http "$N" TEST0002 /api/sessions --full                 # TEST0001의 세션 ID가 없음
```

`--origin "$N"`을 붙인 `check_multiuser.py chat`이 답을 받으면 WebSocket 업그레이드 중계와 같은 출처 Origin 통과가 둘 다 맞다는 뜻입니다. `--origin`이 없으면 Origin 검사를 건너뛰므로 증명이 되지 않습니다(0.6절). 개발 환경에서 같은 명령은 같은 출처일 때 답을 받고, 다른 Origin이면 403으로 거절됐습니다(실측). `/api/health`가 쿠키 없이 401이면 nginx가 아니라 게이트웨이가 답한 것이므로 중계가 된 것입니다.

**하지 말 것.** `proxy_set_header Host $host;`로 바꾸지 않습니다(1.4절). `/api/`, `/harness/`에 `proxy_cache`를 켜지 않습니다. CORS 헤더(`Access-Control-Allow-*`)를 넣지 않습니다. 이미지에 비밀값이나 `node_modules`를 넣지 않습니다. `/legacy/`, `/yield-ui/`를 내지 않습니다.

**프롬프트.** FW-W4.

---

### W5. 사내 FastAPI 게이트웨이 경로 확인

**목표.** 사내 게이트웨이가 2.1절의 백엔드 경로를 모두 받는지 확인합니다. 이 단계는 확인만 합니다. 게이트웨이 코드는 고치지 않습니다.

**입력.** 2.1절 표, 2.2절 표, 백엔드 `docs/porting/MAPPING.md`와 `PROGRESS.md`(S9~S12), 사내 게이트웨이 시험 주소.

**할 일.**

1. 백엔드 진행 기록에서 S12가 끝났는지 확인합니다. S12 할 일 7(2.2절 브리지)과 `test_gateway_yagent_ui.py`가 함께 끝나야 합니다. 아니면 이 단계를 멈추고 보고합니다.
2. 게이트웨이 코드(`<템플릿 루트>/src/`)에서 2.2절의 브리지가 옮겨졌는지 읽어서 확인합니다. `grep`으로 `/harness/skills`, `/harness/mcp`, `/harness/workflows`를 찾습니다.
3. 확인 명령을 게이트웨이 시험 주소에 직접(nginx 없이) 실행합니다.
4. 하나라도 기대값과 다르면 그 경로, 받은 상태 코드, 기대 상태 코드를 `FRONTEND_QUESTIONS.md`에 적고 멈춥니다(백엔드 S12 할 일 7). 질문에는 2.2절 표의 해당 행을 붙여 백엔드 담당이 바로 옮길 수 있게 합니다.

**완료 조건.** 확인 명령의 기대값이 모두 맞습니다.

**확인 명령.** `$G`는 게이트웨이 시험 주소입니다. `<rid>`, `<sid>`는 WR-3에서 나온 결과 ID와 세션 ID입니다. 아직 없으면 그 두 줄은 W8에서 합니다.

```sh
G=<게이트웨이 시험 주소>
PY yield_addons/check_multiuser.py http "$G" - /api/health                          # HTTP 401
PY yield_addons/check_multiuser.py http "$G" TEST0001 /api/health                   # HTTP 200
PY yield_addons/check_multiuser.py http "$G" TEST0001 /api/sessions                 # HTTP 200
PY yield_addons/check_multiuser.py http "$G" TEST0001 /harness/products             # HTTP 200, {"products": [...]}
PY yield_addons/check_multiuser.py http "$G" TEST0001 /harness/skills               # HTTP 200, {"skills": [...]}
PY yield_addons/check_multiuser.py http "$G" TEST0001 /harness/mcp/servers          # HTTP 200, {"servers": [...]}
PY yield_addons/check_multiuser.py http "$G" TEST0001 /harness/workflows/agents     # HTTP 200, "mock": true
PY yield_addons/check_multiuser.py http "$G" TEST0001 /api/pty                      # HTTP 403
PY yield_addons/check_multiuser.py ws-refused "$G" TEST0001 --origin http://evil.example   # WS REFUSED status=403
PY yield_addons/check_multiuser.py chat "$G" TEST0001 "한 문장으로 인사해 줘" --origin "$G"   # 끝에 답 한 줄
PY yield_addons/check_multiuser.py http "$G" TEST0001 "/harness/results/<rid>?session_id=<sid>"    # HTTP 200
PY yield_addons/check_multiuser.py http "$G" TEST0002 "/harness/results/<rid>?session_id=<sid>"    # HTTP 404
```

**하지 말 것.** 게이트웨이 코드를 고치지 않습니다. 빠진 경로를 nginx에서 우회해 다른 경로로 바꾸지 않습니다. `yagent_ui.py`를 게이트웨이에 직접 복사하지 않습니다. 이것은 백엔드 담당의 일입니다.

**프롬프트.** FW-W5.

---

### W6. 쿠버네티스 배포

**목표.** React pod를 쿠버네티스에 배포하고, 사내 주소에서 화면과 채팅이 되게 합니다.

**입력.** W4의 이미지와 설정, W5의 결과, WD-2, WD-3, WD-6, 백엔드 S17.

**할 일.**

1. 이미지를 사내 레지스트리에 올립니다. 레지스트리 주소와 태그 규칙은 템플릿 배포 설정을 따릅니다(**미확정**이면 묻습니다).
2. Deployment, Service, Ingress를 템플릿의 배포 방식으로 씁니다. 다음을 지킵니다.
   - 컨테이너 포트는 8080입니다.
   - 상태 확인(liveness, readiness)은 `GET /healthz`입니다. 쿠키가 필요 없고 nginx가 직접 200을 줍니다. `/api/health`는 쿠키가 없으면 401이므로 상태 확인에 쓰지 않습니다.
   - React pod는 상태가 없습니다. replica를 2 이상으로 늘려도 됩니다. FastAPI pod는 백엔드 S17대로 replica 1입니다.
   - React pod에 환경 변수와 비밀값은 필요 없습니다. FastAPI 주소는 설정 파일에 들어 있습니다(W4).
3. Ingress가 WebSocket을 통과시키고 유휴 시간 제한이 충분히 긴지 확인합니다(**미확정**, WD-2). 맵 질문은 도구 실행이 몇 분 걸리고 그동안 WebSocket에 메시지가 오지 않을 수 있습니다. ingress-nginx를 쓰면 기본 `proxy-read-timeout`이 60초라서 맵 질문 도중 연결이 끊길 수 있습니다. 이 경우 Ingress 주석으로 3600초 이상을 요청합니다. 예: `nginx.ingress.kubernetes.io/proxy-read-timeout: "3600"`, `nginx.ingress.kubernetes.io/proxy-send-timeout: "3600"`. 다른 Ingress 제품이면 그 제품의 같은 설정을 묻습니다.
4. 사내 프록시가 `lastuser` 쿠키를 React pod로 가는 요청에 붙이는지 확인합니다. 프록시가 사용자가 보낸 `lastuser`를 항상 덮어쓰는지도 확인합니다(**미확정**, WD-7, 백엔드 D-15). 덮어쓰지 않으면 사용자가 쿠키를 바꿔 다른 사번으로 행세할 수 있습니다.
5. 배포 뒤 시험은 두 곳에서 나눠 합니다.
   - **프록시를 거치지 않는 시험 주소**: `kubectl -n <네임스페이스> port-forward svc/<React 서비스> 8080:8080`으로 연 `http://127.0.0.1:8080`. 사람이 허락한 경우에만 씁니다. 여기서 W4 확인 명령 전체(쿠키 없음 401, `TEST0001`과 `TEST0002`, 다른 Origin 403)를 실행합니다. 쿠키를 직접 넣는 시험은 이 주소에서만 의미가 있습니다.
   - **사내 주소**(`https://<사내 Y-Agent 주소>`): 프록시가 쿠키를 붙이므로 쿠키를 빼거나 바꿔도 401이나 다른 사번이 나오지 않는 것이 정상일 수 있습니다. 여기서는 사람이 준비한 서로 다른 두 시험 계정으로 로그인해 분리를 확인합니다(WR-10). 실제 사번이 붙으므로 사번 값을 출력하지 않습니다. meta와 저장소 값은 있는지, 형식이 맞는지만 `True`/`False`로 확인합니다.
6. 운영 설정의 문법을 pod 안에서 확인합니다: `kubectl -n <네임스페이스> exec <React pod 이름> -- nginx -t`.

**완료 조건.**

- 프록시를 거치지 않는 시험 주소에서 W4 확인 명령의 기대값이 모두 맞습니다.
- 사내 주소에서 아래 확인 명령의 기대값이 맞고, 두 시험 계정의 분리(WR-10)를 확인했습니다.
- pod 안 `nginx -t`가 성공합니다.
- 맵 질문(WR-3)이 끝까지 끊기지 않습니다.
- 쿠키를 바꿔 보내는 위조 시험의 결과(자기 사번으로 처리, 또는 거절)를 기록했습니다.

**확인 명령.** 프록시를 거치지 않는 시험 주소에서는 W4의 확인 명령을 `N=http://127.0.0.1:8080`으로 다시 실행합니다. 사내 주소와 클러스터에서는 다음을 실행합니다. 사내 주소 명령은 프록시가 붙인 쿠키를 쓰도록 브라우저와 같은 경로(사내 PC, 사내 프록시 설정)에서 실행합니다.

```sh
U=https://<사내 Y-Agent 주소>
curl -s -o /dev/null -w '%{http_code}\n' "$U/healthz"                                       # 200
curl -s "$U/" | grep -c '<meta name="yield-employee" content="[A-Za-z0-9_-]\{1,32\}">'      # 1 (값은 출력하지 않음)
kubectl -n <네임스페이스> exec <React pod 이름> -- nginx -t                                 # syntax is ok, test is successful
kubectl -n <네임스페이스> get pods -l <React pod 레이블>             # Running, READY 1/1
kubectl -n <네임스페이스> describe ingress <Ingress 이름> | grep -i timeout
```

**하지 말 것.** Ingress에서 `/api/`, `/harness/`를 FastAPI로 따로 보내도록 바꾸지 않습니다. 사람이 그 방식을 정했을 때만 합니다(WD-6). React pod 이미지에 비밀값을 넣지 않습니다.

**프롬프트.** FW-W6.

---

### W7. Windows 앱(Electron)

**목표.** 사내 주소를 띄우는 Windows 설치 파일(`.exe`, NSIS)을 만들고 시험합니다.

**입력.** `yield_addons/yagent_frontend/desktop/`(`main.cjs`, `electron-builder.cjs`, `windows-update.cjs`, `package.json`), WD-1, WD-4, WD-5, W6의 사내 주소.

**앱이 하는 일(코드).**

- 창에 띄우는 주소는 하나입니다. 개발 모드는 환경 변수 `YORI_APP_URL`, 설치본은 빌드할 때 `YORI_APP_URL`이 `package.json`의 `deploymentUrl`로 들어간 값입니다(`electron-builder.cjs:3`, `:13`, `main.cjs:14-16`). 주소 끝에 `?desktop=1`을 붙입니다(`main.cjs:18`).
- `build:win`은 `https:` 주소만 받습니다. `http:` 주소는 `ALLOW_HTTP_APP_URL=1`을 함께 줘야 빌드됩니다(`electron-builder.cjs:4-8`). 운영 빌드는 `https:`만 씁니다.
- 앱은 쿠키를 넣지 않습니다. 사내 프록시가 `lastuser`를 붙여야 합니다. 앱의 요청에도 프록시가 쿠키를 붙이는지는 **미확정**입니다(WD-7).
- 자동 업데이트는 `<deploymentUrl의 출처>/desktop-updates/`를 읽습니다(`electron-builder.cjs:14`). 경로가 `/`로 시작하므로 base 경로와 상관없이 출처의 맨 위입니다. 이 경로를 내주는 서버는 아직 없습니다(**미확정**, WD-5). 업데이트는 메뉴에서 사용자가 눌러야 확인합니다(`windows-update.cjs`).

**할 일.**

1. Windows PC에서 `desktop` 폴더로 가서 `npm ci`를 합니다. `electron` 패키지는 설치 중에 Electron 실행 파일을 GitHub에서 받습니다. 인터넷이 막혀 있으면 실패합니다. 사내 미러가 있으면 `ELECTRON_MIRROR`를 씁니다. 없으면 인터넷이 되는 PC의 Electron 캐시 폴더(`%LOCALAPPDATA%\electron\Cache`)를 반입합니다. 캐시는 대상과 같은 Windows x64 PC에서 채우고, 그 PC의 네트워크를 끊은 상태에서 `npm ci`와 `npm run build:win`이 성공하는지 확인한 뒤 반입합니다. 어느 쪽인지 묻습니다(WD-1).
2. 개발 모드로 먼저 띄웁니다. 처음에는 작은 마스코트 창(90×100)이 뜨고, 누르면 대화창(360×670)으로 펼쳐집니다(실측, macOS 개발 모드).
3. 설치본을 만듭니다. `electron-builder`도 NSIS 도구를 GitHub에서 받습니다. 막혀 있으면 `ELECTRON_BUILDER_BINARIES_MIRROR`나 캐시 폴더(`%LOCALAPPDATA%\electron-builder\Cache`) 반입이 필요합니다.
4. 코드 서명을 확인합니다(**미확정**, WD-4). 서명하지 않으면 설치할 때 Windows SmartScreen 경고가 납니다. 서명 인증서와 비밀번호(`CSC_LINK`, `CSC_KEY_PASSWORD`)는 비밀값입니다. 사람이 빌드 PC의 환경에 넣습니다. 당신은 값을 보거나 쓰지 않습니다.
5. 설치본을 다른 Windows PC에 설치하고 WR-12를 합니다.
6. 새 버전을 낼 때는 `desktop/package.json`의 `version`을 올립니다. 올리지 않으면 자동 업데이트가 새 버전을 찾지 못합니다.
7. 자동 업데이트를 쓰기로 정했으면(WD-5) 빌드 결과 `desktop\dist\`의 `latest.yml`, 설치 파일, `.blockmap`을 `/desktop-updates/`에 올리는 방법을 사람에게 제안합니다. 예: React pod nginx에 `location /desktop-updates/`를 더하고 볼륨에서 냅니다. 부록 A를 바꾸는 일이므로 사람이 정한 뒤에 합니다. 그다음 옛 버전 설치본을 설치한 PC에서 메뉴의 "앱 업데이트 확인"으로 새 버전이 받아지고 설치되는지 시험합니다.
8. 자동 업데이트를 쓰지 않기로 정했어도 앱 메뉴에는 "앱 업데이트 확인"이 남습니다(`main.cjs`가 항상 메뉴를 붙입니다). 누르면 "업데이트를 확인하거나 다운로드하지 못했어요"가 뜹니다. 앱 코드를 고치지 않고 이 동작을 알려진 한계로 `FRONTEND_DECISIONS.md`에 적습니다.

**완료 조건.**

- `desktop\dist\` 아래 `.exe`가 생겼습니다.
- 설치한 앱에서 WR-12가 통과합니다.
- 서명 여부와 자동 업데이트 여부를 `FRONTEND_DECISIONS.md`에 적었습니다.
- 자동 업데이트를 쓰면 `/desktop-updates/latest.yml`이 200이고, 옛 버전에서 새 버전으로 갱신이 성공했습니다. 쓰지 않으면 업데이트 메뉴의 실패 메시지를 한계로 기록했습니다.

**확인 명령.** Windows PowerShell, `desktop` 폴더에서 실행합니다.

```powershell
npm ci
$env:YORI_APP_URL = "https://<사내 Y-Agent 주소>/"
npm start                                    # 개발 모드 창. 닫으면 다음으로
npm run build:win
Get-ChildItem dist -Filter *.exe | Select-Object Name, Length
Get-ChildItem dist -Filter latest.yml | Select-Object Name
git status --short .                         # package-lock.json 변경 없음. dist/는 git에서 제외됨
```

**하지 말 것.** `main.cjs`, `preload.cjs`를 고치지 않습니다. 운영 빌드에 `ALLOW_HTTP_APP_URL=1`을 쓰지 않습니다. 서명 인증서 파일을 저장소에 넣지 않습니다. macOS에서 Windows 설치본을 교차 빌드하지 않습니다(Wine이 필요하고 시험하지 않았습니다).

**프롬프트.** FW-W7.

---

### W8. 수용 테스트

**목표.** 사내 주소에서 4장의 수용 테스트를 모두 합니다.

**입력.** 4장, W6의 사내 주소, W7의 설치본.

**할 일.**

1. 4장의 WR-1~WR-12를 순서대로 합니다. 쿠키를 직접 넣는 시험(`TEST0001`, `TEST0002`)은 프록시를 거치지 않는 시험 주소에서만 합니다(W6 할 일 5). 사내 주소에서는 프록시가 실제 사번 쿠키를 붙입니다. 이때는 사람이 준비한 시험 계정 두 개를 쓰고, 결과에 사번을 적지 않습니다.
2. 항목마다 결과(통과/실패), 근거(명령 출력의 핵심 줄 또는 캡처 파일 이름)를 `FRONTEND_PROGRESS.md`에 적습니다.
3. 실패는 5장(알려진 한계)에 있는 것인지 먼저 봅니다. 알려진 한계면 "알려진 한계 N"이라고 적고 넘어갑니다. 아니면 6장을 보고, 그래도 모르면 묻습니다.

**완료 조건.** WR-1~WR-11이 통과하거나 알려진 한계로 기록됐습니다. W7을 했으면 WR-12도 같습니다.

**확인 명령.** 4장의 각 항목에 있습니다.

**하지 말 것.** 실패한 항목을 "대체로 됨"으로 적지 않습니다. 화면이나 백엔드 코드를 고쳐 통과시키지 않습니다.

**프롬프트.** FW-W8.

---

## 4. 수용 테스트 (WR-1~WR-12)

`R`은 사내 주소입니다. 브라우저 항목은 사내 프록시를 거쳐 접속한 화면에서 합니다. 2026-12-09 개발 환경 결과는 "개발 환경" 열에 적었습니다.

| 번호 | 항목 | 방법 | 기대 결과 | 개발 환경 |
| --- | --- | --- | --- | --- |
| WR-1 | 로그인 | 프록시를 거치지 않는 시험 주소(W6 할 일 5)에서 `check_multiuser.py http $R - /api/health`, `... TEST0001 /api/health`. 사내 주소에서 시험 계정으로 브라우저로 `/` 열기 | 401, 200. 사내 주소에서 화면이 뜨고, 개발자 도구 콘솔의 `/^[A-Za-z0-9_-]{1,32}$/.test(localStorage.getItem('yield-employee') ?? '')`가 `true`. 값 자체는 출력하지 않음 | 통과(nginx 경유 실측) |
| WR-2 | 일반 질문 스트리밍 | 새 대화에서 "수율이 뭔지 한 문장으로 답해 줘" | 답이 몇 초 안에 시작해 글자가 늘어나며 표시. 개발자 도구 네트워크 탭의 WS 행 `/api/ws` 상태 101 | 통과(nginx 경유 실측, 답 11초) |
| WR-3 | 맵 질문과 fail 이름 색, 범례 | "<데이터가 있는 날짜>에 fabout된 자재들 pt1h/pt1c map 보여줘". 되물으면 답함 | 웨이퍼 맵(HTML, PNG)이 표시. 범례가 `통과 (die 수)`, fail 이름(PRMT_SEQ 순), 필요하면 `기타/미분류`. 맵 위에 마우스를 올리면 좌·우 BIN 아래에 fail 이름. 범례가 `통과, 좌측 불량, 우측 불량, 양측 불량` 4개면 fail 이름 색이 적용되지 않은 것(fallback). 결과의 `scope.bin_fail_colors.fallback_reason`을 기록 | 통과(CLI 경로 실측, 4SA PT1C 25종, 4SS PT1H 25종). 화면 경로는 미측정 |
| WR-4 | 다운로드 | WR-3 결과의 다운로드 링크 | 파일 저장. 주소가 `/api/plugins/yield/artifacts/...?session_id=...&download=1` | 통과(라우터 실측) |
| WR-5 | 대화 다시 열기 | WR-3의 대화를 왼쪽 목록에서 다시 엶 | 맵과 세션 맵 갤러리가 다시 표시 | 통과(라우터 실측) |
| WR-6 | 스킬 | 왼쪽 메뉴 "스킬" | 스킬 목록과 상세 본문 표시. 켜고 끄기 뒤 새로 고쳐도 상태 유지 | 통과(라우터 실측, 57개) |
| WR-7 | MCP | 왼쪽 메뉴 "MCP 서버". 시험 서버 추가, 편집, 끄기, 삭제 | 각 동작 반영. 편집할 때 가려진 환경 변수 값을 그대로 두면 저장된 값 유지 | 통과(라우터 실측) |
| WR-8 | 워크플로(모의) | 왼쪽 메뉴 "워크플로" | 스튜디오가 열리고 맨 위에 "모의 화면" 띠. 단계 실행 결과가 `[모의]`로 시작 | 통과(라우터 실측) |
| WR-9 | 답변 중 전송 | 답이 나오는 동안 새 질문을 보냄. 바쁠 때 전송 방식이 "Stop and send"(서버 설정 `interrupt`)일 때 | 앞 답이 멈추고 새 질문의 답이 나옴. 다시 열어도 새 질문이 기록에 있음 | 통과(라우터 실측, 2회) |
| WR-10 | 사번 2명 분리 | 프록시를 거치지 않는 시험 주소에서 `TEST0001`과 `TEST0002`로 각각 대화하고 `check_multiuser.py http $R TEST0002 /api/sessions --full`. 사내 주소에서는 서로 다른 두 시험 계정으로 각각 대화하고 목록 비교 | `TEST0002` 목록에 `TEST0001`의 세션 ID가 없음. `TEST0002`로 `TEST0001`의 결과 요청은 404(W5 마지막 두 줄) | 통과(nginx 경유 실측) |
| WR-11 | 같은 PC에서 사번 바뀜 | 프록시를 거치지 않는 시험 주소에서 `TEST0001`로 쓰던 브라우저의 쿠키만 `TEST0002`로 바꾸고 새로 고침. 사내 주소에서는 같은 PC에서 두 시험 계정으로 차례로 로그인 | 앞 사번의 화면 상태(최근 대화 선택 등)가 남지 않음 | 코드 확인(`entry.tsx` `resetEmployeeStorage`) |
| WR-12 | Windows 앱 | W7 설치본 실행 | 마스코트 창, 펼치면 대화창. WR-2를 앱에서 다시 해 통과. 맵 결과의 "원본 열기"가 앱 안 새 창에서 열리고 외부 주소는 막힘 | macOS 개발 모드만 실측. Windows 설치본은 미측정 |

WR-3에서 오늘 날짜로 물었는데 그날 측정이 없으면 모델이 "맵 없음"으로 답합니다. 화면 문제가 아닙니다. 데이터가 있는 날짜로 다시 묻습니다.

---

## 5. 알려진 한계

이 목록에 있는 것은 수용 테스트에서 실패로 보지 않고 "알려진 한계 N"으로 기록합니다.

1. **워크플로 스튜디오는 모의입니다.** 소스가 없고 빌드 결과(`public/workflow-studio/`)만 있습니다. `/harness/workflows/agents`, `/harness/workflows/execute-step`은 고정 답을 주고, `/harness/workflows/hooks/*`, `/harness/workflow-demo/*`는 501입니다. 실제 에이전트와 잇는 계약은 정해지지 않았습니다(WD-9 아래 비고).
2. **큰 세션 맵 갤러리가 입력창과 겹쳐 보일 수 있습니다.** 갤러리가 대화 아래에 붙습니다. 모양 문제이고 기능은 동작합니다.
3. **`/legacy/` 화면(예전 web_console)에는 답변 중 전송 버그가 남아 있습니다.** 답변 도중 보낸 새 질문이 서버로 가지 않습니다. 새 화면(`/`)은 고쳤습니다. 사내 배포는 `/legacy/`를 내지 않으므로 영향이 없습니다.
4. **맵 질문에서 alias 자재 합치기가 실행마다 다를 수 있습니다.** 모델이 지침(ALIAS_LOT_ID 조회)을 건너뛰는 경우가 있었습니다. 모델 변동이고, 주인 결정으로 그대로 둡니다. 화면 문제가 아닙니다.
5. **비슷한 fail 색이 있습니다.** fail 이름 51개에 색을 하나씩 주므로 가까운 색이 생깁니다(예: TPD(H)와 IDDQ(F)). 범례의 개수와 hover의 이름으로 구분합니다.
6. **PNG 맵에서 재측정이 덮어써집니다.** PNG 패널은 LOT과 wafer로만 묶어서, 같은 wafer를 다시 측정했으면 같은 좌표가 나중 측정으로 덮입니다. HTML 맵은 측정마다 패널을 나눕니다.
7. **새 대화 첫 질문 직후 404가 1~3번 납니다.** `GET /api/sessions/{id}/messages`와 `GET /api/plugins/yield/sessions/{id}`가 세션 행이 생기기 전에 불려서 생깁니다. 다음 조회는 200이고 화면에 영향이 없습니다(실측).
8. **첫 `prompt.submit`이 한 번 4000 오류를 받습니다.** 화면이 `submission_id`를 넣어 보내고, 원본 Hermes가 거부하면 화면이 그 필드를 빼고 다시 보내 성공합니다. 개발자 도구에 보이지만 정상입니다.
9. **MCP 편집에서 가림값 모양의 새 값을 넣을 수 없습니다.** 기존 환경 변수에 `***`나 `abcd...wxyz` 모양의 실제 값을 넣으면 409로 막힙니다.

---

## 6. 자주 나는 문제와 대처

| 증상 | 원인 | 대처 |
| --- | --- | --- |
| 질문을 보내도 답이 안 오고, 개발자 도구에 `/api/ws`가 101이 아님 | nginx에 WebSocket 업그레이드 헤더가 없음. 또는 Ingress가 WebSocket을 막음 | 부록 A의 `Upgrade`, `Connection`, `proxy_http_version 1.1` 세 줄이 있는지 확인. Ingress 담당에게 WebSocket 허용 확인(WD-2) |
| 맵 질문 도중 연결이 끊기고 "재연결" 표시 | nginx 또는 Ingress의 유휴 시간 제한(ingress-nginx 기본 60초) | nginx `proxy_read_timeout 3600s` 확인. Ingress 주석 `proxy-read-timeout` 요청(W6 할 일 3) |
| 답이 한꺼번에 늦게 나옴 | 중간에서 응답을 버퍼링 | nginx `proxy_buffering off` 확인. Ingress에도 버퍼링 설정이 있는지 확인 |
| WebSocket 연결과 POST가 403 `origin not allowed` | nginx가 `Host`를 바꿈(`$host` 사용) 또는 Ingress, 프록시가 `Host`를 바꿈 | nginx `proxy_set_header Host $http_host;` 확인(1.4절). 프록시가 바꾸면 백엔드 허용 Origin 설정이 필요하므로 질문으로 올림 |
| 모든 `/api/`가 401 `lastuser cookie missing or invalid` | 쿠키가 nginx까지 오지 않음. 또는 쿠키 형식이 `[A-Za-z0-9_-]{1,32}`가 아님 | 브라우저 개발자 도구에서 요청의 `Cookie` 헤더 확인. 프록시가 이 주소에 쿠키를 붙이는지 확인(WD-7). 로컬 시험이면 W3 할 일 4 |
| 화면은 뜨는데 `/api/`가 401이 아니라 nginx 404 HTML | nginx의 `location ~ ^/(api|harness)/` 블록이 없거나 순서가 바뀜 | 부록 A 원문과 비교 |
| 글꼴이 기본 글꼴로 보이고, 아이콘이나 마스코트 이미지가 깨짐 | 정적 파일 404. 화면이 `/fonts/`, `/icons/`, `/workflow-studio/`, `/y-agent-*.png`를 절대 경로로 부름(`dist/index.html`, `src/web/Workflows.tsx:9`) | `dist`를 nginx 문서 루트 맨 위에 그대로 복사했는지 확인. 화면을 `/`가 아닌 하위 경로에 두면 이 경로가 모두 깨집니다(WD-6) |
| 워크플로 메뉴가 없음 | `.env.production` 없이 빌드함 | `harness_console/.env.production`에 `VITE_YAGENT_WORKFLOWS=1`이 있는지 확인하고 다시 빌드 |
| 워크플로 화면이 빈 화면 | `/workflow-studio/index.html` 404 | 위 정적 파일 404와 같음 |
| 빌드 실패: `connectors/data`에서 모듈을 찾지 못함 | `src/hermes/app/capabilities/connectors/data/` 소스 누락. 원 출처에서 `.gitignore`의 `data/` 규칙으로 빠진 이력이 있음 | W0 할 일 4. 파일 6개가 없으면 묻습니다. 다른 곳에서 추측해 채우지 않습니다 |
| `npm ci` 실패: `ENOTFOUND`, `ETIMEDOUT`, `E401` | 레지스트리에 닿지 못함, 또는 미러 인증 | WD-1. 토큰은 사람이 넣습니다 |
| `npm ci` 실패: `ENAMETOOLONG`, `EPERM`, 경로 관련 | Windows 260자 경로 제한 | W1 할 일 4 |
| `electron` 설치나 `build:win`이 다운로드에서 멈춤 | Electron 실행 파일과 NSIS 도구를 GitHub에서 받음 | W7 할 일 1, 3. 미러 또는 캐시 반입 |
| `build:win`이 `Set YORI_APP_URL ...` 오류로 멈춤 | `YORI_APP_URL`이 없거나 `http:` 주소 | `https:` 사내 주소를 넣음 |
| 앱 창이 마스코트 크기에서 커지지 않음 | 앱이 Y-Agent 화면이 아닌 다른 화면(예: `/legacy/`)을 띄움 | `YORI_APP_URL`이 사내 주소의 `/`인지 확인 |
| 앱이 401 화면을 보임 | 앱 요청에 프록시가 쿠키를 붙이지 않음 | WD-7. 앱 코드에 쿠키를 넣지 않습니다 |
| 사번을 바꿨는데 앞 사람 대화가 선택돼 있음 | `index.html`에 `yield-employee` meta가 없음 | nginx `sub_filter` 줄과 `location = /index.html` 블록 확인. `curl ... "$N/" | grep yield-employee` |
| 화면 갱신 뒤에도 옛 화면이 보임 | `index.html`이 캐시됨 | `index.html`에 `Cache-Control: no-store`가 붙는지 확인(부록 A) |
| `/harness/skills`, `/harness/mcp/servers`가 404나 502 | 게이트웨이에 화면 브리지가 없음 | 백엔드 S12 할 일 7이 덜 끝남. W5에서 질문으로 올립니다 |

---

## 7. 사람이 정해야 할 것 (미확정 사항)

| 번호 | 정할 것 | 관련 단계 | 추천과 이유 |
| --- | --- | --- | --- |
| WD-1 | 사내 npm 미러가 있는지, 주소와 인증 방법. Electron 실행 파일과 electron-builder 도구(NSIS)를 받을 미러나 캐시 반입 방법 | W1, W2, W7 | 미러가 있으면 미러. 없으면 인터넷 되는 PC에서 같은 lock으로 받은 캐시를 반입. 화면을 고치지 않으면 웹 배포(W3~W6)에는 npm이 필요 없음 |
| WD-2 | 사내 표준 nginx 이미지와 Ingress 제품. Ingress가 WebSocket을 허용하는지, 유휴 시간 제한을 늘릴 수 있는지 | W4, W6 | 유휴 시간 3600초 이상. 맵 작업이 몇 분 걸림 |
| WD-3 | FastAPI pod의 쿠버네티스 Service 이름, 네임스페이스, 포트 | W4 | 클러스터 안 주소(`<서비스>.<네임스페이스>.svc.cluster.local:<포트>`) |
| WD-4 | Windows 앱 코드 서명 여부, 인증서와 서명할 PC | W7 | 서명. 서명하지 않으면 설치할 때마다 SmartScreen 경고 |
| WD-5 | Windows 앱 배포 방법과 자동 업데이트. `/desktop-updates/`를 어디서 낼지 | W7 | 자동 업데이트를 쓰면 React pod nginx에 `/desktop-updates/` 위치를 더하고 볼륨에서 냄. 안 쓰면 사내 배포 시스템으로 설치본 배포 |
| WD-6 | 화면의 base 경로. 사내 주소의 `/`에 둘지, 하위 경로(예: `/yagent/`)에 둘지. Ingress에서 `/api/`를 직접 FastAPI로 보낼지 | W4, W6 | 전용 호스트 이름의 `/`. 화면이 `/fonts/`, `/assets/`, `/api/ws` 등을 절대 경로로 부르므로 하위 경로면 화면 빌드 설정과 코드를 바꿔야 함. Ingress 경로 분기도 같은 출처라 동작하지만 경로 규칙이 두 곳에 생기므로 nginx 한 곳을 추천 |
| WD-7 | 사내 프록시가 `lastuser` 쿠키를 브라우저와 Windows 앱 요청 모두에 붙이는지, 사용자가 보낸 값을 덮어쓰는지. 사번 원문을 `index.html` meta에 넣어도 되는지 | W4, W6, W7 | 프록시가 항상 덮어씀(백엔드 D-15와 같은 질문). meta는 쿠키 원문(부록 A)으로 시작하고, 안 되면 nginx njs로 해시를 넣거나 `index.html`만 게이트웨이가 내게 함 |
| WD-8 | 운영에 쓸 `dist`. 커밋된 `dist`를 쓸지, 사내에서 다시 빌드한 것을 쓸지 | W2, W4 | 화면을 고치지 않았으면 커밋된 `dist`. 사내 빌드로 바꾸면 W2의 비교 결과를 근거로 남김 |
| WD-9 | 화면 브리지(2.2절)를 게이트웨이로 옮기는 일을 백엔드 이식 어느 단계에 넣을지 | W5 | 정해짐. 백엔드 설명서 S12 할 일 7에 추가됨. `yield_addons/tests/test_yagent_ui.py`는 `test_gateway_yagent_ui.py`로 옮김. 비고: 워크플로 스튜디오의 실제 연결(소스 저장소, `/harness/workflows/*` 계약, 실제 에이전트 실행 위치)은 원 작성자와 따로 정할 일이고 이번 이식은 모의 그대로 |

---

## 부록 A. React pod nginx 설정 원문

2026-12-09에 개발 환경에서 `nginx:1.27-alpine` 컨테이너로 시험한 설정입니다(실측). 시험할 때는 `<FASTAPI_SERVICE>:<PORT>` 자리에 개발 라우터 주소를 넣었습니다. 결과는 다음과 같습니다.

- `nginx -t` 통과.
- `/`에 `<meta name="yield-employee" content="TEST0001">`와 `Cache-Control: no-store`. 쿠키 형식이 틀리면 `content=""`.
- `/fonts/PretendardVariable.woff2`, `/workflow-studio/index.html`, `/y-agent-mascot.png` 200, 없는 파일 404.
- `/api/health` 쿠키 없음 401, 있음 200. `/harness/products`, `/harness/skills` 200.
- 같은 출처 WebSocket 101과 JSON-RPC 응답, 다른 Origin WebSocket 403. 같은 출처 POST 200, 다른 Origin POST 403.
- 브라우저(Chromium)로 화면을 열어 일반 질문 스트리밍 성공, 두 사번 세션 분리 확인.

```nginx
# Y-Agent 화면 pod: 정적 파일은 직접, 백엔드 경로는 FastAPI pod로 같은 출처 중계
map $http_upgrade $connection_upgrade {
    default upgrade;
    ''      '';
}

# 사번 표시(yield-employee). 쿠키 형식이 게이트웨이 규칙과 같을 때만 넣습니다.
map $cookie_lastuser $yield_employee {
    "~^[A-Za-z0-9_-]{1,32}$" $cookie_lastuser;
    default "";
}

upstream yagent_backend {
    server <FASTAPI_SERVICE>:<PORT>;
    keepalive 16;
}

server {
    listen 8080;
    server_name _;
    root /usr/share/nginx/html;

    client_max_body_size 0;

    # 쿠버네티스 상태 확인. 쿠키 없이 200
    location = /healthz {
        access_log off;
        default_type text/plain;
        return 200 "ok\n";
    }

    # 백엔드 경로: /api/(WebSocket /api/ws 포함), /harness/
    location ~ ^/(api|harness)/ {
        proxy_pass http://yagent_backend;
        proxy_http_version 1.1;
        proxy_set_header Host $http_host;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection $connection_upgrade;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_buffering off;
        proxy_request_buffering off;
        proxy_read_timeout 3600s;
        proxy_send_timeout 3600s;
        proxy_connect_timeout 10s;
    }

    # 첫 화면: 캐시하지 않고 사번 표시를 넣습니다.
    location = /index.html {
        add_header Cache-Control "no-store" always;
        sub_filter_once on;
        sub_filter '</head>' '<meta name="yield-employee" content="$yield_employee"></head>';
    }

    # 이름에 해시가 붙은 파일
    location ~ ^/(assets|workflow-studio/assets)/ {
        add_header Cache-Control "public, max-age=31536000, immutable" always;
        try_files $uri =404;
    }

    location = / {
        rewrite ^ /index.html last;
    }

    # 그 밖의 정적 파일(/fonts, /icons, /workflow-studio, /y-agent-*.png). 없으면 404
    location / {
        add_header Cache-Control "no-cache" always;
        try_files $uri =404;
    }
}
```

각 줄이 필요한 이유는 다음과 같습니다. 바꾸고 싶으면 이 표의 이유를 보고 묻습니다.

| 줄 | 이유 |
| --- | --- |
| `map $http_upgrade $connection_upgrade` | WebSocket 업그레이드 요청에만 `Connection: upgrade`를 붙이고, 일반 요청은 keepalive를 씁니다 |
| `map $cookie_lastuser $yield_employee` | 사번 표시에 넣을 값. 형식이 틀린 쿠키는 빈 값이라 HTML에 이상한 글자가 들어가지 않습니다 |
| `keepalive 16` | FastAPI pod로 가는 연결을 재사용합니다 |
| `client_max_body_size 0` | 파일 올리기(`POST /api/files/upload`) 크기를 nginx가 막지 않게 합니다. 지금 라우터도 제한이 없습니다(`router.py` `client_max_size=0`) |
| `location = /healthz` | 쿠키 없이 답하는 상태 확인. `/api/health`는 쿠키가 없으면 401입니다 |
| `location ~ ^/(api\|harness)/` | 화면이 부르는 백엔드 경로 전체(2.1절). 새 `/api/*` 경로가 생겨도 따로 고칠 필요가 없습니다 |
| `proxy_http_version 1.1`, `Upgrade`, `Connection` | WebSocket `/api/ws` 업그레이드 중계 |
| `proxy_set_header Host $http_host` | 게이트웨이 Origin 검사가 브라우저의 `host:port`와 비교합니다(1.4절). `$host`로 바꾸면 403 |
| `proxy_buffering off`, `proxy_request_buffering off` | 스트리밍 응답을 바로 넘기고, 올리는 파일을 디스크에 모으지 않습니다 |
| `proxy_read_timeout 3600s`, `proxy_send_timeout 3600s` | 맵 작업 몇 분 동안 메시지가 없어도 WebSocket을 끊지 않습니다 |
| `Cookie` 관련 줄 없음 | nginx는 `Cookie` 헤더를 기본으로 그대로 넘깁니다. 쿠키를 지우거나 바꾸는 줄을 넣지 않습니다 |
| `location = /index.html`, `sub_filter` | 사번 표시 삽입(1.5절)과 캐시 금지. 화면을 갱신하면 바로 새 화면을 받습니다 |
| `location ~ ^/(assets\|workflow-studio/assets)/` | 파일 이름에 해시가 있어 오래 캐시해도 됩니다. 라우터와 같은 규칙입니다(`yagent_ui.py:51-53`) |
| `location = /` | `/`를 `index.html`로 보냅니다. 화면은 HashRouter라서 그 밖의 경로를 `index.html`로 돌릴 필요가 없습니다 |
| `location /`, `try_files $uri =404` | 없는 정적 파일은 404. `index.html`로 돌리면 깨진 경로가 HTML을 받아 원인을 찾기 어렵습니다 |

---

## 부록 B. 진행 기록 양식

`docs/porting/FRONTEND_PROGRESS.md`에 단계마다 아래 양식으로 씁니다.

```markdown
## W<번호> <단계 이름>
- 시작: <날짜 시각>
- 끝: <날짜 시각> (진행 중이면 비움)
- 상태: 완료 | 진행 중 | 멈춤(WQ-<번호>)
- 실행한 명령과 핵심 출력:
  - `<명령>` → `<핵심 줄>`
- 완료 조건 확인:
  - [x] <조건> (근거: <출력 줄 또는 캡처 파일>)
- 바꾼 파일: <경로 목록 또는 "없음">
- 남은 문제: <없으면 "없음">
```

맨 위에는 한 번만 다음을 적습니다.

```markdown
# 화면 이식 진행 기록
- 템플릿 루트: <경로>
- HERMES 루트: <경로>
- 백엔드 진행 상황(마지막으로 끝난 S 단계): S<번호> (<날짜> 확인)
```
