# Yield 에이전트 백엔드 사내 이식 설명서

이 문서는 사내 코딩 에이전트(사내 LLM)가 혼자 읽고 Yield 수율 분석 에이전트의 백엔드를 사내 FastAPI 템플릿 구조로 옮기도록 쓴 설명서입니다. 프론트엔드는 범위가 아닙니다.

프론트엔드 화면은 `yield_addons/yagent_frontend`(Y-Agent 웹 화면 `harness_console/dist`와 Electron 앱 `desktop`)에 있고, 지금은 `router.py`가 `/`에서 내주며 그 화면이 부르는 `/harness/skills*`, `/harness/mcp/servers*`, `/harness/workflows/*`(모의)를 `yield_addons/yagent_ui.py`가 받습니다. 화면을 React pod로 분리해 배포하면 그 pod의 nginx가 `/api/*`와 `/harness/*`(WebSocket `/api/ws` 업그레이드 포함)를 FastAPI pod로 같은 출처 중계해야 합니다. 화면 코드가 같은 출처를 전제로 하므로 이렇게 하면 프론트 변경 없이 쿠키(`lastuser`)와 Origin 검사가 그대로 통하고, 이 경우에도 `yagent_ui.py`의 브리지는 FastAPI 쪽에 남깁니다(S12 할 일 7).

- 원본 코드: `yield-hermes` 저장소, 브랜치 `yield/original-plus-tools`, 커밋 안 된 작업 트리 포함(2026-12-06 기준).
- 사내에서는 이 저장소를 사내 FastAPI 템플릿 저장소 안 `vendor/yield-hermes`로 들여옵니다(2.5절). 템플릿 저장소 하나가 한 프로젝트이고 한 배포 단위입니다.
- 경로 규칙:
  - Hermes 쪽 경로는 Hermes 루트(`<템플릿 루트>/vendor/yield-hermes`) 기준 상대 경로입니다. 예: `yield_addons/router.py:413`, `scripts/run_tests.sh`.
  - `PY`, `HT`로 시작하는 Hermes 쪽 명령은 Hermes 루트에서 실행합니다.
  - 템플릿 쪽 경로(`docs/porting/`, `app/`, `vendor/VENDOR.md`)와 `TPY`, `git` 명령은 템플릿 루트 기준입니다. 단계 안에서 다르게 적은 곳은 그 지시를 따릅니다.
- 행 번호는 2026-12-06 작업 트리 기준입니다. 행이 조금 밀렸으면 같은 함수 이름으로 찾으십시오.
- 표시 규칙:
  - **미확정**: 우리가 확인하지 못한 회사 환경 사실입니다. 추측하지 말고 사람에게 묻습니다(0.4절).
  - **〔B안이면 바뀜〕**: 2장의 방향 결정에서 사람이 B안을 고르면 내용이 바뀌는 단계입니다.
  - **YFD-번호 기록**: 개발 중 남긴 작업 기록의 이름입니다. 사내 반입물에는 없습니다. 같은 칸의 파일:행이 실제 근거입니다.

## 325dffe5d0 판(12월 7일 오전) 이후 바뀐 점

이 절은 325dffe5d0 판으로 이식을 진행 중인 사람과 사내 LLM이 읽습니다. 단계 번호(S0~S17), 부록 이름, 프롬프트 이름(F-1, F-0, F-S0~F-S17, F-AUTO, F-AUTO 이어서), 진행 기록 파일 이름은 바뀌지 않았습니다. 새로 생긴 것은 2.5~2.8절, 부록 F의 F-MOVE, S12 할 일 7입니다.

이미 끝낸 단계를 처음부터 다시 하지 않습니다. 다시 확인할 것은 모두 F-MOVE 한 번에 들어 있습니다.

**S9 이후는 배포 구조 재검토 중이므로 진행하지 말고 대기합니다.** 사내 운영이 백엔드 pod 하나라서 사번별 자식 프로세스, 샌드박스, WebSocket 중계 설계를 다시 보고 있습니다. S9~S17의 게이트웨이 세부 설계는 이 판에서 바꾸지 않았습니다.

| 단계 또는 위치 | 바뀐 점 | 325dffe5d0 판으로 진행 중이면 | 구분 | 커밋 |
| --- | --- | --- | --- | --- |
| 2.1, 2.5~2.8, 0.2, 0.5 | Hermes를 템플릿 저장소 안 `vendor/yield-hermes`에 둡니다. 들여오기는 파일 복사(`git archive`)와 `vendor/VENDOR.md`입니다 | S8 전에 F-MOVE를 한 번 붙입니다 | 필수 | 이번 판 |
| S0 | 반입 끝에 2.6절 들여오기와 트리 해시 확인이 붙었습니다 | 다시 하지 않습니다. F-MOVE 3번이 대신합니다 | 필수, F-MOVE 안 | 이번 판 |
| S3 | 명령은 `vendor/yield-hermes`에서 실행하고, venv는 저장소 밖 `<HERMES_VENV>`에 만듭니다 | F-MOVE 5~6번에서 새 위치로 완료 조건을 다시 실행합니다. 실패하면 venv를 다시 만듭니다 | 필수, F-MOVE 안 | 이번 판 |
| S4 | 게이트웨이 경로 설정(`hermes_repo` 기본값 `vendor/yield-hermes`, `hermes_python`, `users_root`, 공용 런타임)이 부록 B.2에 정리됐습니다 | F-MOVE 11번에서 `MAPPING.md`의 경로 값만 고칩니다 | 필수, F-MOVE 안 | 이번 판 |
| S6 3번의 4), 완료 조건, 확인 명령, F-S6, 부록 G, 6장 세 줄 | 압축 시험을 로그로만 판정합니다. `compression.threshold_tokens`와 `protect_last_n: 4`로 Hermes가 스스로 압축하게 합니다. 외부 provider 확인 grep 두 줄이 바뀌었습니다 | S6을 옛 기준으로 끝냈어도 F-MOVE 8번에서 새 기준으로 한 번 확인합니다 | 필수, F-MOVE 안 | 9f828a03e6 |
| S6 할 일 2의 `auxiliary` 설명 | `auto` 동작 설명을 지금 코드에 맞게 고쳤습니다. 설정값(`main`)은 그대로입니다 | 할 일 없음 | 정보 | 9f828a03e6 |
| S7 | 내용은 그대로입니다 | F-MOVE 9번에서 확인 명령을 새 위치에서 다시 실행합니다 | 필수, F-MOVE 안 | 이번 판 |
| S10 | 경로 설정 설명을 vendor 구조와 `router.py` 인자에 맞췄습니다(할 일 2, 8) | S9 이후 대기 | 대기 | 이번 판 |
| S16 | 템플릿 테스트가 `vendor/`를 모으지 않게 하고, 플러그인 테스트만 `vendor/yield-hermes`에서 돌립니다 | S9 이후 대기. 템플릿 도구의 vendor 제외는 F-MOVE 10번에서 미리 합니다 | 대기 | 이번 판 |
| S17 | 배포 단위가 템플릿 저장소 하나와 빌드 산출물입니다. 이미지에 `vendor/yield-hermes`를 넣고 venv와 공용 런타임은 배포 때 빌드합니다 | S9 이후 대기 | 대기 | 이번 판 |
| 부록 B.2, C.1 | 경로 설정 기본값과 들여올 위치가 `vendor/yield-hermes`입니다 | F-MOVE 11번에서 반영합니다 | 필수, F-MOVE 안 | 이번 판 |
| F-1, F-0, F-AUTO의 "작업 위치", F-S0, F-S3, F-S10, F-S16, F-S17 | 작업 위치가 템플릿 경로 하나와 그 안의 `vendor/yield-hermes`입니다 | F-MOVE 뒤 새 세션부터 새 원문을 붙입니다 | 필수, F-MOVE 뒤 | 이번 판 |
| S3 할 일 3·4·5·6, S17 할 일 1·5, 2.5절, 부록 B | 설치 extra가 `--extra web --extra sms --extra mcp`입니다(메신저 SDK가 빠지고 MCP SDK가 들어감). pytest는 `requirements-yield-test.txt`로 옮겼습니다. 원본 웹 화면·TUI를 지워 dashboard는 `hermes serve`로 뜨고, 화면·TUI 빌드(S3 4번)와 `--tui-dir`가 없어졌습니다. 이미지에서 `tests/`를 뺍니다. 공용 런타임에 npm·uv도 설치합니다(npx·uvx MCP용) | S3을 끝냈으면 새 `--out`으로 venv를 다시 만들고 `PY -c "import mcp"`를 확인합니다. `prepare_runtime.py`를 한 번 다시 돌립니다. 4번 결과물은 지워도 됩니다. 게이트웨이 설정의 `tui_dir`을 뺍니다 | 필수 | 이번 판 |
| F-AUTO 규칙 7 | S6 압축 판정 규칙이 붙었습니다 | F-AUTO를 쓸 때만 새 원문을 붙입니다 | 선택 | 9f828a03e6 |
| S12 할 일 6, 7, 완료 조건, 확인 명령, 하지 말 것, F-S12, 부록 A.1, C.2, C.3, D-12 | Y-Agent 화면 브리지(`yagent_ui.py`의 `/harness/skills*`, `/harness/mcp/servers*`, `/harness/workflows/*`)를 게이트웨이로 옮기는 일과 `test_yagent_ui.py` 이식이 S12에 들어갔습니다. 화면 정적 서빙은 React pod가 맡습니다 | S9 이후 대기. S12를 시작할 때 새 F-S12를 붙입니다 | 대기 | 12월 9일 판 |

## 목차

- 325dffe5d0 판(12월 7일 오전) 이후 바뀐 점
- 0. 이 문서를 읽는 사내 LLM에게
- 1. 시스템 개요
- 2. 큰 방향 결정: 엔진을 감쌀 것인가, 템플릿 안에 넣을 것인가
- 3. 사내 템플릿 분석과 대응표
- 4. 단계별 이식 계획 (S0~S17)
- 5. 수용 테스트
- 6. 자주 나는 문제와 대처
- 7. 사람이 정해야 할 것
- 부록 A. API 목록
- 부록 B. 환경변수와 설정 키 목록
- 부록 C. 파일 대응표 초안
- 부록 D. 도메인 규칙 요약
- 부록 E. 진행 기록 양식
- 부록 F. 붙여 넣을 프롬프트 모음 (기본: F-1 시작 + F-S0~F-S17 하나씩, F-0 이어서 하기. 선택: S7부터 F-AUTO로 한 번에. 두 폴더로 진행했으면 필수: F-MOVE)
- 부록 G. S6 압축 시험 상세

---

## 0. 이 문서를 읽는 사내 LLM에게

### 0.1 역할

당신은 이식 담당 코딩 에이전트입니다. 할 일은 세 가지입니다.

1. 사내 FastAPI 템플릿의 구조를 읽고 표로 정리합니다.
2. 이 문서의 구성 요소를 그 구조에 대응시킵니다.
3. 4장의 단계를 하나씩 끝내고, 단계마다 확인 명령으로 증명합니다.

사람(이식 책임자)은 당신의 질문에 답하고, 2장과 7장의 결정을 내리고, 단계 S2가 끝나면 대응표를 승인합니다.

### 0.2 원칙

- 한 번에 한 단계만 합니다. 단계의 완료 조건을 모두 확인한 뒤에만 다음 단계로 갑니다. 예외는 4장 첫머리의 "선행 조건 표"에 적힌 것뿐입니다.
- Hermes 쪽 테스트는 저장소 규칙대로 `scripts/run_tests.sh`로 돌립니다. 이 문서의 `HT <경로>`는 `HERMES_PYTHON="$PY" scripts/run_tests.sh <경로>`를 줄인 말입니다. 템플릿 쪽 테스트는 템플릿의 테스트 명령으로 돌립니다.
- 점검 스크립트가 0으로 끝났다고 합격이 아닙니다. `check_multiuser.py`는 결과를 출력만 하고 기대값을 검사하지 않습니다. 출력의 첫 줄(예: `HTTP 401`)을 기대값과 직접 비교합니다.
- 단계마다 확인 명령을 실제로 실행하고, 출력의 핵심 줄을 진행 기록에 붙입니다. "될 것이다"는 완료가 아닙니다.
- 원본 Hermes 파일(`vendor/yield-hermes` 안에서 `yield_addons/` 밖의 모든 파일)은 고치지 않습니다. 원본 Hermes 동작을 바꿔야 할 것 같으면 멈추고 묻습니다. `yield_addons/` 안을 고치면 `vendor/VENDOR.md`의 로컬 변경 표에 적습니다(2.6절).
- 템플릿에 이미 있는 방식(설정, 로깅, 예외, 테스트)을 먼저 씁니다. 새 방식을 만들기 전에 템플릿에서 같은 일을 하는 코드를 찾습니다.
- 코드를 옮길 때는 동작을 바꾸지 않습니다. 함수 이름, 오류 문구, 상태 코드, 경로 모양을 그대로 둡니다. 바꿔야 하면 대응표에 이유를 적습니다.
- 기존 테스트를 지우거나 skip으로 바꿔서 통과시키지 않습니다.

### 0.3 금지 사항

다음은 어떤 경우에도 하지 않습니다.

- 모르는 값을 추측으로 채우기. 예: 사내 LLM 주소, 모델 이름, Oracle DSN, 쿠키 이름, 템플릿에 없는 설정 키.
- 비밀값을 출력하거나 파일에 쓰기. 비밀값은 Oracle 비밀번호, LLM API 키, 세션 토큰, 쿠키 값입니다. 로그, 진행 기록, 커밋, 테스트 픽스처, 오류 메시지 어디에도 넣지 않습니다. 확인할 때는 "설정됨/없음"만 출력합니다. 로그에서 비밀값을 찾을 때도 `grep -c`(건수)나 `grep -l`(파일 이름)만 씁니다. 일치한 줄을 출력하지 않습니다.
- 실제 사번을 코드, 테스트, 기록에 쓰기. 시험용 사번은 `TEST0001`, `TEST0002`처럼 만든 값만 씁니다.
- 테스트 없이 다음 단계로 넘어가기.
- 실패한 테스트를 지우거나, 기대값을 실제 출력에 맞춰 고치기. 실패하면 원인을 찾고, 모르면 묻습니다.
- 샌드박스를 끈 채(`none`) 운영 배포하기.
- Oracle에 쓰기(INSERT, UPDATE, DELETE, DDL). Yield 도구는 읽기 전용입니다.
- `pip install`이나 `uv pip`으로 Hermes 환경을 직접 바꾸기. Hermes 환경은 PM(`pm/`)으로만 만듭니다(S3).
- 자동 학습(`auxiliary.background_review`, `curator`)을 다시 켜기.

### 0.4 미확정 사항 처리

1. 이 문서에서 **미확정** 표시를 만나면, 먼저 템플릿과 사내 문서에서 답을 찾습니다.
2. 찾으면 근거(파일:행 또는 문서 이름)와 함께 진행 기록에 적습니다.
3. 못 찾으면 `QUESTIONS.md`에 질문을 쓰고 그 단계를 멈춥니다. 다른 단계와 상관없는 단계만 먼저 진행할 수 있습니다.

질문 양식은 다음과 같습니다.

```markdown
## Q-<번호>: <한 줄 질문>
- 단계: S<번호>
- 왜 필요한가: <이 답이 없으면 무엇을 못 하는가>
- 찾아본 곳: <파일, 문서>
- 선택지와 추천: <있다면. 추천 이유 한 줄>
- 답: (사람이 적음)
```

### 0.5 진행 기록

이식 작업 폴더(템플릿 프로젝트 루트)에 `docs/porting/` 폴더를 만들고 다음 파일을 유지합니다. Hermes는 같은 저장소 안 `vendor/yield-hermes`에 있습니다(2.5절).

| 파일 | 내용 |
| --- | --- |
| `docs/porting/PROGRESS.md` | 단계별 기록. 단계를 시작할 때와 끝낼 때 씁니다. 양식은 부록 E |
| `docs/porting/TEMPLATE_MAP.md` | 사내 템플릿 구조표 (S1) |
| `docs/porting/MAPPING.md` | 구성 요소 대응표 (S2) |
| `docs/porting/QUESTIONS.md` | 사람에게 묻는 질문과 답 |
| `docs/porting/DECISIONS.md` | 사람이 내린 결정과 날짜 |

진행 기록에는 실행한 명령, 결과 요약(통과/실패 수), 바꾼 파일, 남은 문제를 적습니다. 비밀값은 적지 않습니다.

이 기록이 새 세션의 출발점입니다. 진행 방식은 다음과 같습니다.

- **기본은 하나씩 진행입니다.** 사람이 F-1을 처음 한 번 붙이고, 단계마다 F-S0~F-S17을 하나씩 붙입니다. 세션이 바뀌면 F-0을 붙입니다.
- **추천 진행법.** S0~S6은 반드시 하나씩 진행합니다. 템플릿 분석, 대응표 승인, 환경, 설정, Oracle, 사내 LLM 연결은 가장 틀리기 쉽고 나머지 단계의 바탕이 되기 때문입니다. S6까지 PROGRESS.md의 확인 결과가 빠짐없이 적혀 있고 추측한 값이 없으면, S7부터는 F-AUTO로 넘겨 한 번에 진행해도 됩니다. 이때는 부록 F의 "F-AUTO 이어서" 변형을 씁니다.
- **F-AUTO 도중 이상이 보이면** (확인 명령을 건너뛰었거나 추측한 값이 보이면) 사람이 F-0으로 이어받아 다시 하나씩 진행합니다.
- F-AUTO로 진행하다 멈췄으면 사람이 "계속"이라고 하고, 당신은 PROGRESS.md를 읽어 멈춘 단계부터 이어 갑니다.
- **템플릿 폴더와 yield-hermes 폴더를 따로 두고 진행했으면** S8 전에 사람이 F-MOVE를 한 번 붙입니다(2.8절).

---

## 1. 시스템 개요

### 1.1 무엇을 하는 에이전트인가

반도체 공장의 수율 담당자가 한국어로 묻고, 에이전트가 사내 Oracle의 수율 테이블을 조회해 표, 웨이퍼 맵, 수율 보고서로 답합니다. 대표 질문은 "오늘 fabout된 자재들 pt1h/pt1c map 보여줘"입니다.

- 에이전트 엔진은 오픈소스 Hermes Agent(커밋 `5894e750`)를 고치지 않고 그대로 씁니다(`yield_addons/PORTING.md:8`).
- 수율 기능은 모두 `yield_addons/` 폴더에 있습니다. Hermes의 사용자 플러그인 방식으로 붙습니다.
- 여러 사람이 씁니다. 사내 프록시가 넣는 `lastuser` 쿠키(사번)로 사람을 구분하고, 사번마다 Hermes 프로세스를 하나씩 띄워 OS 샌드박스로 가둡니다.
- 사내에서는 이 저장소를 사내 템플릿 저장소 안 `vendor/yield-hermes`로 들여와 한 저장소, 한 배포 단위로 관리합니다(2.5절).

### 1.2 구성 요소 지도

```mermaid
flowchart LR
  B[브라우저 / 프론트엔드<br/>범위 밖] -->|lastuser 쿠키| P[사내 프록시]
  P --> R[사번 라우터<br/>yield_addons/router.py<br/>aiohttp]
  R -->|사번 A, 세션 토큰 추가| DA[Hermes dashboard A<br/>FastAPI + uvicorn<br/>샌드박스 안]
  R -->|사번 B| DB[Hermes dashboard B]
  subgraph DA_IN[dashboard 프로세스 하나 안]
    WS[/api/ws JSON-RPC<br/>tui_gateway/]
    REST[/api/sessions, /api/files ...<br/>hermes_cli/web_routers/]
    YAPI[/api/plugins/yield/*<br/>plugins/yield/dashboard/plugin_api.py/]
    AG[에이전트 루프<br/>run_agent.py, agent/]
    YP[Yield 플러그인<br/>plugins/yield/__init__.py<br/>모델 도구 5개]
    ORA[oracle.py<br/>연결 풀, 중단 시 취소]
    RES[results.py<br/>yield_results/ 파일]
    SDB[(HERMES_HOME/state.db<br/>세션)]
    WS --> AG --> YP --> ORA
    YP --> RES
    YAPI --> RES
    YAPI --> SDB
    AG --> SDB
  end
  ORA --> O[(사내 Oracle)]
  AG --> L[LLM 엔드포인트<br/>사내 LLM으로 교체]
```

### 1.3 구성 요소 목록

| 구성 요소 | 파일 | 하는 일 |
| --- | --- | --- |
| 사번 라우터 | `yield_addons/router.py` | 쿠키 검사(`:95`), Origin 검사(`:101`), 사번 폴더 준비(`:257`), 환경 구성(`:292`), dashboard 기동(`:312`), 기동 대기(`:336`), HTTP/WS 중계(`:451`, `:487`), `/harness/*` 별칭(`:86`, `:390`), `/api/pty` 차단(`:422`) |
| 샌드박스 | `yield_addons/router.py:111-203` | macOS Seatbelt 정책(`sandbox_policy`), Linux pasta+bwrap 명령(`bwrap_command`), 샌드박스 선택(`choose_sandbox`) |
| 공용 런타임 | `yield_addons/shared_runtime.py`, `yield_addons/prepare_runtime.py` | 모든 dashboard가 함께 읽는 node(MCP stdio 서버용)와 PM 도구 저장소 준비와 확인 |
| Yield 플러그인 등록 | `yield_addons/plugins/yield/__init__.py:218` `register` | 모델 도구 5개를 `yield` 툴셋에 등록, `pre_llm_call` 훅, 시스템 프롬프트 구역 3개 |
| 모델 도구 5개 | `yield_addons/plugins/yield/tools/registry.py:93` | `query_db`, `list_tables`, `load_wafer_maps`, `render_yield_table`, `query_lot_history` |
| 도구 내부 모듈 | `yield_addons/plugins/yield/tools/*.py` (22개 파일), `plugins/yield/domain/` | 맵 집계, 매트릭스, 보고서, 정책 등. 5개 도구가 안에서 부릅니다 |
| Oracle 연결 | `yield_addons/plugins/yield/oracle.py` | 설정 읽기(`:21`), 풀 생성(`:34`), 중단 시 연결 취소(`OracleCalls`, `:59`) |
| 결과 저장 | `yield_addons/plugins/yield/results.py` | `yield_results/<result_id>/`에 CSV, JSONL, HTML, PNG, `artifacts.json` 저장(`publish`, `:340`) |
| 결과 API | `yield_addons/plugins/yield/dashboard/plugin_api.py` | 제품 목록, 세션별 결과, 표 페이지, 아티팩트 파일, 매트릭스 바이트 범위 |
| 백그라운드 실행기 | `yield_addons/plugins/yield/run_tool.py` | 오래 걸리는 `load_wafer_maps`를 채팅 밖 프로세스로 실행 |
| 지침 | `yield_addons/plugins/yield/instructions/behavior.md`, `domain-notes.md` | 행동 규칙(시스템 프롬프트), 업무 지식(매 턴 주입) |
| 엔진 설정 틀 | `yield_addons/config.yaml.template` | 모델, 플러그인 켜기, 툴셋, Tool Search 끔, 자동 학습 끔 |
| 의존성 | `yield_addons/requirements-yield.txt` | Hermes lock 위에 더하는 패키지 |
| 점검 스크립트 | `yield_addons/check_discovery.py`, `yield_addons/check_multiuser.py` | 플러그인 인식, 라우터 경유 HTTP/WS/채팅 점검 |
| 테스트 | `yield_addons/tests/` (`test_*.py` 12개와 `conftest.py`) | Oracle을 sqlite로 바꿔 돌리는 단위 테스트, 실제 샌드박스 테스트 |

"도구 22개"라는 말은 `tools/` 폴더의 파일 22개를 말합니다(개발 중 만든 이식 현황표 YFD-41 기준). 모델이 직접 부르는 도구는 5개입니다.

### 1.4 원본 Hermes에 기대는 부분

Yield 코드는 아래 Hermes 기능 위에서 돕니다. 이 기능들이 그대로 있어야 합니다.

| Hermes 기능 | 위치 | Yield가 쓰는 방식 |
| --- | --- | --- |
| 플러그인 로더 | `hermes_cli/plugins.py:462` `register_tool`, `:943` `register_hook`, `:967` `register_system_prompt_section` | 도구, 훅, 프롬프트 구역 등록. 구역 하나는 4,000자 이하(`hermes_cli/plugins_dispatch.py:80-81`) |
| 플러그인 API 마운트 | `hermes_cli/web_server_dashboard.py:1002` `_mount_plugin_api_routes` | `plugin_api.py`의 `router`를 `/api/plugins/yield/`에 붙임. `plugins.enabled`에 `yield`가 있어야 함 |
| 에이전트 루프 | `run_agent.py`, `agent/turn_*.py` | 모델 호출, 도구 실행, 압축, 세션 저장 |
| 턴 컨텍스트 훅 | `agent/turn_context.py:804` 근처 | `pre_llm_call`이 돌려준 업무 지식과 현재 시각을 매 턴에 넣음. 너무 크면 디스크로 넘김(spill) |
| 세션 저장소 | `hermes_state.py`, `hermes_state_sessions.py:832` `get_session` | `HERMES_HOME/state.db`. 결과 API가 소유권 확인에 읽음 |
| 중단 비트 | `tools/interrupt.py:37` `set_interrupt`, `:61` `is_thread_interrupted`, `:32` `acting_for_tid`; `agent/tool_executor.py:580` | /stop 때 도구 스레드에 비트를 세움. Yield가 이를 보고 Oracle 호출을 취소 |
| 작업 폴더 | `tools/terminal_tool.py` `get_session_cwd`, `agent/runtime_cwd.py` `scope_terminal_cwd` | 대시보드 밖(CLI)에서 결과 폴더를 정할 때 |
| 터미널 백그라운드 알림 | `tools/terminal_tool.py` (`notify_on_complete`, `:929` 근처) | `run_tool.py`가 끝나면 같은 세션에 완료 알림과 새 턴 |
| 코드 실행 | `execute_code` (원본 도구) | 모델이 CSV를 pandas로 읽어 선정·집계 |
| 채팅 프로토콜 | `tui_gateway/` (`methods_prompt.py:816` `prompt.submit`, `session.interrupt`) | 프론트엔드가 `/api/ws`로 JSON-RPC 대화 |
| REST | `hermes_cli/web_routers/sessions.py:182` 등 | 세션 목록, 대화 기록, 파일 |
| MCP, 스킬 API | 원본 `/api/mcp/*`, `/api/skills*` | 프론트엔드가 직접 부름. Yield 래퍼 없음 (`yield_addons/README.md:309-310`) |
| 모델 제공자 설정 | `cli-config.yaml.example:178-190`, `:245-275` | `providers:`의 `base_url`, `key_env`, `api_mode` |

Hermes 자체 크기는 Python 약 74만 줄입니다(`agent/` 14.5만, `tools/` 12.7만, `hermes_cli/` 29.6만, `tui_gateway/` 4.7만, `gateway/` 12.3만, 2026-12-06 측정). 이 숫자가 2장의 결정에 중요합니다.

### 1.5 이미 내려진 업무 결정

아래 결정은 코드와 지침에 이미 들어 있습니다. 이식하면서 바꾸지 않습니다. 근거는 부록 D에도 있습니다.

| 결정 | 들어 있는 곳 | 근거 |
| --- | --- | --- |
| 자재(lot/wafer) 선정은 검사(공정)별로 독립입니다. 검사마다 그 검사의 측정 기록으로 따로 고르고, 한 검사의 목록을 다른 검사에 쓰지 않습니다 | `instructions/domain-notes.md:13`, `instructions/behavior.md:10` | YFD-39 기록 2절 |
| 시간대 표시가 없는 시각은 KST(Asia/Seoul) 벽시계 시각입니다. 오프셋이 있으면 KST로 바꿉니다 | `tools/types.py:13-25` `PlantTime`, `__init__.py:68` `turn_time_note` | YFD-37 기록 |
| 자동 학습을 끕니다. `auxiliary.background_review.enabled: false`, `curator.enabled: false`. 사용자가 요청한 저장만 허용합니다 | `config.yaml.template:28-34`, `router.py:275-282`, `behavior.md:5`, `tests/test_auto_learning_off.py` | YFD-39 기록 1절. 자동 리뷰가 사용자 스킬에 잘못된 교훈을 쓴 사고(YFD-36 기록) |
| 다이 단위 맵 테이블 이름은 `MAP`이 아니라 `DF_BIN_JSON`입니다. JSON 안의 키 `"MAP"`과 검사값 `"MAP TEST"`는 그대로입니다 | 도구 코드, 지침 전체 | YFD-40 기록 |
| 맵 선정·답변 계약: 측정 기록으로 고른 wafer는 `wafer_groups`에 그대로 넣고 고를 때의 검사(`oper`)와 기간을 함께 넘깁니다. `ALIAS_LOT_ID`도 조회해 다르면 `alias_lot_id`로 넘깁니다. wafer 수는 선정 출처와 `wafer_selection` 비교로 답합니다. alias 후보는 자동으로 합치지 않고 사용자에게 묻습니다 | `instructions/behavior.md:7-14`, `tools/load_wafer_maps.py:72-76`, `:116-172` | YFD-38, YFD-39 기록 |

---

## 2. 큰 방향 결정: 엔진을 감쌀 것인가, 템플릿 안에 넣을 것인가

### 2.1 두 방향

- **A안: 엔진 통째 이식 + 템플릿 게이트웨이.** Hermes 저장소(`yield_addons/` 포함)를 고치지 않고 템플릿 저장소 안 `vendor/yield-hermes`로 들여옵니다(2.5절). 템플릿 저장소 하나가 한 프로젝트이고 한 배포 단위입니다. Hermes는 템플릿 앱 프로세스 안에서 돌지 않고 별도 프로세스로 돕니다. 지금의 `router.py`(aiohttp) 자리를 사내 FastAPI 템플릿 앱이 맡습니다. 템플릿 앱은 인증, 설정, 로깅, 예외 처리, 상태 확인, 배포를 템플릿 방식으로 하고, 사번별 Hermes dashboard 프로세스를 띄워 중계합니다.
- **B1안: 템플릿 앱 안에서 Hermes 에이전트를 재사용.** 템플릿 앱 프로세스가 Hermes의 `AIAgent`(`run_agent.py`)와 도구 레지스트리를 import해 요청마다 에이전트를 돌립니다. Hermes 코드는 그대로 쓰지만 dashboard, `tui_gateway` 채팅 프로토콜, 사번별 프로세스는 쓰지 않습니다.
- **B2안: 템플릿 앱 안에 최소 에이전트 루프를 새로 작성.** OpenAI 형식 도구 호출 루프를 직접 만들고 Yield 모델 도구 5개만 붙입니다. Hermes를 쓰지 않습니다.

### 2.2 비교

| 기준 | A안 (감싸기) | B1안 (Hermes 재사용) | B2안 (새 루프) |
| --- | --- | --- | --- |
| 템플릿 구조 준수 | 바깥 게이트웨이만 템플릿 구조. 안쪽 Hermes 프로세스는 Hermes 구조(**미확정**, 7장 D-1) | 템플릿 앱 안에서 돌지만 Hermes 코드가 대부분 | 모든 코드가 템플릿 구조 |
| 사용자 분리 | 사번마다 프로세스와 OS 샌드박스. 파일, 포트, 세션 분리를 테스트로 확인했습니다(`tests/test_router.py:194`, `:369`). 다만 그 테스트는 정해진 파일과 포트 조건만 봅니다 | Hermes는 1인용 설계입니다(`yield_addons/README.md:140-142`). 한 프로세스에서 여러 사번을 돌리려면 사번마다 프로필 범위를 명시적으로 묶어야 합니다(저장소 루트 `AGENTS.md`의 "One process serves many profiles"). 이 묶음이 빠진 곳이 하나라도 있으면 다른 사번의 설정이나 세션이 보입니다. `execute_code`와 terminal은 같은 OS 권한으로 돕니다 | 도구 5개만 있으면 `execute_code`, terminal이 없어서 OS 격리 요구가 작습니다. 세션 저장과 결과 소유권은 새로 만듭니다 |
| 새로 쓰는 코드 | 게이트웨이 약 550줄(`router.py` 543줄)과 테스트 | 채팅 API, 이벤트 스트리밍, 승인과 clarify 전달, 중단 연결, 백그라운드 알림 연결, 사번별 프로필 바인딩 | 루프, 압축, 세션 저장, 스트리밍, 중단, 승인 전부 |
| 기준 테스트 | 기존 게이트웨이 테스트를 옮겨 씀 | Hermes 테스트는 있지만 다중 사용자 바인딩을 검증하는 테스트는 새로 써야 함 | 거의 새로 써야 함 |
| 잃는 기능 | 없음 | dashboard 기능(파일 탭, MCP와 스킬 API 등)을 다시 붙이지 않으면 잃음 | `execute_code`, terminal 백그라운드, clarify, 스킬, 메모리, MCP, 압축을 다시 만들거나 포기. Yield 맵 선정 흐름은 `execute_code`로 CSV를 다루는 경우가 많아 품질이 떨어질 수 있음(추정) |
| 프론트엔드 계약 | 지금 API(`/api/ws` JSON-RPC, `/api/sessions`, `/api/plugins/yield/*`) 그대로 | 새로 설계 | 새로 설계 |
| 원본 업데이트 | 2.6절 갱신 절차로 `vendor/yield-hermes`를 새 커밋으로 바꾼 뒤 4장 전체 회귀 테스트와 5장 수용 테스트를 다시 돌림. 기존 `state.db`와 결과 폴더 호환을 확인하고, 실패하면 이전 버전으로 되돌림 | 내부 API가 바뀌면 연결 코드를 손으로 맞춤 | 해당 없음 |
| 자원 | 동시 사번 수만큼 Python 프로세스. Oracle 풀도 사번마다 하나(최소 2, 최대 10, `oracle.py:45-48`). 사번 8명이면 Oracle 연결이 최대 80개 | 프로세스 하나. Oracle 풀은 하나로 합칠 수 있지만 `oracle.py`를 고쳐야 함 | 프로세스 하나, 템플릿 풀 |
| 운영 요구 | bwrap, pasta, user namespace(**미확정**, 7장 D-5). 사번마다 자식 프로세스 | 자식 프로세스 없음. 도구 격리는 새 설계 | 자식 프로세스 없음 |

### 2.3 추천: A안

A안을 추천합니다. 이유는 다음과 같습니다.

1. 사용자 분리를 새로 설계하지 않습니다. B1안은 1인용 엔진을 한 프로세스에서 여러 사람이 쓰게 하는 바인딩을 빠짐없이 만들어야 하고, 빠진 곳은 테스트 없이는 드러나지 않습니다. 약한 모델이 이 작업을 맞게 끝낼 가능성은 낮다고 봅니다(판단).
2. 새로 쓰는 코드가 작습니다. 게이트웨이 약 550줄과 그 테스트만 템플릿 방식으로 다시 씁니다. 나머지는 복사하고 기존 테스트로 증명합니다.
3. 프론트엔드 계약이 그대로라서 따로 진행하는 프론트엔드 작업과 부딪히지 않습니다.
4. B2안은 템플릿 구조를 가장 잘 따르지만 지금 답변 품질을 받치는 기능(`execute_code`, clarify, 백그라운드 맵)을 다시 만들어야 합니다.

A안의 약점은 두 가지입니다. 사람이 회사 기준과 맞는지 확인해야 합니다.

- 안쪽 Hermes 프로세스는 템플릿 구조가 아닙니다. 코드는 같은 저장소의 `vendor/yield-hermes`에 있지만 구조는 Hermes 그대로입니다. 회사가 이를 허용하는지 확인합니다(7장 D-1).
- 사번마다 프로세스를 띄우고 bwrap/pasta로 가둡니다. 회사 운영 환경(VM, 컨테이너, 쿠버네티스)에서 허용되는지 확인합니다(7장 D-5).
- 게이트웨이는 한 번에 한 인스턴스만 돌 수 있습니다. 사번별 dashboard 목록이 프로세스 메모리에 있기 때문입니다(S17).

### 2.4 B안을 고르면 바뀌는 단계

아래 "B안"은 B1안과 B2안을 함께 가리킵니다. 4장의 각 단계 제목에 **〔B안이면 바뀜〕**을 붙였습니다. 요약은 다음과 같습니다.

| 단계 | A안 | B안에서 바뀌는 점 |
| --- | --- | --- |
| S3 엔진 설치 | Hermes 저장소 전체를 PM 환경으로 설치 | 템플릿 환경에 Hermes를 패키지로 설치하거나 필요한 모듈만 복사. PM 규칙과 충돌 가능 |
| S5 Oracle | 플러그인 `oracle.py` 그대로 | `oracle.py`의 `_get_pool`을 템플릿 DB 풀로 바꿈. `OracleCalls` 취소 장치는 유지 |
| S8 결과 API | dashboard 안 `plugin_api.py` 그대로 | `plugin_api.py`의 `router`를 템플릿 라우터로 등록. 사번별 결과 루트와 `state.db`를 요청마다 골라야 함 |
| S9~S12 게이트웨이 | 라우터를 템플릿 앱으로 이식 | 사라짐. 대신 템플릿 안에 채팅 API, 세션 API, 사번별 데이터 분리를 새로 설계 |
| S11 샌드박스 | bwrap+pasta로 dashboard 가둠 | 도구 실행(`execute_code`, terminal)만 따로 가두는 장치가 필요. 새 설계 |
| S13 에이전트 루프 | dashboard의 `/api/ws` 그대로 | 템플릿 안에서 `AIAgent`를 요청마다 만들고 세션 저장을 연결 |
| S14 백그라운드, 중단 | Hermes 기능 그대로 | 터미널 알림과 중단 비트를 새 루프에 다시 연결 |

B안을 고르면 S9 이후의 계획을 이 문서대로 진행하지 말고, 먼저 사람과 B안 설계 문서를 따로 만드십시오.

### 2.5 저장소 구조: 템플릿 안 `vendor/yield-hermes`

A안의 기본 구조입니다(2026-12-08 결정). Hermes 저장소를 템플릿 저장소와 따로 두지 않고 템플릿 저장소 안 하위 폴더로 넣습니다. 폴더 이름의 기본값은 `vendor/yield-hermes`입니다. 다른 이름을 쓰면 `DECISIONS.md`에 적고, 이 문서의 `vendor/yield-hermes`를 그 이름으로 읽습니다.

```text
<템플릿 루트>/                  사내 템플릿 저장소. git 저장소 하나, 배포 단위 하나
├── app/                        게이트웨이(템플릿 앱). 위치는 템플릿 관례(S2)
├── tests/                      게이트웨이 테스트 (S16)
├── docs/porting/               진행 기록 (0.5절)
├── scripts/                    test_all.sh, acceptance.sh (S16)
├── vendor/
│   ├── VENDOR.md               출처 커밋, 트리 해시, 로컬 변경 목록 (2.6절)
│   └── yield-hermes/           Hermes와 yield_addons. yield_addons/ 밖은 고치지 않음
│       ├── yield_addons/
│       ├── agent/  hermes_cli/  tools/  tui_gateway/  pm/  scripts/  uv.lock ...
│       └── (git에 넣지 않는 빌드 산출물) .build/  build/
├── pyproject.toml 등           템플릿 의존성만. vendor/ 제외 설정 (2.7절)
├── .gitignore                  vendor 쪽 빌드 산출물 줄 (2.6절)
└── Dockerfile 등               템플릿 배포 파일 (S17)

저장소 밖 (게이트웨이 설정값, 부록 B.2)
<HERMES_VENV>/                  S3의 PM 환경. hermes_python은 그 안의 Python
<RUNTIME_DIR>/                  공용 런타임(tools_dir, node). 운영은 버전별 폴더
<USERS_ROOT>/                   사번 폴더, 세션 state.db, 결과 파일. 재배포해도 남음
```

- `vendor/yield-hermes` 안의 빌드 산출물 대부분은 Hermes 자체 `.gitignore`가 무시합니다(`node_modules`, `.build/`). S3와 S5가 쓰는 `build/`는 무시하지 않으므로 템플릿 `.gitignore`에 더합니다(2.6절).
- venv, 공용 런타임, 사번 폴더는 저장소 밖에 둡니다. 저장소 안에 두려면 템플릿 `.gitignore`에 넣습니다. venv에는 만든 경로가 박혀 있어서 옮기면 깨집니다.
- `users_root`는 반드시 설정합니다. 설정하지 않으면 `default_users_root`(`yield_addons/router.py:205-208`)가 Hermes 루트의 상위 폴더 아래 `SYLDAIX`를 고릅니다. vendor 구조에서 그 자리는 `<템플릿 루트>/vendor/SYLDAIX`입니다. 사번 데이터가 저장소 안에 생깁니다.
- 실행 방식은 그대로입니다. dashboard는 `hermes_python`으로 뜨는 별도 프로세스이고, 그 작업 폴더가 Hermes 루트입니다(`router.py:308`, `cwd=REPO`).

### 2.6 들여오는 방법: 파일 복사를 추천

| 기준 | (a) 파일 복사(`git archive`)와 `VENDOR.md` | (b) git subtree | (c) git submodule |
| --- | --- | --- | --- |
| 저장소 수 | 템플릿 하나 | 템플릿 하나 | 둘. 사내 git에 yield-hermes 저장소를 따로 둠 |
| 오프라인 반입 | bundle에서 받은 클론에서 `git archive`로 파일만 꺼냄 | bundle을 템플릿 저장소로 fetch한 뒤 `subtree add` | 사내 git에 저장소를 하나 더 만들고 bundle을 올림 |
| 필요한 도구 | git, tar | `git subtree`. git의 contrib 명령이라 사내 git 설치에 있는지 **미확정** | git |
| 템플릿 클론과 빌드 | 보통 클론으로 끝남 | 보통 클론으로 끝남 | `--recurse-submodules`와 두 저장소 권한이 필요. zip 내려받기에는 내용이 빠짐 |
| 이력 정책 | 영향 없음 | rebase나 squash 머지를 하면 subtree 기록이 사라져 다음 갱신이 실패할 수 있음 | 영향 없음 |
| `yield_addons` 로컬 변경 | 템플릿 커밋으로 남기고, 갱신 때 패치로 다시 적용 | `subtree pull`이 머지 | 다른 저장소에 커밋 |
| 약점 | Hermes 이력이 템플릿에 없음(bundle로 따로 보관). 갱신이 수동 | 도구와 이력 정책 문제 | 한 저장소, 한 배포 단위 결정과 맞지 않음 |

**추천은 (a) 파일 복사입니다.** 이유는 다음과 같습니다.

1. 사내 git과 오프라인 환경에 추가 조건이 없습니다. 이미 쓰는 bundle(`yield_addons/PORTING.md` 3장)의 클론에서 `git archive`로 파일만 꺼냅니다. 사내 git 서버에 저장소를 더 만들 필요도, `git subtree` 설치를 확인할 필요도 없습니다.
2. 템플릿 저장소 하나만 클론하면 배포에 필요한 소스가 모두 있습니다. 한 저장소, 한 배포 단위 결정과 그대로 맞습니다.
3. 들여온 내용이 출처 커밋과 같은지 명령 한 줄로 증명합니다. 템플릿 커밋의 `vendor/yield-hermes` 트리 해시가 출처 커밋의 루트 트리 해시와 같으면 모든 파일 내용과 실행 권한이 같습니다.

(b)는 사내 git에 `git subtree`가 있고 템플릿 저장소가 머지 커밋을 허용할 때만 대안입니다. (c)는 결정과 맞지 않으므로 쓰지 않습니다.

**들여오기 절차.** 템플릿 루트에서 실행합니다. `<원본>`은 bundle에서 받은 yield-hermes 클론의 절대 경로이고, `<출처 커밋>`은 들여올 커밋입니다.

1. 템플릿에 커밋 안 된 변경이 없고 `vendor/yield-hermes`가 아직 없는지 확인합니다. 하나라도 아니면 멈춥니다.

   ```sh
   git status --porcelain              # 비어 있어야 합니다
   ls vendor/yield-hermes              # 없어야 합니다
   ```

2. 출처 커밋의 추적 파일만 꺼냅니다. tar 파일로 받은 뒤 풉니다. PowerShell 5.1에서 `git archive`를 파이프로 넘기면 바이너리가 깨지기 때문입니다.

   ```sh
   mkdir -p vendor/.work
   git -C <원본> archive --format=tar --prefix=vendor/yield-hermes/ -o "$PWD/vendor/.work/yield-hermes.tar" <출처 커밋>
   tar -xf vendor/.work/yield-hermes.tar
   ```

3. 템플릿 `.gitignore`에 아래 네 줄을 더합니다.

   ```gitignore
   /vendor/.work/
   /vendor/SYLDAIX/
   /vendor/yield-hermes/build/
   /vendor/yield-hermes/yield_results/
   ```

4. `vendor/VENDOR.md`를 아래 양식으로 만듭니다.

   ```markdown
   # vendor/yield-hermes

   - 출처: yield-hermes 저장소, 브랜치 yield/original-plus-tools
   - 출처 커밋: <40자리 해시>
   - 출처 트리 해시: <git -C <원본> rev-parse '<출처 커밋>^{tree}'의 출력>
   - 들여온 날짜와 방법: <YYYY-MM-DD>, git archive 파일 복사(설명서 2.6절)
   - 원본 Hermes 기준 커밋: 5894e750c3. yield_addons/ 밖은 이 커밋과 같습니다

   ## 로컬 변경 (yield_addons/ 안만)

   | 파일 | 단계 | 이유 | 커밋 |
   | --- | --- | --- | --- |
   ```

5. 커밋하고 트리 해시를 비교합니다. `git add -f`는 템플릿 `.gitignore`가 `dist/`, `build/`, `*.log` 같은 이름을 무시해도 Hermes 소스를 빠짐없이 넣으려는 것입니다. 방금 푼 폴더에는 출처 커밋의 추적 파일만 있습니다.

   ```sh
   git add -f vendor/yield-hermes
   git add vendor/VENDOR.md .gitignore
   git commit -m "vendor: yield-hermes <출처 커밋 앞 10자리> 원본 그대로"
   git rev-parse HEAD:vendor/yield-hermes           # 아래 줄과 같아야 합니다
   git -C <원본> rev-parse '<출처 커밋>^{tree}'
   rm vendor/.work/yield-hermes.tar
   ```

   두 해시가 다르면 멈추고 보고합니다. 흔한 원인은 템플릿 `.gitattributes`의 `filter=lfs`나 줄 끝 변환 규칙이 vendor 파일에 걸린 것입니다. `git ls-files vendor/yield-hermes | wc -l`과 `git -C <원본> ls-tree -r --name-only <출처 커밋> | wc -l`로 파일 수도 비교합니다.

6. 이 뒤로 `vendor/yield-hermes` 안을 고치는 커밋(S5의 `oracle.py`, S6의 `config.yaml.template`)은 따로 만들고 메시지를 `vendor-local: `로 시작합니다. 고친 파일을 `VENDOR.md`의 로컬 변경 표에 적습니다.

**갱신 절차.** 새 yield-hermes 커밋으로 바꿀 때 씁니다. 템플릿 루트에서 새 브랜치를 만들어 진행합니다.

1. 새 커밋을 bundle로 받아 `<원본>`에 fetch합니다. 원본 Hermes 파일이 바뀌지 않았는지 봅니다. `git -C <원본> diff --stat 5894e750c3 <새 커밋> -- . ':(exclude)yield_addons'`가 비어 있어야 합니다. 원본 Hermes 자체를 올리는 갱신이면 이 비교 대신 새 기준 커밋을 `VENDOR.md`에 적습니다.
2. 로컬 변경을 패치로 뽑습니다. `<출처 트리 해시>`는 지금 `VENDOR.md`의 값입니다.

   ```sh
   mkdir -p vendor/.work
   git diff --binary <출처 트리 해시> HEAD:vendor/yield-hermes > vendor/.work/local.patch
   git apply --stat vendor/.work/local.patch      # VENDOR.md 로컬 변경 표와 같은 파일만 나와야 합니다
   ```

3. 옛 폴더를 지우고 들여오기 절차 2번과 5번을 새 커밋으로 다시 합니다. 4번 대신 `VENDOR.md`의 출처 커밋, 출처 트리 해시, 날짜만 고치고 로컬 변경 표는 남깁니다. `rm -rf`는 빌드 산출물(`node_modules`, `.build/`)도 지웁니다. 회귀 테스트 전에 S3로 다시 만듭니다.

   ```sh
   git rm -r -q vendor/yield-hermes && rm -rf vendor/yield-hermes
   ```

4. 로컬 변경을 다시 적용하고 `vendor-local: ` 커밋을 만듭니다. 충돌하면 멈추고 묻습니다.

   ```sh
   git apply --3way --directory=vendor/yield-hermes vendor/.work/local.patch
   ```

5. 회귀 테스트를 합니다.
   - S3를 다시 합니다. venv는 새 `--out` 폴더에 만듭니다(`uv.lock`이 바뀌었을 수 있음). 공용 런타임도 다시 만듭니다. 공용 런타임은 새 버전 폴더에 만듭니다.
   - `HT yield_addons/tests -q`의 결과를 이전 기준선과 비교합니다.
   - S6 확인 명령과 압축 시험(부록 G), S7 확인 명령을 실행합니다.
   - S16의 `scripts/test_all.sh`와 5장 수용 테스트를 실행합니다(S16 이후일 때).
6. 하나라도 실패하면 브랜치를 합치지 않습니다. 운영은 이전 커밋 그대로 둡니다.

### 2.7 템플릿 도구에서 vendor 빼기와 의존성 분리

`vendor/yield-hermes`는 Python 약 74만 줄(1.4절)이고 추적 파일 약 23,500개, 약 80MB입니다(2026-12-08 원본 저장소에서 `git ls-files`로 측정). 템플릿의 lint, format, type-check, test가 이 폴더를 훑으면 느려지고, Hermes 코드에 템플릿 규칙을 적용한 오류가 쏟아집니다. 템플릿 쪽 도구에서는 `vendor/`를 뺍니다. Hermes 쪽 검사는 Hermes 방식(`HT`)으로 따로 돌립니다.

**제외 설정.** `TEMPLATE_MAP.md`의 "린트·형식", "테스트 방식" 행에 적은 도구마다 넣습니다. 템플릿이 쓰지 않는 도구는 건너뜁니다. 아래는 `pyproject.toml` 기준 예입니다.

| 도구 | 설정 |
| --- | --- |
| ruff | `[tool.ruff]`에 `extend-exclude = ["vendor"]`와 `force-exclude = true`. pre-commit처럼 파일 이름을 직접 넘길 때도 빼려면 `force-exclude`가 필요합니다 |
| black | `[tool.black]`에 `extend-exclude = '^/vendor/'` |
| isort | `[tool.isort]`에 `extend_skip = ["vendor"]` |
| flake8 | `.flake8`이나 `setup.cfg`의 `[flake8]`에 `extend-exclude = vendor` |
| mypy | `[tool.mypy]`에 `exclude = ['^vendor/']`. 게이트웨이가 `shared_runtime`을 import하면 `[[tool.mypy.overrides]]`로 그 모듈에 `follow_imports = "skip"` |
| pyright | `[tool.pyright]`에 `exclude = ["vendor", "**/node_modules", "**/__pycache__", "**/.*"]`. `exclude`는 기본값을 덮어쓰므로 기본값도 함께 적습니다 |
| pytest | `[tool.pytest.ini_options]`에 `testpaths = ["tests"]`, `norecursedirs = ["vendor", ".*", "build", "dist", "node_modules", "venv", "*.egg"]`. `norecursedirs`도 기본값을 덮어씁니다 |
| coverage | `[tool.coverage.run]`에 `omit = ["vendor/*"]` |
| pre-commit | `.pre-commit-config.yaml` 맨 위에 `exclude: ^vendor/` |
| 사내 정적 분석, 비밀값 스캐너 | 설정 위치와 `vendor/` 제외 여부를 사람에게 묻습니다(**미확정**). 비밀값 스캐너는 `vendor/`도 검사하는 편이 안전합니다 |

확인 명령은 템플릿 루트에서 실행합니다. 다른 도구도 대상 파일 목록이나 오류 출력에 `vendor/`가 0건인지 봅니다.

```sh
ruff check . --show-files | grep -c '/vendor/'          # 0 (ruff를 쓸 때)
TPY -m pytest --collect-only -q | grep -c '^vendor/'      # 0
```

**의존성 분리.** 템플릿 의존성(`pyproject.toml`, requirements 파일, 사내 lock)과 Hermes PM 환경(S3)을 섞지 않습니다. 이유는 다음과 같습니다.

- Hermes 환경은 `uv.lock`으로 버전을 고정하고 PM(`pm.build_env`)으로만 만듭니다(0.3절, `pm/AGENTS.md`). 템플릿 lock에 Hermes 의존성을 넣으면 두 resolver가 같은 패키지의 버전을 두고 부딪힙니다. lock 밖에서 풀다 Pillow 버전 충돌로 실패한 기록이 있습니다(`yield_addons/PORTING.md` 4장).
- Python 버전이 다를 수 있습니다. Hermes는 3.14 기준이고 템플릿은 템플릿이 정한 버전을 씁니다(7장 D-4).
- A안의 게이트웨이는 Hermes를 import하지 않습니다. dashboard를 `hermes_python`으로 별도 프로세스로 띄웁니다. 게이트웨이가 Hermes에서 가져다 쓰는 것은 `shared_runtime.py` 정도이고, 이 파일은 표준 라이브러리만 import합니다.

방법은 다음과 같습니다.

- 템플릿 `pyproject.toml`에 Hermes를 의존성으로 넣지 않습니다. `vendor/yield-hermes`를 path 의존성이나 `pip install -e`로 설치하지 않습니다. uv workspace의 `members`나 Poetry의 `packages`가 `vendor/` 아래를 잡지 않게 합니다.
- 게이트웨이로 옮긴 코드가 쓰는 패키지(예: `_prepare_home`의 PyYAML, WS 클라이언트)는 템플릿 의존성에 따로 적습니다.
- Hermes 환경은 S3처럼 Hermes 루트에서 `pm.build_env`로 저장소 밖 `<HERMES_VENV>`에 만듭니다. Hermes 의존성은 `vendor/yield-hermes/uv.lock`과 `yield_addons/requirements-yield.txt`가 정합니다.

### 2.8 이미 두 폴더로 S7까지 진행한 경우

325dffe5d0 판으로 진행했으면 템플릿 폴더와 yield-hermes 폴더가 따로 있습니다. S8로 가기 전에 한 번 옮깁니다. 사람이 부록 F의 F-MOVE를 붙입니다. 이미 끝낸 S0~S7을 처음부터 다시 하지 않습니다. F-MOVE는 옮긴 뒤 필요한 확인만 다시 합니다. 순서는 다음과 같습니다.

1. 옛 폴더에서 받은 커밋(출처 커밋)을 찾고, `yield_addons/` 밖 변경이 없는지 봅니다.
2. 2.6절 방법으로 `vendor/yield-hermes`에 들여오고 트리 해시를 비교합니다.
3. 옛 폴더에서 고친 `yield_addons` 파일(S5의 `oracle.py`, S6의 `config.yaml.template` 등)을 패치로 옮겨 `vendor-local: ` 커밋으로 남기고 `VENDOR.md`에 적습니다.
4. venv를 확인합니다. venv에는 만든 경로가 박혀 있습니다. 옛 폴더 안에 있거나 옛 폴더를 가리키면 저장소 밖에 다시 만듭니다.
5. 공용 런타임을 새 위치에서 다시 만들고 S3 완료 조건을 다시 실행합니다.
6. 옛 폴더를 가리키는 `plugins/yield` 링크를 정리합니다. S6 임시 `HERMES_HOME`과 사번 폴더의 링크는 옛 폴더 절대 경로를 가리킵니다. 게이트웨이는 링크가 이미 있으면 다시 만들지 않습니다(`router.py:283-289`).
7. S6 확인(부록 G의 새 압축 판정 포함)과 S7 확인을 새 위치에서 다시 실행합니다.
8. 템플릿 도구에서 `vendor/`를 뺍니다(2.7절).
9. 진행 기록(`DECISIONS.md`, `PROGRESS.md`, `MAPPING.md`, `TEMPLATE_MAP.md`)의 경로를 고칩니다.
10. 옛 폴더는 사람이 확인할 때까지 지우지 않습니다. 되돌릴 때 씁니다.

Windows에서 로컬 시험을 하면 아래를 지킵니다.

- `git archive`는 `-o` 파일로 받고 `tar -xf`로 풉니다. PowerShell 5.1 파이프는 바이너리를 바꿉니다.
- 경로가 `vendor\yield-hermes\`만큼 길어집니다. `node_modules` 아래 경로가 260자를 넘으면 풀기나 빌드가 실패합니다. `git config core.longpaths true`와 Windows 긴 경로 설정이 켜져 있는지 확인합니다(**미확정**, 사내 PC 정책).
- 사번 폴더의 `plugins\yield`는 junction입니다(`router.py:285-287`). 링크만 지우려면 `cmd /c rmdir <링크>`를 씁니다. PowerShell 5.1의 `Remove-Item -Recurse`는 링크 대상 안의 파일까지 지울 수 있으므로 쓰지 않습니다.
- Windows venv는 `pyvenv.cfg`와 `Scripts\*.exe`에 만든 경로가 들어 있습니다. 옮기지 말고 다시 만듭니다.
- Windows에서는 샌드박스 `none`만 됩니다(`router.py:64`). 로컬 시험용입니다.

---

## 3. 사내 템플릿 분석과 대응표

### 3.1 템플릿 구조표 (S1의 결과물)

템플릿을 읽고 `docs/porting/TEMPLATE_MAP.md`에 아래 표를 채웁니다. 각 칸에는 템플릿의 실제 파일:행과 짧은 설명을 씁니다. 없으면 "없음"이라고 씁니다. 추측으로 채우지 않습니다.

| 항목 | 확인할 질문 | 템플릿의 위치(파일:행) | 내용 요약 |
| --- | --- | --- | --- |
| 앱 팩토리 | `FastAPI()`를 어디서 만듭니까? `create_app()` 같은 함수가 있습니까? | | |
| 시작·종료 처리 | `lifespan` 또는 `on_event("startup"/"shutdown")`를 씁니까? 자식 프로세스 정리 예시가 있습니까? | | |
| 라우터 등록 | 라우터 파일 위치, `include_router` 호출 위치, prefix 규칙 | | |
| 설정 방식 | `pydantic-settings`의 `BaseSettings`? `.env`? YAML? 환경별 파일? 설정 객체를 어떻게 얻습니까? | | |
| 비밀값 | 비밀값을 어디서 읽습니까? (환경변수, 볼트, 마운트 파일) | | |
| 의존성 주입 | `Depends`로 무엇을 주입합니까? (설정, DB 세션, 현재 사용자) | | |
| DB 세션·풀 | 어떤 DB 드라이버? Oracle 지원? 풀 크기 설정? 세션 수명 | | |
| 인증 | 인증 미들웨어나 의존성이 있습니까? 쿠키, 헤더, SSO, JWT 중 무엇? 현재 사용자 객체 모양 | | |
| CORS·Origin | CORS 설정, CSRF 방어 | | |
| 로깅 | 로거 설정 위치, 형식(JSON?), 요청 ID, 비밀값 가림 | | |
| 예외 처리 | 예외 처리기, 오류 응답 모양(예: `{"code","message"}`) | | |
| 상태 확인 | `/health`, `/ready` 같은 엔드포인트 | | |
| WebSocket | WebSocket 라우트 예시가 있습니까? | | |
| HTTP 클라이언트 | `httpx`, `aiohttp`, `requests` 중 무엇을 씁니까? | | |
| 백그라운드 작업 | BackgroundTasks, 큐, 스케줄러 | | |
| 테스트 방식 | `pytest`? `TestClient`? 픽스처 위치, 실행 명령 | | |
| 린트·형식 | ruff, black, mypy 설정과 실행 명령. 특정 폴더(`vendor/`)를 빼는 설정이 어디에 있습니까? | | |
| 의존성 관리 | `requirements.txt`, `pyproject.toml`, 사내 PyPI 미러 | | |
| Python 버전 | 템플릿이 정한 버전 | | |
| 배포 설정 | Dockerfile, compose, Helm, systemd 등. 기본 실행 명령과 포트 | | |
| 사용자·권한 | 컨테이너 실행 사용자, 읽기 전용 파일 시스템 여부, seccomp/AppArmor 설정 | | |

### 3.2 구성 요소 대응표 (S2의 결과물)

`docs/porting/MAPPING.md`에 아래 표를 채웁니다. 왼쪽 두 칸은 이 문서가 미리 채운 초안입니다. 오른쪽 칸은 S1의 구조표를 보고 당신이 채웁니다.

| 우리 구성 요소 | 원본 위치 | 템플릿의 자리(파일 경로) | 방식 | 빈자리 규칙 적용 여부 | 비고 |
| --- | --- | --- | --- | --- | --- |
| 게이트웨이 설정 | `router.py:522-547` argparse와 `YIELD_*` 환경변수 | | 템플릿 설정 클래스 필드로 | | 부록 B의 이름 |
| 사번 인증 | `router.py:95` `employee_id`, `:408` 401 | | 템플릿 인증 의존성 또는 미들웨어 | | 쿠키 이름 **미확정** |
| Origin 검사 | `router.py:101` `origin_allowed`, `:419-421` | | 미들웨어 | | |
| PTY 차단 | `router.py:422-423` | | 미들웨어 또는 라우트 | | |
| 사번 폴더 준비 | `router.py:257-290` `_prepare_home` | | 서비스 모듈 | | |
| dashboard 환경 구성 | `router.py:292-304` `_environment` | | 서비스 모듈 | | |
| dashboard 기동·대기·정지 | `router.py:312-360` | | 서비스 + lifespan | | |
| 샌드박스 명령 | `router.py:111-203` | | 순수 함수 모듈 | | 그대로 복사 |
| 공용 런타임 확인 | `shared_runtime.py` | | 시작 시 검사 | | |
| HTTP 중계 | `router.py:451-484` | | catch-all 라우트 | | 재시도 규칙 유지 |
| WS 중계 | `router.py:487-514` | | WebSocket 라우트 | | |
| `/harness/*` 별칭 | `router.py:86-92`, `:390-395` | | 중계 함수 안 | | |
| 게이트웨이 로깅 | `router.py` `log` | | 템플릿 로거 | | |
| 게이트웨이 오류 응답 | 401/403/502/503/504 JSON | | 템플릿 예외 처리기 | | 상태 코드는 유지 |
| 상태 확인 | 없음 (dashboard `/api/health`) | | 템플릿 health | | |
| Yield 플러그인 | `plugins/yield/` | 복사만 (A안) | 그대로 | 아니오 | 〔B안이면 바뀜〕 |
| Oracle 연결 | `plugins/yield/oracle.py` | 복사만 (A안) | 그대로 | 아니오 | 〔B안이면 바뀜〕 |
| 결과 API | `plugins/yield/dashboard/plugin_api.py` | 복사만 (A안) | dashboard 안에서 마운트 | 아니오 | 〔B안이면 바뀜〕 |
| 엔진 설정 | `config.yaml.template` | 복사 + 사내 LLM 값 | YAML | | |
| 테스트 | `yield_addons/tests/` | | 템플릿 테스트 방식 | | 플러그인 테스트는 그대로 돌림 |
| 배포 | `PORTING.md` 7장 | | 템플릿 배포 방식 | | |
| Hermes 엔진 코드 | yield-hermes 저장소 전체 | `vendor/yield-hermes/` | 파일 복사(2.6절), `vendor/VENDOR.md` | 아니오 | 2.5절 |

### 3.3 템플릿에 자리가 없을 때의 규칙

1. **템플릿에 같은 일을 하는 자리가 있으면** 그 자리를 씁니다. 예: 템플릿에 설정 클래스가 있으면 argparse 대신 그 클래스에 필드를 더합니다.
2. **자리가 없지만 템플릿 관례로 더할 수 있으면** 관례대로 더합니다. 예: `app/services/`에 서비스 모듈이 모여 있으면 `app/services/employee_backends.py`를 새로 만듭니다. 대응표의 "빈자리 규칙 적용 여부"에 "예(관례에 맞춰 추가)"라고 쓰고 따른 관례의 예시 파일을 적습니다.
3. **자리가 없고 관례도 없으면** 묻습니다. 다음 경우는 반드시 묻습니다.
   - 인증 방식이 쿠키가 아닐 때(예: 템플릿이 JWT 헤더만 지원).
   - 템플릿이 자식 프로세스 실행을 금지하거나 컨테이너가 읽기 전용일 때.
   - 템플릿에 WebSocket 지원이 없을 때.
   - 템플릿 오류 응답 모양이 지금과 달라 프론트엔드 계약이 바뀔 때.
4. **템플릿 방식이 지금 동작과 충돌하면** 지금 동작을 지키고 묻습니다. 예: 템플릿 인증이 모든 요청에 `Authorization` 헤더를 요구하는데 프록시는 쿠키만 넣는 경우.
5. 어느 규칙을 적용했는지 대응표 비고 칸에 적습니다.

---

## 4. 단계별 이식 계획 (S0~S17)

각 단계는 같은 틀입니다. 목표, 입력 파일, 할 일, 완료 조건, 확인 명령, 하지 말 것, 붙여 넣을 프롬프트입니다. 프롬프트는 부록 F에도 모아 두었습니다.

확인 명령의 `PY`는 S3에서 만든 Hermes용 Python 실행 파일 경로입니다. `TPY`는 템플릿 앱의 Python입니다. 둘이 같을 수도 있습니다(**미확정**, 7장 D-4).

### 선행 조건 표

0.2절의 "완료 조건을 모두 확인한 뒤 다음 단계" 규칙의 예외는 이 표에 있는 것뿐입니다.

| 단계 | 시작하려면 반드시 끝나 있어야 하는 것 | 미뤄도 되는 것 |
| --- | --- | --- |
| S0 | 없음 | 테스트 기준선(4번)은 Hermes 환경이 생기는 S3 끝에서 함 |
| S1 | S0(기준선 제외) | |
| S2 | S1 | |
| S3~S8 | S2의 대응표 작성. 사람 승인 전이라도 진행 가능. 이 단계들은 게이트웨이 코드를 쓰지 않음 | S2 승인 |
| S9 이후 | S2 승인, D-1, D-2 답, S3~S8 완료 | |
| S11 | S10, D-5 답 | |
| S17 | S16, D-5, D-10, D-15 답 | |

### 단계 순서 그림

```mermaid
flowchart TD
  S0[S0 반입물 확인과 기준선] --> S1[S1 템플릿 분석]
  S1 --> S2[S2 대응표와 사람 승인]
  S2 --> S3[S3 Hermes 엔진 설치]
  S3 --> S4[S4 설정과 환경변수]
  S4 --> S5[S5 Oracle 연결]
  S4 --> S6[S6 사내 LLM 연결]
  S5 --> S7[S7 플러그인 등록과 지침 주입]
  S6 --> S7
  S7 --> S8[S8 결과 저장과 아티팩트 API]
  S8 --> S9[S9 게이트웨이 골격: 인증과 Origin]
  S9 --> S10[S10 사번별 dashboard 관리]
  S10 --> S11[S11 샌드박스]
  S11 --> S12[S12 HTTP와 WS 중계]
  S12 --> S13[S13 에이전트 루프와 세션 전체 흐름]
  S13 --> S14[S14 백그라운드 맵과 중단 시 Oracle 취소]
  S14 --> S15[S15 로깅과 관측]
  S15 --> S16[S16 테스트 이식 정리]
  S16 --> S17[S17 배포]
```

---

### S0. 반입물 확인과 기준선

**목표.** 받은 코드가 빠짐없이 왔는지 확인하고, 템플릿 저장소 안 `vendor/yield-hermes`로 들여오고, 아무것도 바꾸기 전의 테스트 결과를 기록합니다.

**입력.** bundle에서 받은 `yield-hermes` 클론 전체(이하 `<원본>`), 사내 템플릿 저장소, 이 문서 2.5절과 2.6절.

325dffe5d0 판으로 두 폴더에서 S0을 이미 끝냈으면 S0을 다시 하지 않습니다. 2.8절의 F-MOVE가 대신합니다.

**할 일.**

1~3번은 `<원본>`에서 하고, 4~5번은 템플릿 저장소에서 합니다.

1. 아래 파일과 폴더가 있는지 확인합니다. 이 중 여러 개는 원본에서 git에 커밋되지 않은 상태였습니다. 묶을 때 빠졌을 수 있습니다.
   - `yield_addons/plugins/yield/dashboard/plugin_api.py`, `manifest.json`, `index.js`
   - `yield_addons/plugins/yield/run_tool.py`
   - `yield_addons/shared_runtime.py`, `yield_addons/prepare_runtime.py`
   - `yield_addons/plugins/yield/domain/`
   - `yield_addons/tests/test_plugin_api.py`, `test_run_tool.py`, `test_interrupt_cancel.py`, `test_map_selection_scope.py`, `test_map_selection_round2.py`, `test_auto_learning_off.py`, `test_router_alias.py`, `test_router_upstream_reset.py`, `test_shared_runtime.py`
2. 들어 있으면 안 되는 것이 있는지 확인합니다. 있으면 사람에게 알리고 지우지 말고 기다립니다.
   - `.env` 파일, `*.env`, `oracle.env`
   - `yield_results/` (개발 중 만든 결과)
   - `SYLDAIX/` (사번 폴더)
   - `.omc/` 폴더
3. 원본 Hermes 파일이 바뀌지 않았는지 확인합니다.
4. 2.6절 "들여오기 절차"로 `<원본>`의 커밋을 템플릿 안 `vendor/yield-hermes`에 들여옵니다. 트리 해시가 다르면 멈춥니다.
5. 테스트 기준선을 기록합니다. 이 단계에서는 S3 전이라 Hermes 환경이 없을 수 있습니다. 환경이 없으면 5번은 S3 끝에서 `vendor/yield-hermes`에서 합니다.

**완료 조건.**

- 1번 목록이 모두 있습니다.
- 2번 목록이 없거나, 있으면 사람에게 알렸습니다.
- `vendor/VENDOR.md`가 있고, `git rev-parse HEAD:vendor/yield-hermes`가 출처 커밋의 트리 해시와 같습니다.
- 기준선 테스트 수가 `PROGRESS.md`에 있습니다.

**확인 명령.**

```sh
# 1~3은 <원본>에서 실행합니다
# 1. 필수 파일
for f in yield_addons/plugins/yield/dashboard/plugin_api.py yield_addons/plugins/yield/run_tool.py \
         yield_addons/shared_runtime.py yield_addons/prepare_runtime.py yield_addons/tests/test_plugin_api.py; do
  test -f "$f" && echo "OK $f" || echo "MISSING $f"; done
ls yield_addons/tests/test_*.py | wc -l   # 12
ls yield_addons/tests/conftest.py
# 2. 들어 있으면 안 되는 것 (이름만 출력, 내용은 열지 않음)
find . -name '*.env' -o -name '.env' -o -name yield_results -o -name SYLDAIX -o -name .omc | grep -v node_modules
# 3. 원본 Hermes 변경 없음 (git이 있을 때). 원본 커밋은 5894e750c3
git diff --stat 5894e750c3 -- . ':(exclude)yield_addons' | tail -1          # 비어 있어야 합니다
git status --porcelain -- . ':(exclude)yield_addons' | grep -v '\.omc/'     # 비어 있어야 합니다(미추적 파일 포함)
# 4. 들여오기 확인 (템플릿 루트에서). 두 줄이 같아야 합니다
git rev-parse HEAD:vendor/yield-hermes
git -C <원본> rev-parse '<출처 커밋>^{tree}'
# 5. 기준선 (S3 뒤, vendor/yield-hermes에서)
HT yield_addons/tests -q
```

참고 수치: 2026-12-06 macOS에서 `176 passed, 2 skipped`였습니다(측정). Linux에서는 macOS 전용 Seatbelt 테스트가 건너뛰어지고, 실제 bwrap 테스트가 돕니다. 숫자가 달라도 됩니다. 회사 기계에서 나온 숫자를 기준으로 삼습니다.

**하지 말 것.** `.env`를 열어 내용을 출력하지 않습니다. 빠진 파일을 다른 곳에서 비슷한 것으로 만들어 채우지 않습니다.

**프롬프트.** 부록 F의 F-1(시작 프롬프트) 다음에 F-S0을 붙입니다. S0~S6은 하나씩 진행합니다(0.5절).

---

### S1. 사내 템플릿 분석

**목표.** 템플릿 구조를 3.1절의 표로 정리합니다.

**입력.** 사내 FastAPI 템플릿 저장소 전체, 템플릿 README, 사내 개발 가이드.

**할 일.**

1. 템플릿의 파일 트리를 3단계 깊이까지 출력해 `TEMPLATE_MAP.md` 맨 위에 붙입니다.
2. 3.1절 표의 모든 행을 채웁니다. 각 칸에 파일:행을 적습니다.
3. 템플릿의 테스트를 그대로 한 번 돌려 결과를 적습니다.
4. 템플릿 앱을 그대로 한 번 띄워 상태 확인 엔드포인트가 응답하는지 봅니다.

**완료 조건.**

- 3.1절 표의 모든 행에 "파일:행" 또는 "없음"이 있습니다. 빈칸이 없습니다.
- 템플릿 테스트 결과와 기동 결과가 기록돼 있습니다.

**확인 명령.**

```sh
find <템플릿루트> -maxdepth 3 -not -path '*/.git*' -not -path '*/node_modules*' | sort
grep -rn "FastAPI(\|include_router\|lifespan\|BaseSettings\|Depends(\|add_middleware\|exception_handler\|WebSocket" <템플릿루트> --include=*.py
<템플릿 테스트 명령>
```

**하지 말 것.** 이 단계에서 템플릿 코드를 고치지 않습니다. 표에 "아마", "보통"을 쓰지 않습니다.

**프롬프트.** F-S1.

---

### S2. 대응표와 사람 승인

**목표.** 3.2절 대응표를 채우고 사람의 승인을 받습니다. 승인 전에는 S9 이후의 코드를 쓰지 않습니다.

**입력.** `TEMPLATE_MAP.md`, 이 문서 3.2절, 부록 C.

**할 일.**

1. 3.2절 표의 오른쪽 칸을 채웁니다. 3.3절 규칙을 적용하고 어느 규칙을 썼는지 적습니다.
2. 7장 목록에서 아직 답이 없는 항목을 `QUESTIONS.md`에 옮깁니다.
3. 사람에게 `MAPPING.md`와 `QUESTIONS.md`를 검토해 달라고 요청하고 멈춥니다.

**완료 조건.**

- 대응표에 빈칸이 없습니다.
- 사람이 `DECISIONS.md`에 "대응표 승인, A안(또는 B안), 날짜"를 적었습니다.
- 7장의 D-1(방향), D-2(쿠키), D-3(LLM 주소와 형식), D-5(운영 환경)에 답이 있습니다. 답이 없는 동안 S3~S8은 진행할 수 있지만 S9 이후는 진행하지 않습니다.

**확인 명령.**

```sh
grep -c "| *|" docs/porting/MAPPING.md     # 빈 칸 수. 0이어야 합니다
grep -n "승인" docs/porting/DECISIONS.md
```

**하지 말 것.** 승인 없이 게이트웨이 코드를 쓰지 않습니다. 사람 대신 결정을 적지 않습니다.

**프롬프트.** F-S2.

---

### S3. Hermes 엔진 설치 〔B안이면 바뀜〕

**목표.** 회사 Linux에서 Hermes와 Yield 의존성이 설치된 Python 환경을 만들고, 공용 런타임을 준비합니다.

**입력.** `yield_addons/PORTING.md` 2장과 4장, `yield_addons/requirements-yield.txt`, `yield_addons/prepare_runtime.py`, `yield_addons/shared_runtime.py`, 원본 `CONTRIBUTING.md`, `pm/AGENTS.md`.

**할 일.**

명령은 모두 Hermes 루트(`vendor/yield-hermes`)에서 실행합니다. venv는 저장소 밖 `<HERMES_VENV>`에 만듭니다(2.5절). 저장소 안에 만들면 템플릿 `.gitignore`에 넣어야 하고, 폴더를 옮기면 깨집니다.

1. Python 버전을 확인합니다. 원본 Hermes는 Python 3.14를 기준으로 합니다(`PORTING.md:28-33`). 서버 점검은 3.11.14로도 했습니다. 회사가 허용하는 버전을 확인합니다(**미확정**, 7장 D-4). `pm.build_env`는 `--python`을 주지 않으면 PM이 고정한 Python을 씁니다. 정한 Python을 `--python <절대 경로>`로 넘깁니다(`pm/build_env.py:43`).
2. 외부 인터넷이 막혀 있으면 아래를 모두 미리 들여와야 합니다(**미확정**, 7장 D-6). 하나라도 없으면 멈추고 묻습니다.
   - Python 패키지: 사내 PyPI 미러 또는 wheel 묶음. `pm.build_env`의 `--offline`, `--wheelhouse` 옵션은 우리가 시험하지 않았습니다(`PORTING.md:169`).
   - PM이 받는 도구(uv, node): `prepare_runtime.py`가 PM으로 node, npm, uv를 설치합니다(`ensure(package)` 반복문).
   - npm 의존성은 없습니다. 원본 웹 화면과 TUI를 지워서 빌드할 프론트엔드가 없습니다. MCP 서버를 `npx`로 띄우면 그 패키지는 사내 npm 미러에서 받습니다(**미확정**).
3. PM으로 환경을 만듭니다. 명령은 `PORTING.md:164-171`과 같습니다. 임시 파일은 `/tmp`가 아니라 Hermes 루트의 `build/`에 둡니다. 이 폴더는 템플릿 `.gitignore`의 `/vendor/yield-hermes/build/`로 무시됩니다(2.6절).

   ```sh
   mkdir -p build
   python3 -m pm.build_env --python <정한 Python 절대 경로> --source . --export-requirements build/req_hermes.txt --extra web --extra sms --extra mcp
   cat build/req_hermes.txt yield_addons/requirements-yield.txt yield_addons/requirements-yield-test.txt > build/req_all.txt
   python3 -m pm.build_env --python <정한 Python 절대 경로> --requirements build/req_all.txt --lock uv.lock --out <HERMES_VENV>
   <HERMES_VENV>/bin/python --version     # 정한 버전인지 확인. 이 경로가 PY이고 게이트웨이 설정 hermes_python입니다
   ```

   `pm.build_env`의 정확한 옵션은 `python3 -m pm.build_env --help`로 먼저 확인합니다.
   `mcp` extra가 없으면 MCP SDK가 설치되지 않아 MCP 도구가 꺼집니다(`tools/mcp_tool.py:87-94`). `requirements-yield-test.txt`는 테스트용 pytest입니다. 이 환경은 S3 완료 조건과 S16에서 테스트도 돌리므로 붙입니다. 운영 pod 이미지(S17)의 환경에는 붙이지 않습니다.
4. 할 일 없음. 원본 웹 화면(`web/`)과 TUI(`ui-tui/`)를 지웠고, 사번별 dashboard는 화면 없는 `hermes serve`로 뜹니다(`router.py`의 `dashboard_command`). `npm ci`와 화면·TUI 빌드를 하지 않습니다. 이전 판대로 이미 만들었으면 그대로 두어도 쓰이지 않습니다.
5. 실행 서버에는 node가 반드시 있어야 합니다. 공용 런타임 검사가 실행 가능한 node를 요구하고(`shared_runtime.py`의 `node_problem`), stdio MCP 서버(`npx` 등)를 node로 돌립니다. 회사가 실행 서버에 node를 금지하면 A안이 막힙니다. 그때는 멈추고 묻습니다(7장 D-7).
6. 공용 런타임을 준비하고 확인합니다. 준비는 실제로 돌릴 OS와 아키텍처에서 합니다. PM이 그 OS와 아키텍처용 node, npm, uv를 공용 저장소에 설치합니다(`prepare_runtime.py`). 사번은 설치할 수 없어서 `npx`·`uvx`로 띄우는 MCP 서버가 이 npm·uv를 씁니다. 이미 준비한 저장소에 npm이 없으면 다시 돌립니다.

   ```sh
   PY yield_addons/prepare_runtime.py
   PY yield_addons/shared_runtime.py      # 빠진 것이 있으면 이름을 출력하고 실패합니다
   ```

7. S0의 4번(테스트 기준선)을 지금 실행하고 기록합니다.

**완료 조건.**

- `PY -c "import hermes_cli, oracledb, plotly, langchain_core, yaml"`이 오류 없이 끝납니다.
- `PY yield_addons/shared_runtime.py`가 `export` 줄을 출력하고 0으로 끝납니다.
- `HT yield_addons/tests -q`의 결과가 기록돼 있고 실패가 0입니다. 실패가 있으면 6장을 보고, 그래도 모르면 묻습니다.

**확인 명령.** 위 세 줄.

**하지 말 것.** `pip install -e ".[web]"`를 쓰지 않습니다. Python 3.14에서 Pillow 버전 충돌로 실패했습니다(`PORTING.md:152-153`). 만든 PM 환경에 `pip`로 패키지를 더하지 않습니다. 바꿔야 하면 `requirements-yield.txt`를 고치고 새 `--out`으로 다시 만듭니다.

**B안이면.** 템플릿 환경 하나에 Hermes를 설치합니다. PM 환경 규칙과 템플릿 의존성 관리가 충돌할 수 있습니다. 사람에게 설치 방식을 묻습니다.

**프롬프트.** F-S3.

---

### S4. 설정과 환경변수

**목표.** 비밀값과 설정의 자리를 정합니다. 엔진 설정(`config.yaml.template`)과 게이트웨이 설정(템플릿 설정 클래스)을 나눕니다.

**입력.** `yield_addons/config.yaml.template`, `yield_addons/router.py:522-547`, `yield_addons/plugins/yield/oracle.py:14-31`, 부록 B, `TEMPLATE_MAP.md`의 설정·비밀값 행.

**할 일.**

1. 부록 B의 표를 `MAPPING.md`에 붙이고, 각 이름이 사내에서 어디서 오는지(환경변수, 볼트, 마운트 파일) 적습니다.
2. 게이트웨이 설정 필드를 템플릿 설정 클래스 방식으로 설계합니다. 이름은 부록 B의 "게이트웨이 설정" 행을 따릅니다. 값은 넣지 않습니다. 경로 설정은 B.2의 기본값을 따릅니다. `hermes_repo`만 기본값(`vendor/yield-hermes`, 템플릿 루트 기준)이 있고, `hermes_python`과 `users_root`는 기본값 없이 반드시 지정합니다.
3. 엔진 설정 틀(`config.yaml.template`)은 S6에서 사내 LLM 값을 넣을 때까지 그대로 둡니다. 다음 키는 반드시 유지합니다.
   - `plugins.enabled: [yield]`
   - `platform_toolsets.cli: [hermes-cli, yield]`
   - `tools.tool_search.enabled: "off"` (따옴표 필수. 따옴표 없는 `off`는 YAML에서 false가 됩니다)
   - `auxiliary.background_review.enabled: false`, `curator.enabled: false`
4. Oracle 비밀값은 `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN`입니다. 게이트웨이가 시작할 때 한 번 읽어(`router.py:221` `oracle_env`) 각 dashboard 환경에 넣습니다(`router.py:298`). 파일로 줄 때는 `YIELD_ORACLE_ENV_FILE`이 가리키는 dotenv 파일의 `ORACLE_*` 키만 읽습니다(`oracle.py:21-31`).
5. 게이트웨이가 dashboard에 넘기지 않는 환경변수 규칙을 그대로 지킵니다. `HERMES_*`, `ORACLE_*`(따로 넣음), `YIELD_*`, `XDG_*`, `HOME`, `USERPROFILE`, `TMPDIR`, `TEMP`, `TMP`, `PWD`는 걸러냅니다(`router.py:295-297`).

**완료 조건.**

- `MAPPING.md`에 부록 B의 모든 이름과 출처가 있습니다.
- 비밀값이 저장소의 어느 파일에도 없습니다.

**확인 명령.**

```sh
# 비밀값처럼 보이는 줄 찾기 (값을 출력하지 않고 파일 이름만). 템플릿 루트에서 실행하면 vendor/도 함께 봅니다
grep -rlE "(PASSWORD|API_KEY|SECRET|TOKEN)\s*[:=]\s*['\"]?[A-Za-z0-9]" --include=*.py --include=*.yaml --include=*.env . | grep -v node_modules
PY - <<'EOF'
import os
for k in ("ORACLE_USER","ORACLE_PASSWORD","ORACLE_DSN","YIELD_ORACLE_ENV_FILE"):
    print(k, "설정됨" if os.environ.get(k) else "없음")
EOF
```

**하지 말 것.** 비밀값을 `config.yaml`에 넣지 않습니다(`yield_addons/README.md:23-25`). 새 `HERMES_*` 환경변수를 만들지 않습니다. 동작 설정은 `config.yaml`이나 템플릿 설정 클래스에 둡니다.

**프롬프트.** F-S4.

---

### S5. Oracle 연결 〔B안이면 바뀜〕

**목표.** 사내 Oracle에 플러그인의 연결 코드로 붙는지 확인합니다.

**입력.** `yield_addons/plugins/yield/oracle.py`, `yield_addons/plugins/yield/tools/list_tables.py`, `yield_addons/tests/test_yield_plugin.py:163-183`.

**할 일.**

1. 사내 Oracle 접속 방식을 확인합니다(**미확정**, 7장 D-8).
   - `python-oracledb` thin 모드(기본, Oracle Client 불필요)로 되는지, thick 모드(Instant Client)가 필요한지.
   - DSN 형식(Easy Connect, TNS 별칭, wallet).
   - 읽기 전용 계정인지.
2. `list_tables`는 접속 계정이 소유한 테이블만 봅니다(`USER_TABLES`, `tools/list_tables.py:37-48`). 사내 계정이 다른 스키마의 테이블을 권한이나 동의어로 읽는 구조라면 필요한 테이블이 목록에 안 나오고, 다른 도구의 조회도 실패할 수 있습니다. 소유 스키마, 동의어, 조회 권한을 사람에게 확인합니다. 도구 코드를 고쳐야 하면 별도 변경으로 승인을 받습니다.
3. 필요한 테이블이 있는지 확인합니다. 최소한 `DF_BIN_JSON`, `DF_WF_ALL_PRB_V2`, `DF_ALL_PARA_PRB`, `DF_SYMBOL_BIN`, `DF_WF_LEGEND`, `DF_FDC_ALARM`, `DF_GMS_YIELD_WEEKLY`, `DF_GMS_YIELD_MONTHLY`, `DF_GMS_YIELD_DAILY`입니다(`instructions/domain-notes.md`). 회사 스키마에서 이름이 다르면 멈추고 묻습니다.
4. 아래 확인 명령으로 `list_tables` 도구를 직접 부르고, 결과 CSV의 `TABLE_NAME`을 필요한 테이블 목록과 비교합니다.
5. thick 모드나 wallet이 필요하면 `oracle.py`의 `_get_pool`(`:34-49`)만 고칩니다. `OracleCalls`(`:59-108`), `get_oracle_connection`(`:175-177`)은 건드리지 않습니다. 이 둘이 중단 시 취소를 맡습니다.

**완료 조건.**

- `run_tool.py`가 `status: success`를 출력합니다.
- 비교 명령이 `missing: []`를 출력하거나, 빠진 테이블이 `QUESTIONS.md`에 적혀 있습니다.

**확인 명령.**

```sh
mkdir -p build/oracle-check
PY yield_addons/plugins/yield/run_tool.py list_tables --args '{}' --workdir build/oracle-check
PY - <<'PYEOF'
import csv, glob
need = {"DF_BIN_JSON", "DF_WF_ALL_PRB_V2", "DF_ALL_PARA_PRB", "DF_SYMBOL_BIN", "DF_WF_LEGEND", "DF_FDC_ALARM",
        "DF_GMS_YIELD_WEEKLY", "DF_GMS_YIELD_MONTHLY", "DF_GMS_YIELD_DAILY"}
path = sorted(glob.glob("build/oracle-check/yield_results/*/list_tables.csv"))[-1]
have = {row["TABLE_NAME"].upper() for row in csv.DictReader(open(path, encoding="utf-8"))}
print("missing:", sorted(need - have))
PYEOF
HT yield_addons/tests/test_yield_plugin.py -q
```

`run_tool.py`는 채팅 도구와 같은 코드(`YieldPlugin.invoke`)로 도구 하나를 실행합니다. 성공하면 `status: success`, `summary: 결과 N건`, 결과 폴더 경로가 나옵니다. 개발 환경에서는 `결과 33건`이었습니다(2026-12-06 측정). 플러그인 폴더를 `sys.path`에 넣고 직접 import하지 마십시오. 플러그인의 `tools` 모듈 이름이 Hermes의 `tools` 패키지를 가립니다(`run_tool.py:114-117`). 확인 후 `build/oracle-check`를 지웁니다.

**하지 말 것.** DSN, 계정, 비밀번호를 출력하지 않습니다. 오류 메시지에 비밀번호가 섞여 나오면 그 줄을 기록에 붙이지 않습니다. `query_db`로 큰 테이블 전체를 조회하지 않습니다.

**B안이면.** `_get_pool`을 템플릿 DB 풀을 쓰도록 바꿉니다. 템플릿 풀이 `python-oracledb` 연결 객체를 돌려주는지 확인합니다. `connection.cancel()`과 `call_timeout`이 있어야 중단 시 취소가 됩니다.

**프롬프트.** F-S5.

---

### S6. 사내 LLM 연결

**목표.** Hermes가 사내 LLM으로 대화하고 도구를 부르는지 확인합니다.

**입력.** `yield_addons/config.yaml.template`, `cli-config.yaml.example:128-148`(토큰 한도), `:178-190`(헤더), `:245-275`(`providers:`와 `api_mode`), `:866-935`(보조 모델), `yield_addons/PORTING.md:217-236`, `:518`.

**할 일.**

1. 사람에게 다음을 확인합니다(**미확정**, 7장 D-3).
   - 엔드포인트 주소와 API 형식. OpenAI 호환(`/v1/chat/completions`)이 가장 유력하지만 확인되지 않았습니다.
   - 모델 이름, 컨텍스트 창 크기(입력+출력 토큰), 응답 최대 토큰.
   - 도구 호출(function calling, OpenAI `tools` 형식) 지원 여부. 병렬 도구 호출 지원 여부.
   - 스트리밍(SSE) 지원 여부.
   - 인증 방식(API 키 헤더, 사내 토큰 명령), 사내 프록시나 CA 인증서 필요 여부.
2. 임시 `HERMES_HOME`을 만들고, `config.yaml.template`을 복사한 뒤 모델 관련 키만 바꿉니다. 처음부터 새로 쓰지 않습니다. 새로 쓰면 `plugins.enabled`, 툴셋, Tool Search 끔, 자동 학습 끔이 빠져서 S7이 실패합니다.

   ```sh
   export HERMES_HOME="$PWD/build/llm-check-home"
   mkdir -p "$HERMES_HOME/plugins"
   cp yield_addons/config.yaml.template "$HERMES_HOME/config.yaml"
   ln -sfn "$PWD/yield_addons/plugins/yield" "$HERMES_HOME/plugins/yield"
   ```

   그다음 `$HERMES_HOME/config.yaml`의 `model:` 블록을 아래로 바꾸고, `providers:` 블록과 `auxiliary:` 아래 두 항목을 더합니다. 이미 있는 `auxiliary.background_review`는 그대로 둡니다. 키 값이 아니라 환경변수 이름을 넣습니다.

   ```yaml
   model:
     provider: "company-llm"
     default: "<사내 모델 이름>"
     # context_length: <확인한 값>   # 자동 감지가 틀릴 때만
   providers:
     company-llm:
       base_url: "<사내 LLM 주소>/v1"
       api_mode: chat_completions
       key_env: "COMPANY_LLM_API_KEY"
   auxiliary:
     background_review:
       enabled: false            # 템플릿에 이미 있음. 지우지 않음
     compression:
       provider: "main"
     title_generation:
       provider: "main"
   ```

   `auxiliary`의 두 항목은 압축과 제목 생성 같은 보조 호출이 사내 LLM으로 가는 것을 로그로 분명히 보이게 하려는 것입니다. 이 항목이 빠지면 `auto`가 됩니다. 지금 코드의 `auto`는 주 provider와 주 모델을 먼저 씁니다(`agent/auxiliary_client.py:4666-4693`). 주 provider가 정해져 있으면 그 provider가 실패해도 OpenRouter 같은 다른 provider를 찾지 않고 거부합니다(`:4627-4639`). `cli-config.yaml.example:884`의 "OpenRouter → Nous Portal → main endpoint" 설명은 이 코드와 맞지 않습니다. 그래도 `main`을 명시하는 것을 권장합니다. 로그에 `Auxiliary compression: using main (...)`이 찍혀 판정이 쉽습니다. 다른 보조 작업(vision, web_extract 등)도 외부 호출 시도가 보이면 같은 방식으로 `main`을 줍니다.
3. 아래 순서로 확인합니다. 하나가 실패하면 다음으로 가지 않습니다.
   1. 도구 없는 단순 대화.
   2. 도구 한 번 호출(예: "list_tables로 테이블 목록 보여줘").
   3. 도구 여러 번 연속 호출(예: 대표 질문).
   4. 압축 유발. Hermes가 스스로 압축하게 만들고, 로그로 판정합니다. 전체 절차와 실패 대처는 부록 G에 있습니다.

      **판정 기준.**
      - **모델에게 직접 "대화를 요약하라"고 시키지 않습니다.** 그것은 압축 시험이 아닙니다. 압축은 Hermes가 임계값을 넘을 때 스스로 합니다.
      - **요약 내용이나 형식으로 판정하지 않습니다.** 요약에 부가 설명이 섞여도 실패가 아닙니다. Hermes도 형식으로 실패 처리하지 않습니다. 실패로 보는 것은 빈 응답, 출력 한도 잘림, `## ` 제목이 없는 거절문뿐입니다(`agent/context_compressor.py:182-193`, `:3861-3880`).
      - **로그로만 판정합니다.** 아래 성공 줄 세 가지가 모두 나오고 실패 줄이 없으면 성공입니다.

      | 판정 | 로그 줄 |
      | --- | --- |
      | 성공 | `context compression done: session=<SID> messages=A->B` (B < A) |
      | 성공 | `Auxiliary compression: using main (<모델>) at <사내 LLM 주소>/v1` |
      | 성공 | `context compression attempt telemetry`의 `"commit_status":"committed"`와 `"fallback_used":false` |
      | 실패 | `Summary generation failed` (이유가 괄호나 뒤 문구로 붙음) |
      | 실패 | `Summary generation failed — inserting deterministic fallback context summary` |
      | 실패 | `custom/main requested but no endpoint credentials found` |
      | 실패 | `Compression refused: compressed transcript would be larger than the original` |
      | 정상 | `Skipping preflight compression: ... is not anchored on real usage ...; deferring to the next response`. 같은 세션으로 턴을 더 보냅니다 |

      **짧은 시험에서 압축이 잘 안 도는 이유.**
      - 압축은 요청 토큰이 `threshold_tokens` 이상일 때만 돕니다(`agent/context_compressor.py:3011`). 512K 미만 창은 비율이 0.75 이상이라 128K 모델이면 약 96,000 토큰이 필요합니다(`:2764-2768`).
      - `context_length`를 64,000 아래로 두면 에이전트가 뜨지 않습니다(`agent/agent_init.py:2068`, `agent/model_metadata.py:274`). 그래서 `context_length`를 줄이지 않고 `compression.threshold_tokens`(절대 토큰 상한)로 임계값을 낮춥니다(`agent/context_compressor.py:2751-2756`).
      - 메시지 수가 `protect_first_n + protect_last_n + 1`(기본 24) 이하이고 대략 추정치가 임계값 미만이면 사전 검사를 건너뜁니다(`agent/turn_context.py:456-459`). `protect_last_n`을 4로 줄입니다.
      - `--oneshot --resume`로 이어 보내면 새 프로세스에는 실제 사용량이 없어 처음 한두 턴은 압축을 미룹니다(`agent/context_compressor.py:2983-3000`).
      - 최근 구간은 10,000~25,000 토큰을 보호합니다(`agent/context_compressor.py:926-927`, `:2239`). 중간 구간이 작으면 압축이 거절됩니다. 시험 글을 6개 넣습니다.

      **설정.** 시험용 `HERMES_HOME`의 `config.yaml`에 아래를 더합니다. `threshold_tokens`는 3-1의 첫 호출 입력 토큰(`grep "API call #1" "$HERMES_HOME/logs/agent.log" | head -1 | grep -o "in=[0-9]*"`)에 16,000을 더한 값입니다.

      ```yaml
      model:
        context_length: <사내 모델의 실제 창, 64000 이상>   # model 블록에 한 줄 더함
      compression:
        threshold_tokens: <3-1의 in= 값 + 16000>         # 예: in=34200이면 50000. 시험 뒤 지움
        protect_last_n: 4                                # 시험 뒤 지움
      ```

      **실행.** 저장소 루트에서 실행합니다. 시험 글 6개를 만드는 명령은 부록 G.3에 있습니다.

      ```sh
      SID=$(PY -m hermes_cli.main chat --oneshot -q "안녕하세요. '시작'이라고만 답하세요." 2>&1 | awk '/^Session:/{print $2; exit}')
      for i in 1 2 3 4 5 6; do
        PY -m hermes_cli.main chat --oneshot --resume "$SID" --query-file "build/s6-turns/t$i.txt" 2>&1 | grep "^Messages:"
      done
      PY -m hermes_cli.main chat --oneshot --resume "$SID" -q "지금까지 받은 참고 글이 몇 개였는지 숫자 하나로 답하세요."
      PY -m hermes_cli.main chat --oneshot --resume "$SID" -q "1번 참고 글은 무엇에 관한 내용이었는지 한 문장으로 답하세요."
      ```

      마지막 두 질문 중 하나에서 압축이 돌고 `Messages:` 숫자가 줄어듭니다. 아직 안 돌았으면 같은 `--resume` 명령으로 질문을 한두 번 더 보냅니다. 요약 호출 한 번에 몇 분 걸릴 수 있습니다. 판정 명령은 부록 G.5에 있습니다.

      시험 뒤 `threshold_tokens`와 `protect_last_n`을 지웁니다. `context_length`는 실제 창 크기가 확인됐으면 남깁니다.
4. 도구 호출 형식을 고정 사례로 확인합니다. 사내 엔드포인트에 직접 요청을 보내(비밀값은 환경변수로) 응답 JSON에서 다음을 봅니다.
   - `choices[0].message.tool_calls[].id`, `function.name`, `function.arguments`가 있고 `arguments`가 JSON 문자열입니다.
   - 도구 결과를 `role: "tool"`과 같은 `tool_call_id`로 돌려보내면 모델이 이어서 답합니다.
   - 한 응답에 도구 호출이 둘 이상 올 수 있는지(병렬 호출). 안 되면 기록만 합니다.
   - `finish_reason`이 `tool_calls`, `stop`, `length` 중 무엇으로 오는지. `length`면 출력 한도에 걸린 것입니다.
5. 확인할 호환 문제는 다음과 같습니다.
   - **도구 정의 형식.** Yield 도구 스키마는 pydantic 모델을 `langchain_core`의 `convert_to_openai_tool`로 바꾼 OpenAI 형식입니다(`tools/registry.py:63-76`). `Literal`, 중첩 객체, `anyOf`(`str | None`)가 들어 있습니다. 사내 모델이 `anyOf`나 깊은 중첩을 거부하면 400이 납니다. 그때는 묻습니다. 스키마를 직접 고치지 않습니다.
   - **도구 개수.** Tool Search를 끈 상태에서 모델에 가는 도구는 `hermes-cli`와 `yield`를 합쳐 25개였습니다(`PORTING.md:212-214`, 측정). 사내 모델의 도구 개수 한도를 확인합니다.
   - **입력 토큰.** 시스템 프롬프트, 25개 도구 정의, 매 턴의 업무 지식(`domain-notes.md` 전체)이 매 호출에 들어갑니다. 컨텍스트 창이 작으면 대화 몇 턴 만에 압축이 돕니다. `context_length`를 정확히 넣어야 압축 시점이 맞습니다(`cli-config.yaml.example:135-141`).
   - **출력 토큰.** 출력 한도는 provider가 정한다고 설명돼 있습니다(`cli-config.yaml.example:151-152`). 서버 기본 출력 한도, 추론 토큰이 그 한도에 포함되는지, `finish_reason: length`가 나올 때 Hermes가 어떻게 이어가는지 확인합니다.
   - **스트리밍.** 웹 채팅은 스트리밍 이벤트로 글자를 보여 줍니다. 스트리밍 중 도구 호출 조각(tool_call delta) 형식이 OpenAI와 다르면 도구 인자가 깨집니다. Hermes가 비스트리밍으로 바꾸는 것은 특정 오류에서만입니다(`agent/chat_completion_helpers.py:3515-3562` 근처). 엔드포인트가 스트리밍을 지원하지 않으면 묻고, 사람이 정하면 스트리밍을 끄는 설정을 찾아 씁니다. CLI 시험만으로는 웹 채팅 스트리밍을 증명하지 못합니다. S13에서 `/api/ws`로 다시 확인합니다.
   - **추론 모델.** 사내 모델이 별도 추론 필드를 돌려주면 Hermes가 처리하는지 로그로 확인합니다.
   - **사내 CA와 프록시.** 사내 인증서나 프록시가 필요하면 그 파일과 환경변수가 S11의 샌드박스 안에서도 보여야 합니다. 샌드박스는 `/etc/ssl`, `/etc/pki` 같은 정해진 경로만 보여 줍니다(`router.py:69-72`). 토큰을 명령으로 받는 방식(`key_cmd`)이면 그 명령도 샌드박스 안에서 돌아야 합니다.
6. 시험이 끝나면 확인한 `model`, `providers`, `auxiliary` 값을 모두 `yield_addons/config.yaml.template`에 반영합니다. `model`만 바꾸면 `company-llm`이 정의되지 않습니다. 기존 사번 폴더의 `config.yaml`은 처음 한 번만 만들어지므로 템플릿을 바꿔도 반영되지 않습니다(`router.py:262-268`). 운영 전이라 기존 사번 폴더가 없으면 상관없습니다.

**완료 조건.**

- 3번의 네 확인과 4번의 형식 확인이 모두 성공하고, 각 세션 ID와 결과 요약이 기록돼 있습니다.
- 로그에 `custom/main requested but no endpoint credentials found`(`agent/auxiliary_client.py:5137`)가 없습니다.
- 압축 시험(3번의 4)이 위 판정 기준의 성공 줄 세 가지로 확인돼 있고, 실패 줄이 없습니다.
- 보조 호출이 외부 provider로 가지 않았습니다. 아래 확인 명령의 마지막 두 줄이 출력하지 않아야 합니다. 가능하면 외부 통신이 막힌 상태에서 시험합니다.
- 시험용 `threshold_tokens`와 `protect_last_n`을 지웠습니다.
- `yield_addons/config.yaml.template`에 세 블록이 반영돼 있습니다.

**확인 명령.**

```sh
PY yield_addons/check_discovery.py                                     # 도구 5개, 프롬프트 구역 3개
PY -m hermes_cli.main chat --oneshot -q "안녕하세요. 한 문장으로 답하세요."   # 한 번 묻고 끝냄
PY -m hermes_cli.main chat --oneshot -q "list_tables로 테이블 목록을 보여줘"
grep -h "no endpoint credentials\|Auxiliary auto-detect: no provider available\|Auxiliary auto-detect: using openrouter" "$HERMES_HOME"/logs/*.log   # 출력이 없어야 합니다
grep -hE "base_url=https?://[^ ]*openrouter" "$HERMES_HOME"/logs/*.log   # 출력이 없어야 합니다
```

`grep -r "openrouter" "$HERMES_HOME/logs"`로 판정하지 않습니다. 번들 플러그인이 기동할 때 `Plugin 'openrouter' registered image_gen provider: openrouter`를 찍으므로 사내에서도 항상 걸립니다(`hermes_cli/plugins.py:372`).

`chat -q`는 `--oneshot` 없이 실제 터미널에서 실행하면 대화형으로 이어집니다(`hermes_cli/_parser.py:233-248`). `chat`의 `--api-key` 옵션은 쓰지 않습니다. 키가 명령 줄과 셸 기록에 남습니다.

**하지 말 것.** API 키를 `config.yaml`, 명령 줄 인자, 로그에 넣지 않습니다. 도구 스키마를 사내 모델에 맞춰 고치지 않습니다. 고쳐야 하면 묻습니다. Tool Search를 다시 켜지 않습니다. 켜면 모델에 가는 Yield 도구가 0개가 됩니다(`PORTING.md:212-214`).

**프롬프트.** F-S6.

---

### S7. 플러그인 등록과 지침 주입

**목표.** Hermes가 Yield 플러그인을 켜고, 도구 5개와 지침을 모델에 보내는지 확인합니다.

**입력.** `yield_addons/plugins/yield/__init__.py`, `instructions/`, `yield_addons/check_discovery.py`, `tests/test_yield_plugin.py:43-58`, `:185`, `tests/test_auto_learning_off.py`.

**할 일.**

1. S6의 임시 `HERMES_HOME`으로 `check_discovery.py`를 돌립니다.
2. 지침이 들어가는 두 길을 확인합니다.
   - 시스템 프롬프트 구역 3개: `yield.behavior`(`behavior.md`), `yield.files`(`FILES_NOTE`, `__init__.py:27-33`), `yield.background`(`background_note`, `__init__.py:53-65`). 각각 4,000자 이하여야 합니다. 넘으면 Hermes가 조용히 건너뜁니다(`hermes_cli/plugins_dispatch.py:644-645`).
   - 매 턴 컨텍스트: `pre_llm_call`(`__init__.py:112-116`)이 `domain-notes.md` 전체와 현재 KST 시각을 돌려줍니다.
3. 지침 파일을 고쳤다면 4,000자 한도와 훅 spill 한도 테스트를 다시 돌립니다.

**완료 조건.**

- `check_discovery.py` 출력에 `"enabled": true`, `"error": null`, `yield_tools_sent_to_model`에 5개, `system_prompt_sections`에 3개가 있습니다(`PORTING.md:443-444`).
- 아래 테스트가 모두 통과합니다.

**확인 명령.**

```sh
PY yield_addons/check_discovery.py
HT yield_addons/tests/test_yield_plugin.py yield_addons/tests/test_auto_learning_off.py -q
wc -c yield_addons/plugins/yield/instructions/behavior.md      # 4000 바이트가 아니라 4000자 기준. 한글은 바이트가 더 큽니다
PY -c "print(len(open('yield_addons/plugins/yield/instructions/behavior.md',encoding='utf-8').read().strip()))"
```

**하지 말 것.** 지침 내용을 이식 중에 바꾸지 않습니다. 회사 데이터와 맞지 않는 규칙을 발견하면 묻습니다. `domain-notes.md`를 시스템 프롬프트 구역으로 옮기지 않습니다. 4,000자를 넘어 건너뛰어집니다(`__init__.py:4-5`).

**프롬프트.** F-S7.

---

### S8. 결과 저장과 아티팩트 API 〔B안이면 바뀜〕

**목표.** 도구 결과가 파일로 저장되고, dashboard 안의 결과 API가 그 파일을 사번 소유권 검사 뒤에 돌려주는지 확인합니다.

**입력.** `yield_addons/plugins/yield/results.py`, `yield_addons/plugins/yield/dashboard/plugin_api.py`, `dashboard/manifest.json`, `tests/test_plugin_api.py`, 부록 A.2.

**할 일.**

1. 결과 위치 규칙을 확인합니다. `results_root()`는 `HERMES_DASHBOARD_FILES_ROOT`가 있으면 `<그 폴더>/yield_results`입니다(`results.py:34-46`). 게이트웨이가 띄운 dashboard에는 이 변수가 사번 작업 폴더로 들어갑니다(`router.py:302`).
2. 결과 폴더 구조를 확인합니다. `yield_results/<result_id>/` 안에 `meta.json`, 표마다 `.jsonl`과 `.csv`, HTML, PNG, 맨 마지막에 `artifacts.json`이 생깁니다(`results.py:340-352`, `README.md:282-290`).
3. 소유권 규칙을 확인합니다. 결과는 `meta.session_id`가 요청의 `session_id`와 정확히 같고, 그 세션이 이 사번의 `HERMES_HOME/state.db`에 있을 때만 응답합니다. 아니면 404입니다(`plugin_api.py:202-210`).
4. 결과 보관 기간과 정리 정책을 사람에게 묻습니다. 지금은 지우는 코드가 없습니다(**미확정**, 7장 D-10).

**완료 조건.** `test_plugin_api.py`와 `test_run_tool.py`가 모두 통과합니다.

**확인 명령.**

```sh
HT yield_addons/tests/test_plugin_api.py yield_addons/tests/test_run_tool.py -q
```

**하지 말 것.** 결과 API를 게이트웨이(템플릿 앱)로 옮기지 않습니다(A안). 옮기면 사번 경계가 프로세스가 아니라 코드 검사에 기대게 됩니다. 404를 403이나 다른 코드로 바꾸지 않습니다. 남의 결과 ID가 있는지 없는지 드러내지 않으려는 설계입니다.

**B안이면.** `plugin_api.router`를 템플릿 앱에 등록하고, 요청마다 현재 사번의 결과 루트와 `state.db`를 고르는 의존성을 새로 만듭니다. `_root()`(`:190`)와 `Sessions`(`:73` 근처)가 환경변수와 `get_hermes_home()`에 기대고 있어 그대로는 여러 사번을 처리하지 못합니다.

**프롬프트.** F-S8.

---

### S9. 게이트웨이 골격: 사번 인증과 Origin 검사 〔B안이면 바뀜〕

**목표.** 템플릿 앱에 게이트웨이의 첫 부분을 만듭니다. 쿠키로 사번을 얻고, 브라우저 Origin을 검사하고, `/api/pty`를 막습니다. 아직 dashboard는 띄우지 않습니다.

**입력.** `yield_addons/router.py:61-62`, `:95-109`, `:408-423`, `tests/test_router.py:151-170`, `MAPPING.md`.

**할 일.**

1. `employee_id`(`router.py:95-98`)와 `origin_allowed`(`:101-108`)를 템플릿의 인증 자리로 옮깁니다. 함수 본문은 그대로 복사합니다.
   - 쿠키 이름 기본값은 `lastuser`, 형식은 `[A-Za-z0-9_-]{1,32}`입니다. 사번이 그대로 폴더 이름이 되므로 이 형식 검사는 경로 탈출 방어입니다. 느슨하게 바꾸지 않습니다.
   - 쿠키 말고 다른 헤더는 보지 않습니다(`tests/test_router.py:155`).
2. 요청 처리 순서를 지킵니다(`router.py:413-423`).
   1. 쿠키가 없거나 형식이 틀리면 401.
   2. WebSocket 업그레이드나 POST/PUT/PATCH/DELETE에 브라우저 `Origin`이 있는데 같은 origin도 아니고 허용 목록에도 없으면 403.
   3. 경로가 `/api/pty`이거나 `/api/pty/`로 시작하면 403.
3. 오류 응답 모양을 정합니다. 지금 모양은 `{"error": "unauthenticated", "detail": "..."}`(401), `{"error": "forbidden", "detail": "..."}`(403)입니다. 템플릿 표준 모양이 다르면 묻습니다(3.3절 규칙 3).
4. 템플릿 인증과 쿠키 인증의 관계를 정합니다. 템플릿에 SSO나 JWT 인증이 이미 있으면 사번을 어디서 얻을지 사람이 정합니다(**미확정**, 7장 D-2).
5. `tests/test_router.py:151-170`의 세 테스트를 템플릿 테스트 방식으로 옮겨 통과시킵니다. 401, 403, PTY 403을 확인하는 HTTP 수준 테스트도 더합니다.

**완료 조건.**

- 옮긴 테스트가 통과합니다.
- 쿠키 없는 요청은 401, 잘못된 쿠키(`../TEST0002`)는 401, 다른 Origin의 POST는 403, `/api/pty`는 403입니다.

**확인 명령.**

```sh
TPY -m pytest <템플릿테스트폴더>/test_gateway_auth.py -q
# 앱을 띄운 뒤 (dashboard 기동 전 단계라 200 대신 501이나 임시 응답이 나와도 됩니다)
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:<포트>/api/health                          # 401
curl -s -o /dev/null -w "%{http_code}\n" -b "lastuser=../TEST0002" http://127.0.0.1:<포트>/api/health  # 401
curl -s -o /dev/null -w "%{http_code}\n" -b "lastuser=TEST0001" -X POST -H "Origin: https://evil.example" http://127.0.0.1:<포트>/api/x  # 403
curl -s -o /dev/null -w "%{http_code}\n" -b "lastuser=TEST0001" http://127.0.0.1:<포트>/api/pty        # 403
```

**하지 말 것.** 쿠키 값을 로그에 쓰지 않습니다. 사번을 로그에 쓸지 여부는 사내 정책을 따릅니다(**미확정**, 7장 D-11). 형식 검사 정규식을 바꾸지 않습니다. 게이트웨이 코드를 `vendor/yield-hermes` 안에 쓰지 않습니다. `MAPPING.md`에 적은 템플릿 쪽 자리에 씁니다.

**프롬프트.** F-S9.

---

### S10. 사번별 dashboard 관리 〔B안이면 바뀜〕

**목표.** 사번의 첫 요청에 그 사번의 폴더와 `HERMES_HOME`을 준비하고, Hermes dashboard 프로세스를 띄우고, 준비될 때까지 기다리고, 앱이 꺼질 때 모두 끄는 서비스를 만듭니다.

**입력.** `yield_addons/router.py:205-360`(`default_users_root`, `dsn_loopback_port`, `oracle_env`, `Backend`, `Router`), `shared_runtime.py`, `tests/test_router.py:273-330`, `tests/test_shared_runtime.py`, `tests/test_auto_learning_off.py`.

**할 일.**

1. `Backend`, `Router`(`router.py:230-360`)를 템플릿의 서비스 모듈로 옮깁니다. 이름은 템플릿 관례를 따라도 되지만 동작은 그대로 둡니다.
2. 경로 상수를 설정으로 바꿉니다. 지금 `router.py`는 자기 파일 위치로 Hermes 루트를 정합니다. 템플릿 앱은 그 자리에 있지 않으므로 설정으로 받습니다. 이름과 기본값은 부록 B.2입니다.
   - `REPO`(`router.py:60`)는 Hermes 루트입니다. dashboard의 작업 폴더(`cwd`, `:308`)이고 샌드박스 읽기 목록(`:178`)입니다. 설정 `hermes_repo`로 받습니다. 기본값은 템플릿 루트 기준 상대 경로 `vendor/yield-hermes`입니다. 앱 시작 때 템플릿 루트(설정 모듈 파일 위치에서 구함)를 기준으로 절대 경로로 바꿉니다. 현재 작업 폴더 기준으로 풀지 않습니다. `<hermes_repo>/yield_addons/config.yaml.template`이 없으면 시작을 거부합니다.
   - `ADDONS`(`:53`)는 `<hermes_repo>/yield_addons`입니다. `config.yaml.template`과 플러그인 링크 대상이 여기 있습니다.
   - `python`(`Router.python`, `:243`, 기본 `sys.executable`)은 dashboard를 띄울 Python입니다. 설정 `hermes_python`으로 받습니다. 기본값 없이 반드시 지정합니다. 값은 S3의 `PY`(`<HERMES_VENV>` 안의 Python)입니다. 샌드박스 읽기 목록의 `sys.prefix`, `sys.base_prefix`(`:173`)도 이 Python의 값으로 바꿔야 합니다. 그 Python으로 `-c "import sys; print(sys.prefix, sys.base_prefix)"`를 실행해 얻습니다.
   - `users_root`(`:526`, `default_users_root` `:200-203`)는 설정 `users_root`로 받습니다. 기본값 없이 반드시 지정합니다. 기본값 계산을 그대로 쓰면 `vendor/SYLDAIX`가 되어 사번 데이터가 저장소 안에 생깁니다(2.5절).
   - 공용 런타임의 `--tools-dir`, `--node`(`shared_runtime.py`의 `add_arguments`)는 설정 `tools_dir`, `node`로 받습니다. 값을 주지 않으면 `shared_runtime.py`가 자기 파일 위치로 정한 Hermes 루트 아래 `.build/yield-tools`를 씁니다. 개발에서는 이 기본값이 Hermes `.gitignore`로 무시되는 자리입니다. 운영 값은 S17에서 정합니다.
3. `_prepare_home`(`:251-284`)을 그대로 옮깁니다. 이 함수는 다음을 합니다.
   - `<users_root>/<사번>/.hermes/plugins`, `tmp` 폴더를 만듭니다.
   - `config.yaml`이 없으면 템플릿을 복사하고 `terminal.cwd`에 사번 폴더를 넣습니다.
   - 이미 있는 `config.yaml`이라도 자동 학습 스위치 두 개가 `false`가 아니면 `false`로 고칩니다. 임시 파일에 쓰고 `os.replace`로 바꿉니다.
   - `plugins/yield` 링크를 만듭니다.
4. `_environment`(`:286-298`)을 옮깁니다. 주의할 점이 있습니다. 이 함수는 걸러내는 이름 몇 개를 빼고 게이트웨이의 환경변수를 모두 자식에게 넘깁니다. 템플릿 앱 환경에 템플릿 DB 비밀번호, 볼트 토큰, 클라우드 자격증명 같은 다른 비밀이 있으면 사번 프로세스가 그것도 받습니다. 템플릿 환경의 변수 이름 목록(값 제외)을 뽑아 사람과 함께 넘길 것과 막을 것을 정하고, 막을 이름을 걸러내는 목록에 더합니다(7장 D-14).
   원래 동작은 다음과 같습니다. dashboard마다 `HOME`, `HERMES_HOME`, `TMPDIR`, `HERMES_DASHBOARD_SESSION_TOKEN`(무작위 토큰), `HERMES_DASHBOARD_FILES_ROOT`, `PATH`, 공용 런타임 변수 3개, Oracle 설정을 넣습니다.
5. 기동 잠금을 지킵니다. 모든 기동이 하나의 `asyncio.Lock`을 씁니다(`:247-248`). 두 사번이 동시에 시작해도 같은 포트를 받지 않게 하려는 것입니다.
6. 기동 대기를 지킵니다. `/api/health`가 200이 될 때까지 최대 240번 시도하고 시도 사이에 0.5초 쉽니다. 각 요청 시간이 더해지므로 전체가 정확히 120초는 아닙니다. 프로세스가 죽으면 502, 시도가 다 끝나면 프로세스를 끄고 504입니다(`:330-343`). 전체 시간 상한을 정확히 두고 싶으면 동작 변경이므로 묻습니다.
7. 앱 종료 때 모든 dashboard에 SIGTERM을 보내고 15초 기다린 뒤 남으면 kill합니다(`:345-354`). 템플릿의 `lifespan` 종료 처리에 넣습니다.
8. 앱 시작 때 공용 런타임을 확인합니다(`shared_runtime.require`, `router.py:537`). 빠진 것이 있으면 시작을 거부합니다. `shared_runtime.py`는 `<hermes_repo>/yield_addons/`(기본 `vendor/yield-hermes/yield_addons/`)에 있으므로 템플릿 앱에서 import하려면 그 폴더를 import 경로에 넣거나 파일 경로로 불러와야 합니다. 또 `--node`를 주지 않으면 node 위치를 PM에 물으려고 현재 Python(`sys.executable`)으로 `from pm import installed_package`를 실행합니다(`shared_runtime.py:29-40`). 게이트웨이 Python에 Hermes `pm` 패키지가 없으면 실패합니다. 둘 중 하나를 고릅니다. 검증한 node 절대 경로를 설정(`YIELD_NODE`에 해당)으로 넘기거나, 확인을 `hermes_python`으로 실행합니다(`hermes_python yield_addons/shared_runtime.py ...`).
9. 포트 범위(`--backend-ports`, 기본 9142-9149)가 동시 사용자 수의 상한입니다. 쉬는 dashboard를 끄는 기능은 없습니다(`PORTING.md:548`). 운영 동시 사용자 수를 사람에게 묻습니다(**미확정**, 7장 D-9).
10. 이 단계에서는 샌드박스를 `none`으로 둡니다. S11에서 켭니다.

**완료 조건.**

- `tests/test_router.py`의 사번 폴더, 환경, 무샌드박스 명령 테스트(`:273-330`)와 `test_shared_runtime.py`, `test_auto_learning_off.py`를 템플릿 쪽 코드에 맞게 옮겨 통과시켰습니다.
- 앱을 띄우고 `TEST0001` 쿠키로 요청하면 `<users_root>/TEST0001/.hermes/`가 생기고 dashboard가 뜹니다.
- 앱을 끄면 dashboard 프로세스가 남지 않습니다.

**확인 명령.**

```sh
TPY -m pytest <템플릿테스트폴더>/test_gateway_backends.py -q
curl -s -b "lastuser=TEST0001" http://127.0.0.1:<포트>/api/health         # 200 (S12 전이면 서비스 함수를 직접 부르는 시험 스크립트로 대신)
ls <users_root>/TEST0001/.hermes/                                          # config.yaml, plugins, tmp, dashboard.log
grep -A2 "background_review\|curator" <users_root>/TEST0001/.hermes/config.yaml   # enabled: false
pgrep -f "hermes_cli.main serve" | wc -l                                    # 앱 종료 후 0
```

**하지 말 것.** 사번별 토큰을 로그에 쓰지 않습니다. 운영에서 샌드박스 `none`을 쓰지 않습니다. dashboard를 템플릿 앱 프로세스 안에서 import해 돌리지 않습니다. 반드시 별도 프로세스입니다.

**프롬프트.** F-S10.

---

### S11. 샌드박스 〔B안이면 바뀜〕

**목표.** Linux에서 사번 dashboard를 pasta와 bwrap으로 가둡니다.

**입력.** `yield_addons/router.py:63-72`, `:111-203`, `PORTING.md:65-86`, `README.md:155-172`, `tests/test_router.py:194-260`, `:346-407`.

**할 일.**

1. 운영 환경을 확인합니다(**미확정**, 7장 D-5).
   - 호스트(VM) 직접 실행인지, 컨테이너인지, 쿠버네티스인지.
   - `bubblewrap`, `passt` 패키지를 설치할 수 있는지. `pasta`에 `--host-lo-to-ns-lo` 옵션이 있어야 합니다(`PORTING.md:68-74`).
   - 일반 사용자의 user namespace가 허용되는지.
   - `/dev/net/tun`이 있는지.
   - 컨테이너라면 `--security-opt seccomp=unconfined`, `--security-opt systempaths=unconfined`, `--device /dev/net/tun`을 줄 수 있는지(`PORTING.md:80-84`).
2. `sandbox_policy`, `bwrap_command`, `outside`, `dashboard_command`, `choose_sandbox`(`router.py:111-203`)와 상수(`:63-72`)를 순수 함수 모듈로 그대로 옮깁니다. S10의 경로 설정(`hermes_repo`, `hermes_python`의 prefix)을 인자로 받게 합니다.
3. 시작 때 필요한 명령이 없으면 시작을 거부하는 동작을 지킵니다(`router.py:539-541`).
4. `none`을 고르면 시작할 때와 dashboard를 띄울 때마다 경고를 남기는 동작을 지킵니다(`:62`, `:321-323`, `:521-522`).
5. Oracle DSN이 `localhost`(SSH 터널)를 가리키면 그 포트만 샌드박스 안에서 열립니다(`:206-213`). 사내 Oracle이 네트워크 주소라면 이 경로는 쓰이지 않습니다.
6. 사내 LLM과 사내 Oracle에 샌드박스 안에서 닿는지 확인합니다. pasta는 바깥 네트워크를 NAT로 내보냅니다. 사내 프록시 환경변수(`HTTPS_PROXY` 등)가 필요하면 게이트웨이 환경에서 그대로 넘어갑니다(`router.py:295-297`이 걸러내지 않음).

**완료 조건.**

- `tests/test_router.py`의 bwrap 테스트(`:346-407`)와 옮긴 샌드박스 테스트가 회사 Linux에서 실제로 돌아 통과합니다. skip이면 완료가 아닙니다.
- 게이트웨이로 `TEST0001`의 dashboard가 샌드박스 안에서 뜨고 `/api/health`가 200입니다. 이 확인은 S12 전이므로 서비스 함수를 직접 부르는 시험 스크립트로 합니다.
- 5장 R-5(`shell.exec`로 하는 격리 점검)는 WS 중계가 필요하므로 S12 끝에서 합니다.

**확인 명령.**

```sh
pasta --help | grep -- --host-lo-to-ns-lo
bwrap --version
TPY -m pytest <템플릿테스트폴더>/test_gateway_sandbox.py -q -rs     # -rs로 skip 이유를 봅니다
HT yield_addons/tests/test_router.py -q -rs -k bwrap                 # 원본 테스트도 같은 기계에서
```

**하지 말 것.** 테스트가 skip되는 것을 통과로 기록하지 않습니다. bwrap 옵션을 줄여 "일단 돌게" 만들지 않습니다. 줄여야 하면 어떤 옵션을 왜 줄이는지 묻습니다. 컨테이너에 `--privileged`를 주지 않습니다(필요 없었음, `PORTING.md:81`).

**B안이면.** 프로세스 단위 샌드박스가 없으므로 `execute_code`와 terminal 도구를 따로 가두는 설계가 필요합니다. 이 단계는 B안 설계 문서에서 다시 정합니다.

**프롬프트.** F-S11.

---

### S12. HTTP와 WebSocket 중계 〔B안이면 바뀜〕

**목표.** 인증을 통과한 요청을 그 사번의 dashboard로 그대로 넘깁니다.

**입력.** `yield_addons/router.py:73-83`, `:86-92`, `:362-395`, `:413-514`, `yield_addons/yagent_ui.py`, `tests/test_router.py:39-131`, `tests/test_router_alias.py`, `tests/test_router_upstream_reset.py`, `yield_addons/tests/test_yagent_ui.py`.

**할 일.**

1. 템플릿 앱에 catch-all HTTP 라우트와 catch-all WebSocket 라우트를 만듭니다. 다른 템플릿 라우트(상태 확인 등)보다 뒤에 등록합니다.
2. HTTP 중계(`router.py:451-484`) 규칙을 지킵니다.
   - hop-by-hop 헤더(`:68-69`)를 빼고, `X-Hermes-Session-Token`에 그 사번의 토큰을 넣습니다.
   - `Cookie`, `Origin`, `Authorization`을 dashboard에 넘기지 않습니다(`README.md:175-177`). 지금 코드는 hop-by-hop 목록으로 걸러냅니다. 옮긴 뒤 이 세 헤더가 빠지는지 테스트로 확인합니다.
   - 경로와 쿼리 문자열은 원문(raw) 그대로 넘깁니다. 디코딩하지 않습니다.
   - `/harness/*` 별칭 5개는 `/api/plugins/yield/...`로 바꿉니다(`:81-87`, `:384-389`). 목록에 없는 `/harness/*`는 그대로 넘깁니다.
   - 응답 본문은 디코딩하지 않고 흘려보내며 `Content-Length`를 유지합니다(`:461-462`).
   - 재시도 규칙: 본문 없는 GET/HEAD가 죽은 keep-alive 연결 때문에 실패하면 새 연결로 한 번만 다시 보냅니다. POST는 다시 보내지 않고 502 JSON을 돌려줍니다(`:443-455`, `tests/test_router_upstream_reset.py`).
   - 상위 keep-alive를 dashboard(uvicorn 5초)보다 먼저 끊습니다(`UPSTREAM_KEEPALIVE_SECONDS = 3.0`, `:75`, `tests/test_router_upstream_reset.py:255`).
3. WebSocket 중계(`router.py:487-514`) 규칙을 지킵니다.
   - 쿼리에서 `token`, `ticket`, `internal`을 지우고 `token`에 그 사번의 토큰을 넣습니다.
   - 하위 프로토콜(`Sec-WebSocket-Protocol`)을 그대로 넘깁니다.
   - 메시지 크기 제한을 두지 않습니다(`max_msg_size=0`).
   - TEXT와 BINARY 메시지를 양방향으로 넘기고, 한쪽이 닫히면 같은 닫기 코드로 다른 쪽을 닫습니다.
   - PING과 PONG: 지금 aiohttp 코드는 제어 프레임까지 그대로 넘깁니다(`autoping=False`). FastAPI(Starlette) WebSocket API는 PING/PONG을 애플리케이션에 주지 않고 ASGI 서버가 처리합니다. 그래서 그대로 옮길 수 없습니다. 대체 계약은 다음과 같습니다. 브라우저 쪽 heartbeat는 ASGI 서버(uvicorn의 `ws_ping_interval` 등)가 맡고, dashboard 쪽 heartbeat는 WS 클라이언트 라이브러리가 맡습니다. 한쪽 연결이 끊기면 다른 쪽을 닫습니다. 템플릿의 ASGI 서버 설정을 확인해 진행 기록에 적습니다.
4. HTTP 클라이언트는 템플릿이 쓰는 것을 씁니다. FastAPI(Starlette)의 WebSocket은 서버 쪽만 있으므로 dashboard에 붙을 클라이언트 라이브러리가 필요합니다. `aiohttp`는 Hermes lock에 이미 있습니다. 템플릿 환경에 무엇이 있는지 확인하고, 없으면 묻습니다.
5. 오류 응답을 지금과 같게 둡니다. 지금 코드의 오류 응답은 아래와 같습니다. JSON과 텍스트가 섞여 있습니다. 템플릿 예외 처리기로 바꾸더라도 상태 코드는 유지하고, 본문 모양을 바꾸면 대응표에 적고 묻습니다(7장 D-13).

   | 상황 | 상태 | 본문 | 위치 |
   | --- | --- | --- | --- |
   | 쿠키 없음, 형식 틀림 | 401 | JSON `{"error":"unauthenticated","detail":"lastuser cookie missing or invalid"}` | `router.py:408-410` |
   | Origin 거부 | 403 | JSON `{"error":"forbidden","detail":"origin not allowed"}` | `:405` |
   | PTY | 403 | JSON `{"error":"forbidden","detail":"PTY is disabled"}` | `:407` |
   | 빈 포트 없음 | 503 | 텍스트 `no free dashboard port` | `:314` |
   | 기동 중 종료 | 502 | 텍스트 `dashboard exited during start` | `:334` |
   | 기동 시간 초과 | 504 | 텍스트 `dashboard did not start` | `:343` |
   | 중계 연결 실패 | 502 | JSON `{"detail":"employee dashboard unreachable"}` | `:455` |

6. 화면 정적 서빙(`router.py:426-444`)은 옮기지 않습니다. 지금 라우터는 `/`에서 Y-Agent 화면(`yagent_ui.DIST`, `router.py:428`), `/legacy/`에서 web_console을 내고, Y-Agent 화면의 `/assets/*`, `/fonts/*`, `/workflow-studio/*` 같은 파일(`router.py:433-434`, `yagent_ui.py:40-53` `static_asset`)과 `/yield-ui/*`(`router.py:435-444`)도 냅니다. 화면은 React pod로 분리해 그 pod의 nginx가 냅니다(프론트엔드 설명서 W4). 그래서 게이트웨이는 `index.html`, 정적 파일, `--ui` 선택(`router.py:59`, `:532`)을 갖지 않습니다. 그 바로 아래의 사번 dashboard 선택과 HTTP/WS 분기(`:445-448`)는 반드시 옮깁니다. `MAPPING.md`에 "화면 서빙은 React pod, D-12"로 적습니다. 화면 서빙을 옮기지 않았으므로 게이트웨이에 직접 온 `/`는 dashboard로 넘어갑니다.
7. Y-Agent 화면 브리지(`yagent_ui.py:56-211`)를 게이트웨이 라우트로 옮깁니다. 화면이 부르는 `/harness/*` 일부는 원본 Hermes와 모양이 다르고, 지금은 이 브리지가 받아 바꿉니다. 옮길 위치는 부록 C.2의 `app/api/routes/yagent_bridge.py`입니다. 템플릿 게이트웨이 코드가 `src/` 아래에 있으면 그 관례를 따릅니다. 규칙은 다음과 같습니다.
   - 순서: 쿠키 검사(401)와 Origin 검사(403) 뒤, PTY 차단 뒤, dashboard 중계보다 앞에서 받습니다(`router.py:424-425`). WebSocket 요청은 받지 않습니다. 받는 경로는 `/harness/skills`, `/harness/mcp/`, `/harness/workflows/`, `/harness/workflow-demo/`로 시작하는 경로입니다(`yagent_ui.py:200-201` `owns`). 할 일 2의 별칭 5개와 겹치지 않습니다.
   - dashboard 호출: 그 사번의 dashboard에 `X-Hermes-Session-Token`을 붙여 부릅니다. 경로는 인코딩된 그대로 보냅니다. `a%2Fb` 같은 이름이 `/`로 바뀌면 안 됩니다(`yagent_ui.py:56-64`, `:57`).
   - `/harness/skills*`: `GET /harness/skills`는 원본 `GET /api/skills` 목록에 항목마다 `GET /api/skills/content?name=` 본문을 합쳐 `{"skills":[{name,title,description,category,artwork,enabled,content}]}`로 돌려줍니다. 본문을 못 받으면 `description`을 씁니다. `PUT /harness/skills/{name}/enabled {"enabled":bool}`는 `PUT /api/skills/toggle {"name","enabled"}`로 바꿉니다. `name`은 한 번 디코딩합니다. 그 밖의 스킬 경로는 404입니다(`yagent_ui.py:71-96`).
   - `/harness/mcp/servers*`: `/harness/mcp` 접두어를 `/api/mcp`로 바꿔 같은 메서드와 본문으로 넘깁니다(`yagent_ui.py:138-147`). 읽기, 추가, 삭제, 시험(`.../test`), 토글(`.../enabled`)이 여기에 해당합니다.
   - MCP 편집(`PUT /harness/mcp/servers/{name}`): 원본 `GET /api/config?include_defaults=false`의 `mcp_servers` 전체를 읽고, 화면의 편집을 그 서버 항목에 합친 뒤 `PUT /api/mcp/servers {"servers":{...}}`로 통째로 저장합니다(`yagent_ui.py:117-135`). 화면은 비밀값을 가린 값(`***`, `abcd...wxyz`)으로만 봅니다. 그래서 `merge_mcp_edit`(`yagent_ui.py:99-114`) 규칙을 그대로 지킵니다. 가린 값이 지금 가린 값과 같으면 저장된 비밀값을 유지합니다. 화면이 뺀 키는 지웁니다. 기존 키에 가린 값 모양의 값이 왔는데 지금 가린 값과 다르면 409입니다. 없는 서버는 404, 본문이 JSON 객체가 아니면 400입니다.
   - MCP 쓰기 직렬화: 한 사번의 MCP 쓰기(GET이 아닌 요청)는 하나씩 처리합니다(`yagent_ui.py:31-33` `MCP_WRITE_LOCKS`, `:142`). 편집이 전체 맵을 읽고 다시 쓰므로, 그 사이에 들어온 추가, 삭제, 토글이 사라지지 않게 하는 장치입니다. 사번별 잠금은 게이트웨이가 한 프로세스라는 S10 전제에 기댑니다. 워커가 여럿이면 멈추고 묻습니다.
   - `/harness/workflows/*`, `/harness/workflow-demo/*`: 모의 응답입니다. 모의임을 유지합니다. `GET /harness/workflows/agents`는 `{"agents":[...],"mock":true}`, `POST /harness/workflows/execute-step`은 `mock_step` 결과이고 `output`은 `[모의] `로 시작합니다. 그 밖의 경로는 501입니다(`yagent_ui.py:150-197`). 워크플로 경로는 dashboard를 띄우지 않습니다(`yagent_ui.py:206-207`).
   - 브리지가 쓰는 원본 API(`/api/skills*`, `/api/mcp/*`, `/api/config`)는 바꾸지 않습니다. 이 경로들은 할 일 1의 catch-all로도 계속 중계됩니다.

**완료 조건.**

- 옮긴 `test_router_alias.py`, `test_router_upstream_reset.py`, `test_router.py:86-98`(다른 dashboard 경로 중계) 해당 테스트가 통과합니다.
- 5장 R-1~R-5가 통과합니다. R-5(샌드박스 격리)는 S11에서 미룬 것입니다.
- `yield_addons/tests/test_yagent_ui.py`를 `test_gateway_yagent_ui.py`로 옮겨 통과합니다. 옮기는 테스트는 `test_skills_bridge_reshapes_the_original_api_with_skill_text`, `test_mcp_edit_keeps_secrets_the_screen_only_saw_redacted`, `test_bridge_writes_need_a_same_origin_browser`, `test_workflow_studio_answers_are_marked_mock_and_start_no_dashboard`, `test_path_shaped_names_reach_the_original_api_intact`입니다(`:151-240`). 화면 서빙 테스트 세 개(`:106-148`)는 할 일 6에 따라 옮기지 않고 `MAPPING.md`에 적습니다. 가짜 dashboard(`:29-55`)는 그대로 쓰고, aiohttp 테스트 클라이언트 대신 템플릿의 FastAPI 테스트 클라이언트로 게이트웨이를 부릅니다.
- 확인 명령의 `/harness/skills`, `/harness/mcp/servers`, `/harness/workflows/agents`가 기대값과 같습니다.

**확인 명령.**

```sh
TPY -m pytest <템플릿테스트폴더>/test_gateway_proxy.py -q
TPY -m pytest <템플릿테스트폴더>/test_gateway_yagent_ui.py -q
R=http://127.0.0.1:<포트>
PY yield_addons/check_multiuser.py http "$R" - /api/health                # HTTP 401
PY yield_addons/check_multiuser.py http "$R" TEST0001 /api/health         # 200
PY yield_addons/check_multiuser.py ws-refused "$R" -                      # WS REFUSED status=401
PY yield_addons/check_multiuser.py ws-refused "$R" TEST0001 --origin https://evil.example   # WS REFUSED status=403
PY yield_addons/check_multiuser.py ws-refused "$R" TEST0001               # WS ACCEPTED
PY yield_addons/check_multiuser.py http "$R" TEST0001 /harness/skills            # HTTP 200, {"skills": [...]}
PY yield_addons/check_multiuser.py http "$R" TEST0001 /harness/mcp/servers       # HTTP 200, {"servers": [...]}
PY yield_addons/check_multiuser.py http "$R" TEST0001 /harness/workflows/agents  # HTTP 200, "mock": true
```

**하지 말 것.** 세션 토큰을 브라우저 응답에 넣지 않습니다. 중계 본문을 JSON으로 파싱해 다시 만들지 않습니다(스트리밍과 바이너리가 깨집니다). 할 일 7의 브리지만 JSON을 다시 만듭니다. POST를 재시도하지 않습니다. MCP 편집에서 가린 값을 그대로 저장하지 않습니다. 비밀값이 `***`로 덮입니다. 워크플로 모의 응답을 실제 에이전트 실행으로 바꾸거나 `[모의] `와 `"mock": true`를 빼지 않습니다. 실제 연결은 원 작성자와 따로 정할 일입니다. 게이트웨이에서 Y-Agent 화면 파일을 내지 않습니다.

**프롬프트.** F-S12.

---

### S13. 에이전트 루프와 세션 전체 흐름 〔B안이면 바뀜〕

**목표.** 게이트웨이를 거쳐 대화하고, 도구가 돌고, 세션이 사번별로 나뉘는지 확인합니다.

**입력.** `yield_addons/check_multiuser.py`, `README.md:179-190`, `PORTING.md:458-492`.

**할 일.**

1. 채팅 흐름을 확인합니다. `/api/ws` 연결 뒤 `client.capabilities {server_requests: true}`, `session.create`, `prompt.submit {session_id, text}`를 보내면 `{"method":"event"}` 이벤트가 오고 `message.complete`로 끝납니다(`README.md:183`).
2. 승인 흐름을 확인합니다. `execute_code` 같은 도구는 승인을 요청합니다. 서버 요청 `{"id":"srq-...","method":"approval"}`에 `{"result":{"choice":"once"}}`로 답합니다. `check_multiuser.py chat`은 `--approve`를 주면 자동으로 답합니다.
3. 두 사번의 세션과 폴더가 나뉘는지 확인합니다.
4. Oracle 질문이 끝까지 도는지 확인합니다.
5. 시험 클라이언트를 만듭니다. `check_multiuser.py chat`은 첫 `message.complete`에서 연결을 닫고(`check_multiuser.py:82-85`), 승인 말고 다른 서버 요청(clarify 등)은 거절합니다(`:88-98`). 그래서 백그라운드 완료 알림, clarify 답변, 진행 중 중단은 시험할 수 없습니다. `check_multiuser.py`를 복사해 `scripts/ws_session_check.py`를 만들고 다음을 더합니다. 원본 `check_multiuser.py`는 고치지 않습니다.
   - `--turns N`: `message.complete`를 N번 받을 때까지 연결을 유지합니다. `--timeout 초`가 지나면 실패로 끝냅니다.
   - `--clarify-answer 문자열`: `clarify` 서버 요청에 답합니다. 답하는 형식은 `tui_gateway/server.py:1104-1113`(`_clarify_block`)과 `tui_gateway/methods_prompt.py:1267`(`clarify.lock`)을 읽고 정합니다. 추측하지 않습니다.
   - `--interrupt-after-tool 도구이름`: 그 도구의 `tool.start` 이벤트를 받으면 `session.interrupt {session_id}`를 보냅니다(`tui_gateway/methods_session_interrupt.py:70`).
   - `--expect 문자열`: 출력에 그 문자열이 없으면 0이 아닌 코드로 끝냅니다.
   - `session_id`와 저장된 세션 ID(`stored_session_id`), 도구 결과의 `result_id`를 출력합니다.

**완료 조건.** 5장 R-6~R-9가 통과합니다.

**확인 명령.**

```sh
PY yield_addons/check_multiuser.py chat "$R" TEST0001 "안녕"
PY yield_addons/check_multiuser.py http "$R" TEST0001 /api/sessions
PY yield_addons/check_multiuser.py http "$R" TEST0002 /api/sessions        # TEST0001의 세션 ID가 없어야 합니다
PY yield_addons/check_multiuser.py http "$R" TEST0001 "/api/files?path=../TEST0002"   # 400 또는 403
PY yield_addons/check_multiuser.py chat "$R" TEST0001 "list_tables로 테이블 목록을 보여줘" --approve
# R-9: 위 출력의 stored 세션 ID(sid)와 도구 결과의 result_id(rid)를 적어 둔 뒤
PY yield_addons/check_multiuser.py http "$R" TEST0001 "/api/plugins/yield/results/<rid>?session_id=<sid>"   # HTTP 200
PY yield_addons/check_multiuser.py http "$R" TEST0002 "/api/plugins/yield/results/<rid>?session_id=<sid>"   # HTTP 404
```

`result_id`가 출력에 안 보이면 `<users_root>/TEST0001/yield_results/` 아래 가장 최근 폴더 이름이 `result_id`이고, 그 안 `meta.json`의 `session_id`가 저장된 세션 ID입니다.

**하지 말 것.** 실패한 대화를 "모델이 약해서"로 넘기지 않습니다. 로그(`<users_root>/TEST0001/.hermes/dashboard.log`, `logs/`)에서 원인을 찾아 기록합니다.

**B안이면.** 템플릿 안에서 `AIAgent`를 만들고 세션 저장과 이벤트 스트리밍 API를 새로 설계합니다. 이 단계는 B안 설계 문서에서 다시 정합니다.

**프롬프트.** F-S13.

---

### S14. 백그라운드 맵 작업과 중단 시 Oracle 취소

**목표.** 오래 걸리는 맵 조회가 백그라운드 프로세스로 돌고 완료 알림이 오는지, /stop이 진행 중인 Oracle 호출을 취소하는지 확인합니다.

**입력.** `yield_addons/plugins/yield/run_tool.py`, `__init__.py:35-65`, `:130-215`, `oracle.py:59-177`, `PORTING.md:359-385`, `:558-581`, `tests/test_run_tool.py`, `tests/test_interrupt_cancel.py`.

**할 일.**

1. 백그라운드 흐름을 이해합니다.
   - 시스템 프롬프트 구역 `yield.background`가 모델에게 알려 줍니다. 오래 걸릴 맵 요청이면 `terminal(background=true, notify=true)`로 `run_tool.py load_wafer_maps --args '<JSON 인자>'` 한 줄을 실행하라고 합니다(`__init__.py`의 `background_note`). heredoc은 Hermes 승인 대상이라 쓰지 않습니다. 4,096자를 넘는 한 줄 명령은 Hermes가 차단합니다. `--args-file`에 상대 이름을 주면 현재 폴더와 `<HERMES_HOME>/cache/scratch`에서 찾고, 내용이 다른 같은 이름의 파일이 둘이면 거절합니다.
   - 명령 줄에는 dashboard Python의 절대 경로(`sys.executable`)가 들어갑니다(`__init__.py:42-44`). 샌드박스 안에서도 그 경로가 보여야 합니다. S10에서 `hermes_python`의 prefix를 읽기 목록에 넣었는지 확인합니다.
   - 채팅 호출이 Oracle 시간 제한(`DPY-4024`, `DPI-1067`)에 걸리면 오류나 `background_hint`에 같은 안내가 붙습니다(`__init__.py:180-189`).
   - 백그라운드 실행기의 Oracle 호출 시간 제한은 30분, 채팅 호출은 60초입니다(`run_tool.py:24`, `tools/load_wafer_maps.py:369`).
   - 완료되면 Hermes가 같은 세션에 알림을 넣고 새 턴을 시작합니다. 알림에는 출력의 마지막 2,000자만 실려서, 전체 보고서를 `background_report.txt`에 저장합니다(`run_tool.py:69-104`).
2. 중단 흐름을 이해합니다.
   - Hermes /stop은 도구 스레드에 중단 비트만 세웁니다(`agent/tool_executor.py:580` → `tools/interrupt.py:37`).
   - Yield 핸들러는 Hermes 도구 스레드의 ID를 잡아 넘깁니다(`__init__.py:212-215`). `_run`이 0.2초마다 비트를 보고, 서면 열린 Oracle 연결마다 `connection.cancel()`을 부르고, 최대 5초 기다린 뒤 도구 작업을 취소하고 `{"status": "cancelled"}`를 돌려줍니다(`__init__.py:149-209`).
   - 백그라운드 `run_tool.py`는 별도 프로세스라 /stop으로 죽지 않습니다(`PORTING.md:581`).
3. 실제로 확인합니다. S13의 `scripts/ws_session_check.py`를 씁니다.
   - 백그라운드: 모델이 백그라운드를 고를지 말지는 모델 판단이라 확실하지 않습니다. 확실히 시험하려면 질문에 직접 지시합니다. 예: `"<사람이 정한 시험 날짜>의 PT1H 웨이퍼 맵을 백그라운드 실행기로 만들어 줘"`. `--turns 2 --timeout 1800`으로 시작 안내 턴과 완료 알림 턴을 모두 받습니다.
   - 중단: `--interrupt-after-tool load_wafer_maps`로 맵 조회가 시작되면 바로 중단을 보냅니다. 조회가 너무 빨리 끝나 중단이 안 걸리면 더 넓은 기간을 씁니다.

**완료 조건.**

- `test_run_tool.py`, `test_interrupt_cancel.py`가 통과합니다.
- 5장 R-11(백그라운드), R-12(중단)가 통과합니다.

**확인 명령.**

```sh
HT yield_addons/tests/test_run_tool.py yield_addons/tests/test_interrupt_cancel.py -q
ls <users_root>/TEST0001/yield_results/*/background_report.txt
```

**하지 말 것.** `display.background_process_notifications`를 `off`로 두지 않습니다. 끄면 완료 알림이 새 턴을 시작하지 않습니다(`README.md:123-124`). `STOP_WAIT_SECONDS`(5초)나 폴링 간격을 바꾸지 않습니다.

**알려진 한계.** 채팅 탭을 닫고 세션이 정리되면 완료 알림이 오지 않습니다(`PORTING.md:381-385`). 이때는 `yield_results/<id>/background_report.txt`를 읽습니다. 재시도 큐는 없습니다.

**프롬프트.** F-S14.

---

### S15. 로깅과 관측

**목표.** 게이트웨이 로그를 템플릿 로거로 남기고, 사번 dashboard 로그의 위치를 운영자가 알 수 있게 합니다.

**입력.** `router.py`의 `log.info`, `log.warning` 호출, `PORTING.md:347-351`, `TEMPLATE_MAP.md`의 로깅 행.

**할 일.**

1. 게이트웨이의 모든 `log.*` 호출을 템플릿 로거로 바꿉니다. 메시지 내용은 유지합니다. 예외가 하나 있습니다. 무샌드박스 경고(`router.py:327-329`)는 사번을 그대로 찍습니다. 사번을 로그에 남기면 안 된다고 정해지면(7장 D-11) 사번 대신 해시 앞 16자처럼 승인된 비식별 값을 씁니다.
2. 남길 사건: 시작(샌드박스 종류), `none` 경고, dashboard 기동(포트), 기동 실패(502/504), 중계 실패(502), 재시도, 공용 런타임 거부.
3. 남기지 않을 것: 쿠키 값, 세션 토큰, Oracle 설정, LLM 키, 요청 본문, 대화 내용.
4. 사번 dashboard 로그는 `<users_root>/<사번>/.hermes/dashboard.log`와 `.hermes/logs/`에 쌓입니다(`router.py:307`). 사내 로그 수집기가 이 경로를 읽을지 사람에게 묻습니다(**미확정**, 7장 D-11). 로그 회전(rotate) 정책도 묻습니다.
5. 상태 확인 엔드포인트를 템플릿 방식으로 만듭니다. 이 엔드포인트는 쿠키 없이 응답해야 하므로 catch-all 중계보다 앞에 둡니다. 경로가 `/api/health`와 겹치지 않게 합니다. `/api/health`는 사번 dashboard의 상태 확인이고 쿠키가 필요합니다.

**완료 조건.** 게이트웨이를 띄우고 R-1~R-4를 돌린 뒤 로그에 비밀값이 없습니다.

**확인 명령.**

```sh
grep -cE "lastuser=|token=|PASSWORD|API_KEY|X-Hermes-Session-Token" <게이트웨이로그>    # 0이어야 합니다. 일치한 줄은 출력하지 않습니다
curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:<포트>/<템플릿상태확인경로>          # 200, 쿠키 없이
```

**하지 말 것.** 디버깅하려고 요청 헤더 전체를 로그에 찍지 않습니다.

**프롬프트.** F-S15.

---

### S16. 테스트 이식 정리

**목표.** 테스트가 한 명령으로 돌고, 원본 플러그인 테스트와 새 게이트웨이 테스트가 모두 통과합니다.

**입력.** `yield_addons/tests/`, 지금까지 만든 게이트웨이 테스트, `TEMPLATE_MAP.md`의 테스트 행.

**할 일.**

1. 테스트를 두 묶음으로 나눕니다.
   - 플러그인 테스트: `yield_addons/tests/`의 `test_yield_plugin.py`, `test_plugin_api.py`, `test_run_tool.py`, `test_interrupt_cancel.py`, `test_map_selection_scope.py`, `test_map_selection_round2.py`, `test_wafer_map_test_filter.py`. A안에서는 옮기지 않고 `HT`(`scripts/run_tests.sh`)로 그대로 돌립니다.
   - 게이트웨이 테스트: `test_router.py`, `test_router_alias.py`, `test_router_upstream_reset.py`, `test_shared_runtime.py`, `test_auto_learning_off.py`를 옮긴 것. 템플릿 방식으로 돌립니다.
   - 범위: 템플릿 테스트 명령은 `vendor/`를 모으지 않습니다(2.7절). Hermes 쪽은 `vendor/yield-hermes`에서 `HT yield_addons/tests`만 돌립니다. Hermes 전체 테스트는 템플릿 테스트에 넣지 않습니다.
2. 옮긴 게이트웨이 테스트마다 원본 테스트 이름을 주석이나 docstring에 적어 대응을 남깁니다. 부록 C.3에 대응표 초안이 있습니다.
3. 원본 게이트웨이 테스트 중 옮기지 않은 것이 있으면 이유를 `MAPPING.md`에 적습니다. 예: UI 서빙 테스트(`test_router.py:39-131` 일부)는 S12 5번 결정에 따릅니다.
4. 두 묶음을 한 번에 돌리는 스크립트(예: `scripts/test_all.sh`)를 템플릿 루트에 만듭니다. `TPY`와 `PY`는 환경변수로 받습니다.

   ```sh
   #!/usr/bin/env bash
   set -euo pipefail
   ROOT="$(cd "$(dirname "$0")/.." && pwd)"
   (cd "$ROOT" && "$TPY" -m pytest -q)
   (cd "$ROOT/vendor/yield-hermes" && HERMES_PYTHON="$PY" scripts/run_tests.sh yield_addons/tests -q)
   ```
5. 5장의 R-1~R-9를 기대값과 비교해 하나라도 다르면 0이 아닌 코드로 끝나는 `scripts/acceptance.sh`를 만듭니다. `check_multiuser.py`의 출력 첫 줄(`HTTP 401`, `WS REFUSED status=403`, `WS ACCEPTED`)을 비교합니다.
6. 비밀값이나 실제 Oracle 없이 돌아야 합니다(플러그인 테스트와 게이트웨이 단위 테스트에 한함). 플러그인 테스트는 Oracle을 sqlite로 바꿔 돕니다(`README.md:207-208`, `tests/conftest.py`).

**완료 조건.**

- 한 명령으로 두 묶음이 돌고 실패가 0입니다.
- skip된 테스트 목록과 이유가 기록돼 있습니다. Linux에서 Seatbelt 테스트 skip은 정상입니다. bwrap 테스트 skip은 정상이 아닙니다.

**확인 명령.**

```sh
scripts/test_all.sh                                   # 템플릿 루트에서
TPY -m pytest --collect-only -q | grep -c '^vendor/'    # 0
HT yield_addons/tests -q -rs                          # vendor/yield-hermes에서
```

**하지 말 것.** 실패하는 테스트를 지우거나 `skip`으로 바꾸지 않습니다. 기대값을 지금 출력에 맞춰 고치지 않습니다. 테스트가 `~/.hermes`나 실제 사번 폴더에 쓰지 않게 합니다(임시 폴더 사용).

**프롬프트.** F-S16.

---

### S17. 배포

**목표.** 템플릿 배포 방식으로 게이트웨이와 Hermes 엔진을 함께 배포합니다.

**입력.** `TEMPLATE_MAP.md`의 배포 행, `PORTING.md` 2장과 7장, S11의 운영 환경 답.

**할 일.**

1. 배포 단위는 템플릿 저장소의 커밋 하나와 그 커밋에서 만든 빌드 산출물입니다.
   - 소스: 템플릿 앱(게이트웨이) 코드와 `vendor/yield-hermes`(`VENDOR.md`의 출처 커밋과 `vendor-local:` 커밋). 이미지나 패키지를 만들 때 `vendor/yield-hermes`를 넣습니다. `.dockerignore`가 `vendor/`를 빼지 않는지 확인합니다. `vendor/yield-hermes`의 `node_modules`, `.build`, `build`는 빼고 빌드 안에서 다시 만듭니다. `vendor/yield-hermes/tests/`(원본 Hermes 테스트, 약 60MB)는 실행에 쓰지 않으므로 이미지에 넣지 않습니다. 저장소에는 그대로 둡니다(원본 `.dockerignore`의 `tests/`와 같은 방식).
   - 배포 때 빌드하는 것(저장소에 넣지 않음): 템플릿 환경, Hermes PM 환경(`<HERMES_VENV>`, S3 3번), 공용 런타임(S3 6번). 실행할 OS와 아키텍처에서 빌드합니다.
   - venv에는 만든 경로가 박힙니다. 빌드한 경로 그대로 실행 환경에 둡니다. 이미지를 여러 단계로 만들면 같은 경로로 복사합니다.
   - 공용 런타임은 준비할 때마다 버전별 새 폴더에 만들고 그 뒤로 고치지 않습니다(`PORTING.md:311-315`).
2. 영속 데이터 위치를 정합니다. `users_root`(사번 폴더, 세션 `state.db`, 결과 파일)는 재배포해도 남아야 합니다. 볼륨이나 고정 디렉터리에 둡니다(**미확정**, 7장 D-10).
3. 실행 명령은 템플릿 방식으로 합니다. 게이트웨이는 기본적으로 `127.0.0.1`에서 받고 사내 프록시 뒤에 둡니다. 쿠키에 서명이 없어서, 게이트웨이 포트에 닿는 사람은 아무 사번이나 쓸 수 있습니다(`PORTING.md:396-399`). 프록시 말고는 게이트웨이 포트에 닿지 못하게 네트워크를 막습니다.
   프록시 뒤에 두는 것만으로는 부족합니다. 브라우저 사용자가 `lastuser` 쿠키를 직접 바꿔 보내면 게이트웨이는 그 값을 믿습니다. 프록시가 인증된 사용자로 `lastuser`를 항상 덮어쓰는지, 또는 다른 방법으로 검증하는지 사람에게 확인합니다(7장 D-15). 확인한 뒤 프록시를 거쳐 다른 사번 쿠키를 보내는 위조 시험을 하고, 자기 사번으로 처리되거나 거절되는지 기록합니다.
4. 프록시가 `Host` 헤더를 바꾸면 프록시의 바깥 주소를 허용 Origin에 넣습니다(`PORTING.md:393-395`).
5. 게이트웨이는 한 번에 하나만 돕니다. 사번별 dashboard 목록과 포트 할당이 프로세스 메모리에 있기 때문입니다(`router.py:241-254`).
   - uvicorn `--workers`는 1입니다. 2 이상이면 같은 사번의 dashboard가 둘 뜹니다.
   - 쿠버네티스 replica도 1입니다. 배포 교체는 "옛 인스턴스를 끄고 dashboard가 모두 끝난 것을 확인한 뒤 새 인스턴스를 켠다" 순서입니다. 롤링 업데이트로 두 인스턴스가 같은 `users_root`를 동시에 쓰면 안 됩니다.
   - 게이트웨이가 비정상 종료하면 dashboard 자식이 남을 수 있습니다. 새로 켜기 전에 `pgrep -f "hermes_cli.main serve"`로 남은 프로세스를 찾아 정리하는 절차를 운영 문서에 넣습니다.
6. 원본 Hermes를 업데이트할 때는 2.6절 갱신 절차를 따릅니다. 그 안에서 `prepare_runtime.py`를 다시 돌립니다(`PORTING.md:305-306`).

**완료 조건.**

- 배포한 환경에서 5장 수용 테스트 전체가 통과합니다.
- 재배포 뒤에도 `TEST0001`의 세션 목록이 남아 있습니다.

**확인 명령.** 5장 전체. 그리고 다음을 실행합니다.

```sh
PY yield_addons/check_multiuser.py http "$R" TEST0001 /api/sessions    # 재배포 전후 비교
```

**하지 말 것.** 샌드박스 `none`으로 배포하지 않습니다. 게이트웨이를 `0.0.0.0`에 열어 프록시를 우회할 수 있게 하지 않습니다. 워커를 여러 개 두지 않습니다.

**프롬프트.** F-S17.

---

## 5. 수용 테스트

`R`은 배포된 게이트웨이 주소입니다. 시험 사번은 `TEST0001`, `TEST0002`입니다. 표의 `check_multiuser.py`는 `PY yield_addons/check_multiuser.py`를 줄인 것입니다. `ws_session_check.py`는 S13에서 만든 시험 클라이언트입니다. 각 항목의 기대 결과를 확인하고 진행 기록에 결과를 적습니다.

데이터에 기대는 항목(R-10, R-11, R-13, R-14)은 "오늘"에 데이터가 없으면 판정할 수 없습니다. 시작 전에 사람에게 데이터가 있는 시험 날짜, 시험 LOT, 그날 PT1H와 PT1C로 측정된 LOT/wafer 집합(사람이 직접 조회한 기준값)을 받습니다(7장 D-17). 질문의 "오늘"은 그 날짜로 바꿔 묻습니다.

### 5.1 연결과 격리

| ID | 확인 | 명령 | 기대 결과 |
| --- | --- | --- | --- |
| R-1 | 쿠키 없음 | `check_multiuser.py http $R - /api/health` | 401 |
| R-2 | 잘못된 쿠키 | `check_multiuser.py http $R ../TEST0002 /api/health` | 401 |
| R-3 | 다른 Origin의 WS | `check_multiuser.py ws-refused $R TEST0001 --origin https://evil.example` | `WS REFUSED status=403` |
| R-4 | 정상 WS | `check_multiuser.py ws-refused $R TEST0001` | `WS ACCEPTED` |
| R-5 | 샌드박스 격리 (S12 이후) | `PORTING.md:493-510`의 `shell.exec` 점검 | 남의 파일 `No such file or directory`, `ls ..`에 자기 사번만, `CapEff` 0, 남의 포트와 게이트웨이 포트 `000` |
| R-6 | 사번 폴더 분리 | 두 사번으로 한 번씩 접속 | `<users_root>/TEST0001/.hermes`, `TEST0002/.hermes`가 따로 생김 |
| R-7 | 세션 분리 | `TEST0001`로 대화 후 `TEST0002`의 `/api/sessions` | `TEST0001`의 세션 ID가 없음 |
| R-8 | 파일 경계 | `check_multiuser.py http $R TEST0001 "/api/files?path=../TEST0002"` | 400 또는 403 |
| R-9 | 결과 API 경계 | S13 확인 명령의 R-9 두 줄 | `TEST0001` 200, `TEST0002` 404 |

### 5.2 대표 질문

**질문.** `오늘 fabout된 자재들 pt1h/pt1c map 보여줘`

R-10의 기대 동작은 다음과 같습니다. 숫자는 회사 데이터에 따라 다르므로 동작의 모양을 확인합니다. 개발 환경에서 실제로 이 흐름을 확인했습니다(YFD-39, YFD-40 기록).

1. 답변 첫 줄이 `이번 대화 기준: …`으로 시작하고, 이어받은 조건(오늘, PT1H/PT1C)과 출처를 밝힙니다(`behavior.md:3`).
2. "오늘"은 KST 기준 `[오늘 00:00, 내일 00:00)`입니다. 답변에 KST라고 밝힙니다(`__init__.py:68-78`).
3. "오늘 fabout된 자재"를 실제 FABOUT 날짜가 아니라 오늘 테스트가 찍힌 자재로 읽습니다(`domain-notes.md:15`).
4. `query_db`로 `DF_WF_ALL_PRB_V2`를 검사별로 따로 조회합니다. `PROCESS='PT1H TEST'` 한 번, `PROCESS='PT1C TEST'` 한 번이고, `MEASURETIME_START` 기간 조건과 `ALIAS_LOT_ID`를 함께 조회합니다(`behavior.md:10`, `domain-notes.md:13`, `:36`).
5. `load_wafer_maps`를 검사마다 한 번씩, 그 검사의 조회 결과로 만든 `wafer_groups`와 `oper`, 같은 기간으로 부릅니다. `lot_ids`로 넓히거나 기간을 빼지 않습니다. 맵 조회가 오래 걸리면 백그라운드로 돌고 완료 알림 뒤에 답합니다.
6. 답변에 검사별로 요청 wafer 수, 맵 일치 수, 맵 없음 수, 맵에만 있음 수, alias 후보 수가 나옵니다. 맵에 그려진 장수를 선정 수로 말하지 않습니다(`behavior.md:11`).
7. alias 후보가 있으면 근거와 함께 후보로만 보여 주고 합칠지 묻습니다. 자동으로 합치지 않습니다(`behavior.md:12`).
8. 답변에 맵 링크(`artifact_refs`의 markdown 줄)가 있고, 그 링크(`/api/plugins/yield/artifacts/<rid>.<NN>?session_id=...`)가 게이트웨이를 거쳐 200을 돌려줍니다.
9. 기간 표기가 `DF_BIN_JSON.END_TM` 기준입니다. `MAP`이라는 테이블 이름이 나오지 않습니다.
10. 대화 뒤 그 사번의 `skills/`와 `memories/`가 바뀌지 않습니다(자동 학습 끔).

명령은 다음과 같습니다.

```sh
PY scripts/ws_session_check.py chat "$R" TEST0001 "오늘 fabout된 자재들 pt1h/pt1c map 보여줘" --approve --turns 1 --timeout 1800
# 백그라운드로 돌면 --turns 2로 다시 실행하거나, 완료 알림 턴까지 기다리게 합니다
```

4번의 검사별 선정 집합은 사람이 준 기준값과 비교합니다.

### 5.3 그 밖의 기능

| ID | 확인 | 기대 결과 |
| --- | --- | --- |
| R-11 | 백그라운드 맵 (S14 3번의 방법) | 모델이 `run_tool.py`를 `terminal(background=true, notify=true)`로 실행, 완료 알림 뒤 새 턴에서 맵 링크를 붙임. `yield_results/<id>/background_report.txt` 있음 |
| R-12 | 중단 시 Oracle 취소 (`--interrupt-after-tool load_wafer_maps`) | Oracle 조회 중 `session.interrupt`를 보내면 도구 결과가 `{"status": "cancelled"}`. 그 결과의 `yield_results` 폴더는 생기지 않음 |
| R-13 | 검사 필터 | `LOT <실제 LOT> 1번 웨이퍼의 PT1H 웨이퍼 맵`에서 `load_wafer_maps` 인자에 `"oper": "PT1H TEST"`. 결과 CSV의 모든 행이 PT1H TEST (`PORTING.md:484-492`) |
| R-14 | 수율 보고서 (`--clarify-answer <제품코드> --turns 2`) | 제품을 정하지 않고 analysis 보고서를 요청하면 제품 선택지를 실제 DB 값으로 묻고, 고른 뒤 `render_yield_table` 결과 HTML 링크가 200 (`behavior.md:25`) |
| R-15 | 저수율 기준 확인 | 저수율 기준 없이 "저수율 웨이퍼 맵"을 요청하면 임의 임계값을 쓰지 않고 `clarify`로 기준을 물음 (`behavior.md:18`) |
| R-16 | 제품 목록 API | `GET /api/plugins/yield/products` 200, `{"products": [...]}` |
| R-17 | 재배포 후 세션 유지 | S17 완료 조건과 같음 |

### 5.4 회귀 테스트 목록

다음 테스트는 이식 뒤에도 계속 통과해야 합니다. 이름만 보고 무엇을 지키는지 알 수 있게 원본 이름을 그대로 둡니다.

| 파일 | 지키는 것 |
| --- | --- |
| `tests/test_yield_plugin.py` | 원본 플러그인 방식 등록(`:43`), 훅 spill 한도(`:54`), 도구별 동작, 세션 사이 결과 ID 분리(`:102`), Oracle 설정 읽기 규칙(`:163`, `:175`), 원본 로더가 도구를 모델에 보냄(`:185`) |
| `tests/test_plugin_api.py` | 아티팩트 ID 순서와 매니페스트, 결과 위치, 표 페이지, 세션 계보, 남의 사번 404, 심볼릭 링크 탈출 404, 제품 목록 |
| `tests/test_run_tool.py` | 백그라운드 실행기 인자, 결과가 채팅과 같음, 시간 제한 안내, UTF-8 출력 |
| `tests/test_interrupt_cancel.py` | 중단 시 Oracle 취소, 취소 뒤 다음 SQL 거부, 5초 상한, 완료 순간 중단이면 publish 안 함 |
| `tests/test_map_selection_scope.py`, `test_map_selection_round2.py` | alias 후보를 자동으로 합치지 않음, 기간과 LOT가 비교 범위를 묶음, 요약에 기간과 선정이 먼저 나옴, KST 해석 |
| `tests/test_wafer_map_test_filter.py` | 검사가 섞이면 `oper` 없이 거절하고 선택지를 줌 |
| `tests/test_auto_learning_off.py` | 새 사번과 기존 사번 모두 자동 학습 꺼짐 |
| `tests/test_router.py` | 쿠키 형식, 헤더 무시, Origin, DSN 터널 포트, 샌드박스 선택과 실제 격리, 사번 폴더 위치, 무샌드박스 경고 |
| `tests/test_router_alias.py` | `/harness/*` 별칭 허용 목록과 전달 |
| `tests/test_router_upstream_reset.py` | GET/HEAD만 한 번 재시도, POST는 502, 스트리밍 중 끊김은 재시도 안 함, keep-alive를 먼저 끊음 |
| `tests/test_shared_runtime.py` | 공용 런타임 환경변수, 빠진 항목 거부 |

---

## 6. 자주 나는 문제와 대처

| 증상 | 원인 | 대처 |
| --- | --- | --- |
| 모델이 Yield 도구를 모르고 `tool_search`만 부름 | Tool Search가 플러그인 도구를 숨김 | 사번 `config.yaml`에 `tools.tool_search.enabled: "off"`(따옴표 포함)가 있는지 확인 (`PORTING.md:519`) |
| 로그에 `custom/main requested but no endpoint credentials found` | provider 설정에 키가 없음 | `providers.<이름>.key_env`가 가리키는 환경변수가 게이트웨이 환경에 있는지 확인. 게이트웨이는 `HERMES_*`, `ORACLE_*`, `YIELD_*`, `XDG_*`가 아닌 변수를 dashboard로 넘김 (`router.py:295-297`) |
| 압축이나 제목 생성에서 외부 주소로 연결 시도, 시간 초과 | 주 provider가 비어 있거나 `auxiliary.<작업>.provider`가 다른 provider를 가리킴. 주 provider가 정해져 있으면 `auto`는 외부를 찾지 않음 (`agent/auxiliary_client.py:4627-4639`) | `model.provider`를 확인하고 S6의 `auxiliary.<작업>.provider: "main"` |
| S6 압축 시험에서 압축이 아예 돌지 않음 | 임계값이 커서, 메시지가 적어서, 또는 `--resume` 첫 턴이라 미룸 | `compression.threshold_tokens`, `protect_last_n: 4`를 넣고 같은 세션으로 턴을 더 보냄. 부록 G.7 |
| 압축 로그에 `Summary generation failed` | 요약 응답이 비었거나 출력 한도에 잘림, 인증이나 연결 실패 | 요약 내용이 아니라 이 줄의 이유로 원인을 찾음. 모델에게 직접 요약을 시켜 시험하지 않음. 부록 G.7 |
| 사내 LLM이 400, 도구 스키마 오류 | `anyOf`, 중첩 객체, `Literal`을 거부 | 스키마를 고치지 말고 사람에게 묻기. 오류 본문(비밀값 제외)을 기록 |
| 도구 인자 JSON이 잘리거나 깨짐 | 스트리밍 tool_call 조각 형식이 OpenAI와 다름 | `streaming` 설정과 엔드포인트의 스트리밍 형식을 확인하고 묻기 |
| 대화 몇 턴 만에 압축이 계속 돎 | 컨텍스트 창이 작거나 `context_length` 자동 감지가 틀림 | `model.context_length`를 실제 값으로 지정 (`cli-config.yaml.example:135-141`) |
| 첫 접속이 502 `dashboard exited during start` 또는 504 `dashboard did not start` | pasta 옵션 없음, user namespace 막힘, 공용 런타임 문제 | `<users_root>/<사번>/.hermes/dashboard.log` 확인. `PORTING.md:521` |
| `dashboard.log`에 `Refusing to start: this host is already served by ...` | 두 dashboard가 같은 HOME을 씀 | `_environment`가 `HOME`, `USERPROFILE`을 사번 폴더로 바꾸고 `XDG_*`를 지우는지 확인 (`PORTING.md:522`) |
| 같은 사번의 dashboard가 둘 뜸, 포트 충돌 | 게이트웨이 워커가 여러 개 | 워커 하나로 실행 (S17 5번) |
| 게이트웨이가 `shared runtime incomplete, missing: ...`로 끝남 | 공용 런타임 미준비 또는 옵션 불일치 | 같은 옵션으로 `prepare_runtime.py` 실행 (`PORTING.md:528`) |
| `missing: node (...) ...libatomic.so.1...` | arm64 Linux에 `libatomic1` 없음 | 패키지 설치 (`PORTING.md:529`) |
| `ModuleNotFoundError: No module named 'yaml'` | PM 환경에 PyYAML 없음 | `requirements-yield.txt`를 넣어 환경을 다시 만듦 |
| `pip install`에서 `ResolutionImpossible` | lock 밖에서 풀어 Pillow 충돌 | PM 명령 사용 (S3) |
| `execute_code`가 멈춤 | 승인 대기 | 승인 요청에 답함. 점검 스크립트는 `--approve` |
| 모델이 PT1C 맵에 PT1H 조회 목록을 씀 | 지침 위반 | `behavior.md:10`이 들어갔는지(S7) 확인. 반복되면 사례를 기록하고 묻기 |
| 모델이 맵 조회에서 기간을 뺌 | 시각 오류 뒤 기간을 버림 | 도구가 고칠 값을 알려 주는지 `test_map_selection_scope.py:132` 확인. 지침 `behavior.md:14` |
| alias 후보가 0으로 나오는데 실제로는 스플릿 lot | 고를 때 `ALIAS_LOT_ID`를 조회하지 않음 | `behavior.md:10` 확인 (YFD-38 기록 1절) |
| 완료 알림이 오지 않음 | 채팅 세션이 정리됨 또는 알림 꺼짐 | `background_report.txt`를 직접 읽음. `display.background_process_notifications` 확인 |
| 결과 API가 모두 404 | `session_id` 불일치, `state.db`에 세션 행이 아직 없음, `artifacts.json` 없는 예전 결과, `yield_results`가 작업 폴더 밖 링크 | 의도된 동작. 새 세션은 `state.db`에 행이 생긴 뒤 조회 (`PORTING.md:711-716`) |
| Oracle `DPY-4024` 또는 `DPI-1067` | 호출 시간 제한 | 채팅은 60초. 모델이 백그라운드 실행기로 다시 돌려야 함 (S14) |
| 사용자 스킬에 이상한 규칙이 생김 | 자동 학습이 켜져 있음 | 사번 `config.yaml`의 두 스위치 확인. 게이트웨이가 시작할 때 고침 (`router.py:275-282`) |

---

## 7. 사람이 정해야 할 것

아래는 우리가 확인하지 못한 항목입니다. S2에서 `QUESTIONS.md`로 옮기고, 답을 받기 전에는 표의 "막는 단계"를 진행하지 않습니다.

| ID | 질문 | 막는 단계 | 우리 추천 또는 참고 |
| --- | --- | --- | --- |
| D-1 | A안(엔진을 감쌈)을 회사가 허용합니까? 안쪽 Hermes 프로세스가 템플릿 구조가 아니어도 됩니까? | S9 이후 | A안 추천 (2.3절) |
| D-2 | 사번은 어디서 얻습니까? `lastuser` 쿠키가 맞습니까? 쿠키 이름과 형식, 템플릿 SSO와의 관계 | S9 | 지금 코드: 쿠키 `lastuser`, `[A-Za-z0-9_-]{1,32}` |
| D-3 | 사내 LLM 엔드포인트 주소, API 형식(OpenAI 호환 여부), 모델 이름, 컨텍스트 창, 도구 호출과 스트리밍 지원, 인증 방식, 키 전달 방식 | S6 | OpenAI 호환이면 `api_mode: chat_completions` |
| D-4 | Python 버전, 게이트웨이와 Hermes가 같은 Python 환경을 써도 됩니까? | S3, S10 | Hermes는 3.14 기준. 따로 두는 편이 안전 |
| D-5 | 운영 환경(VM, 컨테이너, 쿠버네티스). bwrap, pasta, user namespace, `/dev/net/tun` 허용 여부. 사번마다 자식 프로세스를 띄워도 됩니까? | S10, S11, S17 | 호스트 직접 실행이 가장 단순 (`PORTING.md:80`) |
| D-6 | 사내 PyPI 미러 주소, 외부 인터넷 차단 범위 | S3 | |
| D-7 | 실행 서버에 node를 둘 수 있습니까? 빌드는 어디서 합니까? | S3 | 실행 서버에 node가 꼭 필요(공용 런타임 검사, stdio MCP 서버). 금지면 A안이 막힘 |
| D-8 | 사내 Oracle 접속 방식(thin/thick, DSN 형식, wallet), 계정 권한, 테이블 이름이 개발 환경과 같은지 | S5 | 읽기 전용 계정 |
| D-9 | 운영 동시 사용자 수 | S10 | 포트 범위가 상한. 쉬는 dashboard 종료 없음 |
| D-10 | 사번 폴더(`users_root`) 위치, 백업, 결과 파일 보관 기간과 정리 | S8, S17 | 지금은 지우는 코드 없음 |
| D-11 | 로그 수집, 사번을 로그에 남겨도 되는지, 로그 회전 | S9, S15 | |
| D-12 | 프론트엔드 화면을 게이트웨이가 `/`에서 내줄지, 프론트엔드가 따로 배포될지 | S12 | React pod로 분리(프론트엔드 설명서). 게이트웨이는 화면을 내지 않고 S12 할 일 7의 브리지만 가짐 |
| D-13 | 템플릿 오류 응답 모양이 지금 JSON(`{"error","detail"}`)과 다를 때 어느 쪽을 따를지 | S9 | 프론트엔드 계약을 지키려면 지금 모양 유지 |
| D-14 | 자식 프로세스에 넘길 환경변수. 각 사번 프로세스는 공용 LLM 키와 Oracle 설정을 자기 환경에서 읽을 수 있음(`PORTING.md:544-546`). 게이트웨이 환경의 다른 비밀(템플릿 DB, 볼트, 클라우드 자격증명)도 넘어갈 수 있음(S10 4번) | S10, S17 | 필요한 것만 넘기고 나머지는 걸러냄 |
| D-15 | 쿠키 서명 없음. 프록시가 인증된 사용자로 `lastuser`를 항상 덮어쓰거나 검증합니까? 브라우저가 보낸 쿠키를 그대로 넘기면 아무 사번이나 쓸 수 있음 | S9, S17 | 프록시가 덮어쓰는 것이 조건. 아니면 다른 인증이 필요 |
| D-17 | 수용 테스트용 시험 날짜, 시험 LOT, 그날 검사별 측정 LOT/wafer 기준값 | 5장 | 사람이 직접 조회해 줌 |
| D-18 | Oracle 계정이 테이블을 소유합니까, 다른 스키마를 권한이나 동의어로 읽습니까? | S5 | `list_tables`는 `USER_TABLES`만 봄 |
| D-16 | 빠진 기능의 필요 여부: 품질 평가, Python 결과 채팅 표시(`emit_table` 등), 칸반 웨이퍼 아이템, 공용 입력 폴더, 예약 리포트(cron), MCP 서버 | 이식 뒤 | 이식 현황표 YFD-41의 "빠진 것" 절. 평가가 가장 높음 |

---

## 부록 A. API 목록

게이트웨이는 아래 요청을 쿠키 검사(401)와 Origin 검사(403) 뒤에 그 사번의 dashboard로 넘깁니다. 프론트엔드가 쓰는 계약입니다.

### A.1 게이트웨이 자체

| 메서드 | 경로 | 동작 |
| --- | --- | --- |
| 모두 | 모든 경로 | 쿠키 없음 또는 형식 틀림 → 401 `{"error":"unauthenticated","detail":"lastuser cookie missing or invalid"}` |
| WS, POST, PUT, PATCH, DELETE | 모든 경로 | 브라우저 Origin이 같은 origin도 허용 목록도 아님 → 403 `{"error":"forbidden","detail":"origin not allowed"}` |
| 모두 | `/api/pty`, `/api/pty/*` | 403 `{"error":"forbidden","detail":"PTY is disabled"}` |
| 모두 | 그 밖 | 그 사번의 dashboard로 중계. dashboard 연결 실패 502 JSON `{"detail":"employee dashboard unreachable"}`, 포트 없음 503 텍스트, 기동 중 종료 502 텍스트, 기동 시간 초과 504 텍스트 (S12 할 일 5의 표) |
| GET | `/harness/products`, `/harness/sessions/{sid}`, `/harness/results/{rid}`, `/harness/artifacts/{aid}`(GET, HEAD), `/harness/artifacts/{aid}/matrix-panels` | `/api/plugins/yield/` 아래 같은 경로로 바꿔 중계 |
| GET | `/harness/skills` | 원본 `/api/skills`와 `/api/skills/content`를 합쳐 `{"skills":[{name,title,description,category,artwork,enabled,content}]}` (S12 할 일 7) |
| PUT | `/harness/skills/{name}/enabled` | `{"enabled":bool}` → `PUT /api/skills/toggle {"name","enabled"}`. 그 밖의 스킬 경로 404 |
| GET, POST | `/harness/mcp/servers` | `/api/mcp/servers`로 중계 |
| PUT, DELETE | `/harness/mcp/servers/{name}` | PUT은 원본 `mcp_servers`에 합쳐 `PUT /api/mcp/servers`로 저장. 가린 값은 저장된 비밀값 유지. 바뀐 가린 값 409, 없는 서버 404, 객체 아닌 본문 400. DELETE는 `/api/mcp/servers/{name}`으로 중계. 쓰기는 사번별로 하나씩 |
| POST, PUT | `/harness/mcp/servers/{name}/test`, `/harness/mcp/servers/{name}/enabled` | `/api/mcp/...` 같은 경로로 중계 |
| GET | `/harness/workflows/agents` | 모의. `{"agents":[...],"mock":true}`, 설명은 `[모의] `로 시작. dashboard를 띄우지 않음 |
| POST | `/harness/workflows/execute-step` | 모의. `{"status":"done","output":"[모의] ...","branch","structured","error":null}` |
| 모두 | 그 밖의 `/harness/workflows/*`, `/harness/workflow-demo/*` | 501 `{"detail":"[모의] 이 워크플로 기능은 백엔드가 없습니다"}` |
| GET | `/`, `/legacy/`, `/assets/*`, `/fonts/*`, `/workflow-studio/*` 등 화면 파일 | 게이트웨이가 내지 않음. React pod nginx가 냄 (S12 할 일 6) |
| (새로) | 템플릿 상태 확인 경로 | 쿠키 없이 200 (S15) |

### A.2 Yield 결과 API (`/api/plugins/yield`, dashboard 안)

출처: `yield_addons/README.md:268-275`, `plugins/yield/dashboard/plugin_api.py:236-292`.

| 메서드 | 경로 | 성공 | 오류 |
| --- | --- | --- | --- |
| GET | `/products` | 200 `{"products": [...]}` 공백 제거한 제품 코드, DB 순서 | 503 Oracle 불가 |
| GET | `/sessions/{sid}` | 200 `{"session_id", "results": ResultSummary[]}` 그 세션과 부모 세션 사슬(최대 20단계)의 결과 | 404 모르는 세션, 503 |
| GET | `/results/{rid}?session_id=` | 200 `ResultSummary` | 404, 422, 503 |
| GET | `/results/{rid}?session_id=&table_id=&offset=0&limit=50` | 200 표 페이지. `limit` 1~1000, `offset` ≥ 0. `truncated`, `complete`, `missing_reason` 포함 | 404(모르는 표 포함), 422, 503 |
| GET, HEAD | `/artifacts/{rid}.{NN}?session_id=[&download=1]` | 200 파일 바이트. `Cache-Control: private, no-store`, `nosniff`. PNG와 HTML은 inline, 나머지는 attachment. HTML에는 샌드박스 CSP | 404, 422, 503 |
| GET | `/artifacts/{rid}.{NN}/matrix-panels?session_id=&offset=&length=` | 200 `application/octet-stream`, 정확히 `length` 바이트 | 404 sidecar 없음, 416 범위(`length` 1~1 MiB, 파일 안), 503 |

소유권: `meta.session_id`가 요청 `session_id`와 정확히 같고 그 세션이 이 사번의 `state.db`에 있을 때만 응답합니다. 그 밖은 모두 404입니다. `state.db`가 없으면 404, 읽을 수 없으면 503입니다.

### A.3 Hermes 원본 API (dashboard 안, 프론트엔드가 씀)

출처: `yield_addons/README.md:181-187`.

| 용도 | 요청 |
| --- | --- |
| 채팅과 세션 (JSON-RPC 2.0) | `GET /api/ws` WebSocket. `client.capabilities {server_requests: true}`, `session.create {cols}` 또는 `session.resume {session_id}`, `prompt.submit {session_id, text}`, 중지 `session.interrupt`. 이벤트는 `{"method":"event","params":{"type":...}}`, `message.complete`로 끝. 승인은 서버 요청 `{"id":"srq-...","method":"approval"}`에 `{"id":..., "result":{"choice":"once"}}` |
| 세션 목록과 기록 | `GET /api/sessions`, `GET /api/sessions/{id}`, `GET /api/sessions/{id}/messages` |
| 파일 (자기 작업 폴더만) | `GET /api/files?path=`, `GET /api/files/read?path=`, `/api/files/download`, `/api/files/stream`, `POST /api/files/upload`, `POST /api/files/mkdir`, `DELETE /api/files` |
| 상태 확인 | `GET /api/health` |
| MCP, 스킬 | `/api/mcp/*`, `/api/skills*` |

### A.4 도구 결과 JSON (모델이 받는 것)

출처: `yield_addons/README.md:17-21`, `results.py:314-330`. 주요 필드는 `status`, `tool_name`, `result_id`, `summary`, `session_id`, `result_dir`, `tables[]`(각 `table_id`, `title`, `total_rows`, `csv_path`, `csv_artifact_id`, 미리보기), `artifact_refs[]`(PNG와 HTML, 각 `markdown` 줄), `is_wafer_map`, `scope`입니다. 오류는 `{"status":"error","error_type","error"}`, 중단은 `{"status":"cancelled","message"}`입니다.

---

## 부록 B. 환경변수와 설정 키 목록

값은 적지 않습니다. 이름과 읽는 곳만 적습니다.

### B.1 사람이 지정하는 비밀값

| 이름 | 읽는 곳 | 뜻 |
| --- | --- | --- |
| `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN` | `plugins/yield/oracle.py:15`, `:21-31` | 필수 |
| `ORACLE_CALL_TIMEOUT_MS` | `oracle.py:55` | 선택. 기본 30000. 도구마다 다시 정하는 곳이 있음(`list_tables.py:35`, `query_db.py:157` 60000) |
| `YIELD_ORACLE_ENV_FILE` | `oracle.py:14`, `:24` | 선택. dotenv 파일 경로. 그 안의 `ORACLE_*`만 읽음 |
| 사내 LLM 키 (예: `COMPANY_LLM_API_KEY`) | `config.yaml`의 `providers.<이름>.key_env`가 가리킴 | 이름은 S6에서 정함. 지금 템플릿은 `OPENROUTER_API_KEY` |

### B.2 게이트웨이 설정 (템플릿 설정 클래스로 옮길 것)

| 지금 이름 (옵션 / 환경변수) | 기본값 | 뜻 | 읽는 곳 |
| --- | --- | --- | --- |
| `--host` | `127.0.0.1` | 게이트웨이가 받는 주소 | `router.py:524` |
| `--port` | `9141` | 게이트웨이 포트 | `router.py:525` |
| `--backend-ports` | `9142-9149` | 사번 dashboard 포트 범위. 동시 사용자 상한 | `router.py:526` |
| `--allowed-origin` (여러 번) | 없음 | 같은 origin 외 허용 Origin | `router.py:527` |
| `--sandbox` / `YIELD_SANDBOX` | `none` | `auto`, `seatbelt`, `bwrap`, `none` | `router.py:529` |
| `YIELD_USERS_ROOT` → `users_root` | 없음. 반드시 지정 | 사번 폴더 루트. 저장소 밖 영속 위치. 지정하지 않으면 지금 코드는 `<Hermes 루트 상위>/SYLDAIX`, 곧 `vendor/SYLDAIX`를 고르므로 쓰지 않습니다(2.5절) | `router.py:205-208`, `:547` |
| `--tools-dir` / `YIELD_TOOLS_DIR` → `tools_dir` | `<hermes_repo>/.build/yield-tools` | 공용 PM 도구 저장소. 운영은 저장소 밖 버전별 폴더 | `shared_runtime.py:87-89` |
| `--node` / `YIELD_NODE` → `node` | `tools_dir`에 PM이 설치한 node | stdio MCP 서버용 node | `shared_runtime.py`의 `add_arguments` |
| (새로) `hermes_repo` | `vendor/yield-hermes` (템플릿 루트 기준 상대 경로. 시작 때 절대 경로로 바꿈) | Hermes 루트. 지금은 `router.py:60` `REPO`, `:57` `ADDONS`가 파일 위치로 고정 | S10 |
| (새로) `hermes_python` | 없음. 반드시 지정 | dashboard를 띄울 Python. `<HERMES_VENV>/bin/python`(Windows는 `Scripts\python.exe`). 지금은 `Router.python`(`router.py:249`) 기본 `sys.executable` | S3, S10 |
| (새로) 쿠키 이름 | `lastuser` | 지금은 `router.py:61` 상수 | S9, D-2 |

### B.3 게이트웨이가 dashboard마다 정하는 것 (사람이 지정하지 않음)

`HOME`, `USERPROFILE`, `HERMES_HOME`, `TMPDIR`, `TEMP`, `TMP`, `HERMES_DASHBOARD_SESSION_TOKEN`, `HERMES_DASHBOARD_FILES_ROOT`, `PATH`(`router.py:299-303`), `HERMES_RUNTIME_DIR`, `HERMES_NODE`, `HERMES_DISABLE_LAZY_INSTALLS`(`shared_runtime.py` `Runtime.env`), 그리고 `ORACLE_*`(`router.py:298`).

### B.4 그 밖

| 이름 | 읽는 곳 | 뜻 |
| --- | --- | --- |
| `HARNESS_MAP_MATRIX_MAX_COORDINATES` | `plugins/yield/tools/map_matrix.py:163` | 선택. 누적 맵 매트릭스 좌표 상한. 기본 500000 |
| `HERMES_SESSION_ID` | `run_tool.py:51` | Hermes가 터미널 자식에게 줌. 백그라운드 실행기의 세션 ID 기본값 |
| `HERMES_HOME`, `PORT`, `PYTHON` | `start_dashboard.sh` | 한 사람용 실행 스크립트에서만. 게이트웨이는 안 씀 |

### B.5 엔진 설정 키 (`config.yaml`)

| 키 | 값 | 이유 |
| --- | --- | --- |
| `model.provider`, `model.default` | 사내 값 (S6) | 지금은 `openrouter`, `z-ai/glm-5.3-flash` |
| `providers.<이름>.base_url`, `api_mode`, `key_env` | 사내 값 (S6) | |
| `model.context_length` | 자동 감지가 틀릴 때만 | |
| `plugins.enabled` | `[yield]` | 사용자 플러그인은 목록에 있어야 켜지고, 결과 API도 마운트됨 |
| `platform_toolsets.cli` | `[hermes-cli, yield]` | CLI, TUI, dashboard 채팅이 이 목록으로 도구를 고름 |
| `tools.tool_search.enabled` | `"off"` | 켜면 Yield 도구가 모델에 안 감 |
| `auxiliary.background_review.enabled` | `false` | 자동 학습 끔 |
| `curator.enabled` | `false` | 자동 학습 끔 |
| `auxiliary.compression.provider`, `auxiliary.title_generation.provider` | `"main"` (S6에서 확인) | 보조 호출을 사내 LLM으로 |
| `terminal.cwd` | 사번 폴더 | 게이트웨이가 처음 만들 때 넣음 |

---

## 부록 C. 파일 대응표 초안

### C.1 A안에서 그대로 복사하는 것

| 원본 | 사내 위치(제안) | 바꾸는 것 |
| --- | --- | --- |
| 저장소 전체(원본 Hermes) | `vendor/yield-hermes/` (2.5절. 다른 이름이면 `DECISIONS.md`에 적음) | 없음. 들여오기와 갱신은 2.6절 |
| `yield_addons/plugins/yield/` 전체 | Hermes 저장소 안 그대로 | S5에서 `oracle.py` `_get_pool`만 필요할 때. 고치면 `VENDOR.md` 로컬 변경 표에 적음 |
| `yield_addons/config.yaml.template` | Hermes 저장소 안 그대로 | S6에서 `model`, `providers`, `auxiliary`. `VENDOR.md` 로컬 변경 표에 적음 |
| `yield_addons/requirements-yield.txt` | 그대로 | 사내 미러에 없는 버전이면 묻기 |
| `yield_addons/shared_runtime.py`, `prepare_runtime.py` | 그대로 | 없음. 게이트웨이가 `shared_runtime`을 import |
| `yield_addons/check_discovery.py`, `check_multiuser.py` | 그대로 | 없음 |
| `yield_addons/tests/` 플러그인 테스트 7개 | 그대로 | 없음 |

### C.2 템플릿 앱으로 옮기는 것

경로는 템플릿 관례를 모를 때의 예시입니다. S2에서 템플릿 관례에 맞춰 바꿉니다.

| 원본 | 템플릿 쪽 예시 | 내용 |
| --- | --- | --- |
| `router.py:522-547` argparse | `app/core/config.py` 설정 필드 | 부록 B.2 |
| `router.py:61-62`, `:95-109`, `:408-423` | `app/api/deps.py` 또는 `app/middleware/employee.py` | 쿠키, Origin, PTY 차단 |
| `router.py:63-72`, `:111-203` | `app/services/sandbox.py` | 순수 함수 그대로 |
| `router.py:205-360` | `app/services/employee_backends.py` | 폴더 준비, 환경, 기동, 정지 |
| `router.py:73-92`, `:362-395`, `:451-514` | `app/api/routes/proxy.py` | HTTP, WS 중계, 별칭 |
| `router.py:426-444` | 옮기지 않음 (D-12) | UI 서빙. `:445-448`의 dashboard 선택과 분기는 `proxy.py`로 옮김 |
| `yagent_ui.py:56-211` | `app/api/routes/yagent_bridge.py` | Y-Agent 화면 브리지. `router.py:424-425` 순서 그대로 (S12 할 일 7). `static_asset`, `DIST`는 옮기지 않음 |
| `router.py` `main()`의 시작과 종료 | `app/main.py` `create_app()`, `lifespan` | 공용 런타임 확인, 샌드박스 확인, dashboard 정리 |

### C.3 테스트 대응

| 원본 테스트 | 옮긴 뒤 |
| --- | --- |
| `test_router.py:151-170` (쿠키, 헤더, Origin) | `test_gateway_auth.py` |
| `test_router.py:78-98` (PTY 차단, 다른 경로 중계) | `test_gateway_auth.py`, `test_gateway_proxy.py` |
| `test_router.py:172-192` (DSN 터널 포트) | `test_gateway_sandbox.py` |
| `test_router.py:194-260`, `:346-407` (샌드박스) | `test_gateway_sandbox.py` (Linux bwrap은 반드시 실제 실행) |
| `test_router.py:273-330` (폴더 위치, 환경, 무샌드박스) | `test_gateway_backends.py` |
| `test_router.py:39-75`, `:99-149` (UI, 매니페스트) | D-12 결정에 따름. `test_chat_plugin_manifest`(`:99`)는 플러그인 쪽이라 그대로 둠 |
| `test_router_alias.py` | `test_gateway_proxy.py` |
| `test_router_upstream_reset.py` | `test_gateway_proxy.py` |
| `test_yagent_ui.py:151-240` (화면 브리지) | `test_gateway_yagent_ui.py`. `:106-148`(화면 서빙)은 옮기지 않음 |
| `test_shared_runtime.py` | `test_gateway_backends.py` (일부는 `shared_runtime.py`를 그대로 쓰므로 원본 위치에서 돌려도 됨) |
| `test_auto_learning_off.py` | `test_gateway_backends.py` |

---

## 부록 D. 도메인 규칙 요약

전문은 `instructions/domain-notes.md`와 `instructions/behavior.md`에 있습니다. 이식 중에 이 규칙을 바꾸지 않습니다. 회사 데이터와 맞지 않으면 묻습니다.

### D.1 데이터와 테이블

- `DF_BIN_JSON`: 다이 단위 맵 데이터. 맵 분석에만 씁니다. 행 수를 wafer 수로 세지 않습니다(`domain-notes.md:9`).
- `DF_WF_ALL_PRB_V2`: wafer 단위 수율과 파라미터. 한 행은 wafer 하나, 검사 하나(`PROCESS`), 파라미터 하나(`PARAM_NM`)의 값입니다(`:62`). 수율은 0~1 비율입니다(`:35`).
- `DF_DIE_TO_WF_YLD`는 쓰지 않습니다(`:9`).
- `DF_BIN_JSON.END_TM`과 `DF_WF_ALL_PRB_V2.MEASURETIME_START`는 같은 테스트에서 같은 값입니다(`:10`).
- `LOT_ID`가 lot입니다. 스플릿 lot이면 `ALIAS_LOT_ID`(원래 lot)와 다릅니다. ID 모양으로 짐작하지 말고 `ALIAS_LOT_ID` 컬럼으로 확인합니다(`:64`).
- wafer 수는 distinct `GORUPKEY`(`LOT_ID.두자리wafer번호`)로 셉니다(`:65`). 컬럼 이름 `GORUPKEY`의 철자는 원천 그대로입니다.
- 같은 wafer, 같은 검사의 재시험은 START가 가장 최신인 테스트만 씁니다(`:69`).
- `PROC_GBN_CD`는 `PT1H`, `PROCESS`는 `PT1H TEST`입니다. 연결할 때 ` TEST`를 붙입니다(`:58`).

### D.2 검사와 자재 선정

- 검사를 말하지 않은 "수율"은 PT1H입니다. 이 기본값은 검사를 명시한 질문의 자재 선정에 쓰지 않습니다(`:12`).
- 자재 선정은 검사별로 독립입니다. 검사마다 그 검사의 측정 기록으로 따로 고르고, 목록이 같아 보여도 한 검사의 목록을 다른 검사에 쓰지 않습니다(`:13`, `behavior.md:10`).
- "오늘 팹아웃 자재"는 오늘 테스트가 찍힌 자재를 뜻하는 업무 표현입니다. 실제 FABOUT 날짜와 다릅니다(`:15`). 실제 FABOUT 시각의 정의는 미확인입니다(`:24`).

### D.3 시간

- 오프셋 없는 시각은 KST 벽시계 시각입니다. 오프셋이 있으면 KST로 바꿉니다(`tools/types.py:14-22`).
- 매 턴에 현재 KST 시각과 "오늘" 범위 `[00:00, 다음 날 00:00)`이 들어갑니다(`__init__.py:68-78`).
- `query_db` 필터는 컬럼 타입을 따릅니다. `DATE`, `TIMESTAMP`는 오프셋 없는 KST, `TIMESTAMP WITH (LOCAL) TIME ZONE`은 오프셋(`+09:00`)이 필요합니다(`__init__.py:75-77`).
- 기간이 거꾸로이거나 형식이 섞이면 도구가 고친 호출을 알려 줍니다. 모델은 지적된 인자만 고치고 기간을 빼지 않습니다(`behavior.md:14`).

### D.4 맵 선정과 답변 계약

- 측정 기록으로 고른 wafer는 `load_wafer_maps`의 `wafer_groups`에 그대로 넣고, 고를 때의 `oper`와 기간을 함께 넘깁니다(`behavior.md:10`).
- `ALIAS_LOT_ID`가 `LOT_ID`와 다르면 `alias_lot_id`로 넘깁니다(`behavior.md:10`, `tools/load_wafer_maps.py:120`).
- 검사가 둘 이상 섞인 선택에 `oper`가 없으면 도구가 거절하고 검사 목록을 줍니다(`tests/test_wafer_map_test_filter.py`).
- wafer 수는 선정 출처와 결과의 `wafer_selection` 비교(일치, 맵 없음, 맵에만 있음, alias 후보)로 답합니다(`behavior.md:11`, `load_wafer_maps.py:72-76`).
- alias 후보는 후보로만 보여 주고 합칠지 묻습니다. 시각만으로 wafer를 잇지 않습니다(`behavior.md:12`).
- 데이터가 왜 없는지 추측하지 않습니다(`behavior.md:13`).

### D.5 대화 규칙

- 답변 첫 줄은 `이번 대화 기준: …`입니다(`behavior.md:3`).
- 빠진 필수 조건만 `clarify` 한 번에 모아 묻습니다. 선택지는 실제 DB distinct 값에서 가져옵니다(`behavior.md:4`).
- 저수율, 그룹 기준이 확인되지 않았으면 반드시 묻습니다. 85% 같은 임의 기준을 쓰지 않습니다(`behavior.md:18`, `domain-notes.md:28`).
- 사용자가 저장하라고 하지 않으면 스킬과 메모리를 만들거나 고치지 않습니다(`behavior.md:5`).
- 이 계약은 사용자 스킬과 메모리보다 우선합니다(`behavior.md:9`).

---

## 부록 E. 진행 기록 양식

`docs/porting/PROGRESS.md`에 단계마다 아래 블록을 추가합니다.

```markdown
## S<번호> <단계 이름>

- 시작: <날짜 시각>
- 끝: <날짜 시각 또는 "진행 중" 또는 "막힘">
- 입력으로 읽은 파일: <목록>
- 한 일:
  - <한 줄씩>
- 바꾼 파일:
  - <경로>: <한 줄 설명>
- 확인 명령과 결과:
  - `<명령>` → <핵심 결과. 예: 12 passed, 0 failed, 1 skipped (사유)>
- 완료 조건:
  - [x] <조건 1>
  - [ ] <조건 2> (이유)
- 연 질문: Q-<번호>, ...
- 남은 문제: <없으면 "없음">
```

---

## 부록 F. 붙여 넣을 프롬프트 모음

사람이 사내 LLM에게 그대로 붙여 넣는 프롬프트입니다. `<...>`는 사람이 채웁니다.

- **기본: 하나씩 진행.** F-1을 처음 한 번 붙이고, 그다음 단계마다 F-S0~F-S17을 하나씩 붙입니다. 새 세션에서 이어 갈 때는 F-1 대신 F-0을 붙입니다.
- **추천 진행법.** S0~S6은 하나씩 진행합니다. 템플릿 분석, 대응표 승인, 환경, 설정, Oracle, 사내 LLM 연결이 가장 틀리기 쉽고 나머지의 바탕이 되기 때문입니다. S6까지 PROGRESS.md의 확인 결과가 빠짐없고 추측한 값이 없으면 S7부터는 "F-AUTO 이어서"로 넘겨도 됩니다.
- **F-AUTO 도중** 확인 명령을 건너뛰거나 추측한 값이 보이면 F-0으로 이어받아 다시 하나씩 진행합니다.
- **두 폴더로 진행했으면** S8 전에 F-MOVE를 한 번 붙입니다(2.8절). 필수입니다.
- 순서: F-1, F-S0~F-S17, F-0, 그다음 선택 사항인 F-AUTO와 "F-AUTO 이어서", 마지막에 F-MOVE.

### F-1. 시작 프롬프트

```text
당신은 Yield 수율 분석 에이전트의 백엔드를 사내 FastAPI 템플릿 구조로 옮기는 코딩 에이전트입니다.

먼저 설명서 <설명서 경로>/INTERNAL_BACKEND_PORTING_GUIDE.md 를 처음부터 끝까지 읽으십시오.
특히 0장(원칙, 금지 사항, 미확정 처리, 진행 기록), 2장(방향 결정), 3장(템플릿 분석과 대응표)을 정확히 따르십시오.

작업 위치:
- 사내 FastAPI 템플릿 저장소(작업 위치, 한 프로젝트): <템플릿 경로>
- Hermes 엔진: <템플릿 경로>/vendor/yield-hermes (설명서 2.5절. S0에서 들여옴)
- 들여올 원본(bundle에서 받은 yield-hermes 클론, S0에서만 씀): <원본 경로>
- 진행 기록 폴더: <템플릿 경로>/docs/porting/

규칙:
1. 한 번에 한 단계만 합니다. 내가 단계 프롬프트를 줄 때까지 다음 단계로 가지 않습니다.
2. 단계마다 확인 명령을 실제로 실행하고 결과를 docs/porting/PROGRESS.md 에 부록 E 양식으로 기록합니다.
3. 모르는 값은 추측하지 않습니다. docs/porting/QUESTIONS.md 에 질문을 쓰고 멈춥니다.
4. 비밀값(비밀번호, API 키, 토큰, 쿠키 값)과 실제 사번은 출력하지도, 파일에 쓰지도 않습니다.
5. 원본 Hermes 파일(vendor/yield-hermes 안에서 yield_addons/ 밖)은 고치지 않습니다. yield_addons/ 안을 고치면 vendor/VENDOR.md 의 로컬 변경 표에 적습니다.
6. 테스트를 지우거나 skip으로 바꾸거나 기대값을 출력에 맞춰 고치지 않습니다.

지금은 설명서를 읽고, docs/porting/ 폴더와 다섯 파일(PROGRESS.md, TEMPLATE_MAP.md, MAPPING.md, QUESTIONS.md, DECISIONS.md)을 빈 양식으로 만든 뒤,
설명서를 이해한 내용을 다섯 줄 이하로 요약해 보고하고 멈추십시오.
```

### F-S0

```text
설명서 4장 S0 "반입물 확인과 기준선"을 하십시오.
- 할 일 1~3은 받은 원본 클론에서 하십시오.
- 할 일 4로 설명서 2.6절 "들여오기 절차"대로 템플릿 안 vendor/yield-hermes 에 들여오십시오. 트리 해시 두 줄이 다르면 멈추고 보고하십시오.
- Hermes 환경이 아직 없으면 5번(테스트 기준선)은 S3 끝으로 미룹니다.
- .env 같은 비밀 파일은 이름만 확인하고 열지 마십시오.
- 빠진 파일이 있으면 만들어 채우지 말고 QUESTIONS.md에 적고 멈추십시오.
- 완료 조건을 하나씩 확인해 PROGRESS.md에 기록하고 보고하십시오.
```

### F-S1

```text
설명서 4장 S1 "사내 템플릿 분석"을 하십시오.
- 템플릿 코드를 고치지 마십시오.
- 설명서 3.1절 표의 모든 행을 docs/porting/TEMPLATE_MAP.md에 채우십시오. 각 칸에 파일:행을 적고, 없으면 "없음"이라고 적으십시오.
- "아마", "보통" 같은 추측 표현을 쓰지 마십시오.
- 템플릿 테스트를 한 번 돌리고, 템플릿 앱을 한 번 띄워 상태 확인 응답을 보십시오.
- 끝나면 표에서 "없음"인 행 목록과 테스트 결과를 보고하고 멈추십시오.
```

### F-S2

```text
설명서 4장 S2 "대응표와 사람 승인"을 하십시오.
- TEMPLATE_MAP.md를 보고 설명서 3.2절 대응표를 docs/porting/MAPPING.md에 채우십시오.
- 3.3절 규칙을 적용하고 어느 규칙을 썼는지 비고 칸에 적으십시오.
- 설명서 7장 D-1~D-18 중 답이 없는 것을 QUESTIONS.md에 옮기십시오.
- 게이트웨이 코드는 아직 쓰지 마십시오.
- 끝나면 "검토 요청: MAPPING.md, QUESTIONS.md"라고 보고하고 멈추십시오. 내가 DECISIONS.md에 승인을 적을 때까지 기다리십시오.
```

### F-S3

```text
설명서 4장 S3 "Hermes 엔진 설치"를 하십시오. (A안 기준)
- 명령은 vendor/yield-hermes 에서 실행하고, venv는 저장소 밖 <HERMES_VENV> 에 만드십시오.
- pip install -e 를 쓰지 말고 설명서의 pm.build_env 명령을 쓰십시오. 임시 파일은 /tmp가 아니라 vendor/yield-hermes/build/ 에 두십시오.
- 사내 PyPI 미러, Python 버전, Node 사용 가능 여부를 모르면 QUESTIONS.md에 적고 멈추십시오.
- prepare_runtime.py와 shared_runtime.py를 차례로 실행하십시오.
- pm.build_env에는 정한 Python을 --python 절대 경로로 넘기십시오. 오프라인이면 Python 패키지, PM 도구(uv, node)를 모두 들여왔는지 먼저 확인하십시오.
- 실행 서버에 node가 있어야 합니다. 금지되어 있으면 멈추고 보고하십시오.
- 마지막에 S0의 테스트 기준선(HERMES_PYTHON="$PY" scripts/run_tests.sh yield_addons/tests -q)을 실행해 통과/실패/skip 수와 skip 이유를 기록하십시오.
- 실패가 있으면 다음 단계로 가지 말고 설명서 6장을 보고 원인을 보고하십시오.
```

### F-S4

```text
설명서 4장 S4 "설정과 환경변수"를 하십시오.
- 부록 B의 모든 이름을 MAPPING.md에 옮기고, 각 이름이 사내에서 어디서 오는지(환경변수, 볼트, 파일) 적으십시오. 모르면 질문으로 남기십시오.
- 게이트웨이 설정 필드를 템플릿 설정 방식으로 설계하되 값은 넣지 마십시오.
- config.yaml.template의 필수 키 다섯 개(설명서 S4 할 일 3)가 그대로인지 확인하십시오.
- 비밀값 확인은 "설정됨/없음"만 출력하십시오.
- 완료 조건을 기록하고 보고하십시오.
```

### F-S5

```text
설명서 4장 S5 "Oracle 연결"을 하십시오.
- 사내 Oracle 접속 방식(thin/thick, DSN 형식, wallet)을 모르면 질문하고 멈추십시오.
- 설명서의 run_tool.py 명령으로 list_tables 도구를 부르고, 비교 스크립트로 필요한 테이블 9개가 있는지 확인하십시오. 데이터 값은 출력하지 마십시오.
- list_tables는 USER_TABLES만 봅니다. 계정이 다른 스키마를 읽는 구조인지 질문하십시오(D-18).
- oracle.py를 고쳐야 하면 _get_pool만 고치고 OracleCalls와 get_oracle_connection은 건드리지 마십시오.
- DSN, 계정, 비밀번호를 출력하지 마십시오. Oracle에 쓰기 문장을 보내지 마십시오.
- 끝나면 생긴 yield_results/ 폴더를 지우고 결과를 기록하십시오.
```

### F-S6

```text
설명서 4장 S6 "사내 LLM 연결"을 하십시오.
- 엔드포인트 주소, API 형식, 모델 이름, 컨텍스트 창, 도구 호출과 스트리밍 지원, 키 전달 방식을 모르면 질문하고 멈추십시오.
- 임시 HERMES_HOME(build/llm-check-home)에 config.yaml.template을 복사한 뒤 model, providers, auxiliary만 바꾸십시오. 처음부터 새로 쓰지 마십시오. 키 값이 아니라 key_env(환경변수 이름)를 넣으십시오.
- 한 번 묻기는 chat --oneshot -q 로 하십시오. --api-key 옵션은 쓰지 마십시오.
- 도구 호출 응답 형식(tool_calls id, arguments 문자열, tool_call_id, finish_reason)과 압축 호출의 목적지를 확인하십시오.
- 끝나면 확인한 model, providers, auxiliary를 모두 config.yaml.template에 반영하십시오.
- 네 확인(도구 없는 대화, 도구 한 번, 도구 여러 번, 압축)을 순서대로 하고, 하나가 실패하면 멈추고 로그의 오류(비밀값 제외)를 보고하십시오.
- 압축 확인은 S6 3번의 4)와 부록 G를 따르십시오. compression.threshold_tokens와 protect_last_n: 4를 넣고, 시험 글 6개를 chat --oneshot --resume 으로 같은 세션에 이어 보내 Hermes가 스스로 압축하게 하십시오.
- 모델에게 직접 "대화를 요약하라"고 시키지 마십시오. 그것은 압축 시험이 아닙니다.
- 요약 내용이나 형식으로 판정하지 마십시오. 요약에 부가 설명이 섞여도 실패가 아닙니다. 로그로만 판정하십시오.
- 성공은 세 줄이 모두 있을 때입니다. "context compression done: session=<SID> messages=A->B"(B가 A보다 작음), "Auxiliary compression: using main", 텔레메트리의 "commit_status":"committed"와 "fallback_used":false.
- 실패는 "Summary generation failed", "inserting deterministic fallback", "no endpoint credentials", "Compression refused" 중 하나라도 있을 때입니다.
- "not anchored on real usage ... deferring"은 실패가 아닙니다. 같은 세션으로 질문을 한두 번 더 보내십시오.
- 외부 provider 확인은 S6 확인 명령의 마지막 두 grep으로 하십시오. grep -r "openrouter" 는 플러그인 기동 로그 때문에 항상 걸리므로 쓰지 마십시오.
- 시험이 끝나면 threshold_tokens와 protect_last_n을 지우십시오.
- 도구 스키마를 사내 모델에 맞춰 고치지 마십시오. Tool Search를 켜지 마십시오.
- 결과와 세션 ID를 기록하고 보고하십시오.
```

### F-S7

```text
설명서 4장 S7 "플러그인 등록과 지침 주입"을 하십시오.
- check_discovery.py를 실행해 enabled true, 도구 5개, 프롬프트 구역 3개를 확인하십시오.
- test_yield_plugin.py와 test_auto_learning_off.py를 실행하십시오.
- behavior.md의 글자 수(바이트가 아니라 문자 수)가 4000 이하인지 확인하십시오.
- 지침 내용은 고치지 마십시오.
- 결과를 기록하고 보고하십시오.
```

### F-S8

```text
설명서 4장 S8 "결과 저장과 아티팩트 API"를 하십시오. (A안 기준)
- results.py의 results_root, publish와 plugin_api.py의 소유권 규칙을 읽고 이해한 내용을 세 줄로 기록하십시오.
- test_plugin_api.py와 test_run_tool.py를 실행하십시오.
- 결과 API를 게이트웨이로 옮기지 마십시오. 404를 다른 코드로 바꾸지 마십시오.
- 결과 보관 기간을 QUESTIONS.md에 질문으로 남기십시오(D-10).
- 결과를 기록하고 보고하십시오.
```

### F-S9

```text
설명서 4장 S9 "게이트웨이 골격: 사번 인증과 Origin 검사"를 하십시오.
- DECISIONS.md에 대응표 승인과 D-2(사번 출처) 답이 없으면 시작하지 말고 보고하십시오.
- router.py의 employee_id와 origin_allowed를 본문 그대로 템플릿의 인증 자리(MAPPING.md에 적은 위치)로 옮기십시오.
- 요청 처리 순서(401 → 403 Origin → 403 PTY)를 지키십시오.
- test_router.py:151-170의 테스트를 템플릿 테스트 방식으로 옮기고, 401/403 HTTP 테스트를 더하십시오.
- 쿠키 값을 로그에 쓰지 마십시오. 사번 정규식을 바꾸지 마십시오.
- 설명서의 curl 확인 네 줄을 실행해 결과를 기록하십시오.
```

### F-S10

```text
설명서 4장 S10 "사번별 dashboard 관리"를 하십시오.
- router.py:205-360(Backend, Router, _prepare_home, _environment, backend, _wait_ready, stop_all)를 템플릿 서비스 모듈로 옮기고 동작은 바꾸지 마십시오.
- REPO, ADDONS, python, users_root, 공용 런타임 경로를 설명서 부록 B.2의 설정(hermes_repo 기본값 vendor/yield-hermes, hermes_python, users_root, tools_dir, node)으로 바꾸십시오. hermes_python과 users_root는 기본값 없이 반드시 지정하게 하십시오.
- 샌드박스 읽기 목록의 sys.prefix/sys.base_prefix를 hermes_python의 값으로 바꾸십시오.
- 기동 잠금(asyncio.Lock 하나), 120초 대기, 502/504, 종료 시 SIGTERM 후 15초 뒤 kill을 지키십시오. 종료 처리는 템플릿 lifespan에 넣으십시오.
- 앱 시작 때 shared_runtime.require로 공용 런타임을 확인하십시오.
- 이 단계에서는 샌드박스를 none으로 두십시오.
- 템플릿 환경의 환경변수 이름 목록(값 제외)을 뽑아 dashboard에 넘길 것과 막을 것을 질문하십시오(D-14).
- shared_runtime 확인은 hermes_python으로 실행하거나 검증한 node 절대 경로를 설정으로 넘기십시오.
- 관련 테스트를 옮겨 통과시키고, TEST0001로 실제 기동과 종료를 확인해 기록하십시오. 토큰을 로그에 쓰지 마십시오.
```

### F-S11

```text
설명서 4장 S11 "샌드박스"를 하십시오.
- D-5(운영 환경) 답이 없으면 시작하지 말고 보고하십시오.
- pasta --help에 --host-lo-to-ns-lo가 있는지, bwrap이 있는지 확인하십시오.
- router.py:63-72, :111-203의 함수와 상수를 순수 함수 모듈로 그대로 옮기십시오. 옵션을 줄이지 마십시오.
- bwrap 테스트를 회사 Linux에서 실제로 돌리고 -rs로 skip 이유를 확인하십시오. skip은 통과가 아닙니다.
- R-5(shell.exec 격리 점검)는 WS 중계가 필요하므로 S12 끝에서 하십시오.
- 사내 CA, 프록시, 토큰 명령이 샌드박스 안에서도 보이는지 확인하십시오.
- 샌드박스 안에서 사내 LLM과 사내 Oracle에 닿는지 확인하십시오.
- 결과를 기록하고 보고하십시오.
```

### F-S12

```text
설명서 4장 S12 "HTTP와 WebSocket 중계"를 하십시오.
- router.py:451-514의 규칙(토큰 주입, Cookie/Origin/Authorization 제거, raw 경로와 쿼리, 별칭 5개, Content-Length 유지, GET/HEAD만 한 번 재시도, POST는 502, keep-alive 3초, WS 토큰 교체와 하위 프로토콜, 크기 제한 없음)을 모두 지키십시오.
- WS 클라이언트 라이브러리를 템플릿 환경에서 확인하고, 없으면 질문하십시오.
- 화면 서빙(router.py:426-444, yagent_ui.static_asset)은 옮기지 말고 MAPPING.md에 "화면 서빙은 React pod, D-12"로 적으십시오. 그 아래 :445-448의 dashboard 선택과 HTTP/WS 분기는 반드시 옮기십시오.
- S12 할 일 7대로 yagent_ui.py 브리지를 게이트웨이 라우트로 옮기십시오. 쿠키, Origin, PTY 검사 뒤, dashboard 중계 앞입니다. /harness/skills* 는 /api/skills* 로, /harness/mcp/servers* 는 /api/mcp/* 로 바꾸십시오. MCP 편집은 merge_mcp_edit 규칙으로 가린 비밀값을 유지하고 409, 404, 400을 지키십시오. MCP 쓰기는 사번별로 하나씩 처리하십시오. /harness/workflows/* 는 모의 응답 그대로 두고 [모의] 와 "mock": true 를 빼지 마십시오.
- 오류 응답 표(S12 할 일 5)의 상태 코드를 지키십시오. PING/PONG은 S12 할 일 3의 대체 계약을 따르십시오.
- test_router_alias.py, test_router_upstream_reset.py를 옮겨 통과시키십시오. test_yagent_ui.py의 브리지 테스트 다섯 개(:151-240)를 test_gateway_yagent_ui.py로 옮겨 통과시키십시오. check_multiuser.py 확인 여덟 줄을 실행해 기록하십시오.
```

### F-S13

```text
설명서 4장 S13 "에이전트 루프와 세션 전체 흐름"을 하십시오.
- 설명서의 check_multiuser.py 명령 다섯 줄을 실행하십시오.
- 5장 R-6~R-9를 확인하십시오.
- 실패하면 <users_root>/TEST0001/.hermes/dashboard.log와 logs/에서 원인을 찾아 기록하십시오. 로그에서 비밀값은 옮기지 마십시오.
- 설명서 S13 할 일 5의 scripts/ws_session_check.py를 만드십시오. clarify 답변 형식은 코드에서 확인하고 추측하지 마십시오.
- 결과를 기록하고 보고하십시오.
```

### F-S14

```text
설명서 4장 S14 "백그라운드 맵 작업과 중단 시 Oracle 취소"를 하십시오.
- test_run_tool.py와 test_interrupt_cancel.py를 HT로 실행하십시오.
- 확인은 S13에서 만든 scripts/ws_session_check.py로 하십시오(--turns, --interrupt-after-tool).
- 실제로 오래 걸리는 맵 요청을 보내 백그라운드 시작, 완료 알림, 맵 링크, background_report.txt를 확인하십시오(R-11).
- Oracle 조회 중 session.interrupt를 보내 cancelled 결과를 확인하십시오(R-12).
- display.background_process_notifications를 끄지 마십시오. 대기 시간 상수를 바꾸지 마십시오.
- 결과를 기록하고 보고하십시오.
```

### F-S15

```text
설명서 4장 S15 "로깅과 관측"을 하십시오.
- 게이트웨이의 log 호출을 템플릿 로거로 바꾸고 메시지 내용은 유지하십시오.
- 쿠키 값, 토큰, Oracle 설정, LLM 키, 요청 본문, 대화 내용을 로그에 남기지 마십시오.
- 템플릿 상태 확인 엔드포인트를 쿠키 없이 응답하도록 catch-all보다 앞에 두고, /api/health와 겹치지 않게 하십시오.
- 사번 dashboard 로그 수집과 회전 정책을 QUESTIONS.md에 질문으로 남기십시오(D-11).
- 설명서의 grep -c 확인을 실행해 0임을 기록하십시오. 일치한 줄을 출력하지 마십시오.
```

### F-S16

```text
설명서 4장 S16 "테스트 이식 정리"를 하십시오.
- 플러그인 테스트 7개는 옮기지 말고 vendor/yield-hermes 에서 Hermes Python으로 그대로 돌리십시오.
- 템플릿 테스트, lint, type-check가 vendor/ 를 훑지 않는지 설명서 2.7절 확인 명령으로 확인하십시오.
- 게이트웨이 테스트마다 원본 테스트 이름을 docstring에 적으십시오(부록 C.3).
- 옮기지 않은 원본 테스트와 이유를 MAPPING.md에 적으십시오.
- 두 묶음을 한 번에 돌리는 scripts/test_all.sh를 만들고 실행하십시오.
- skip 목록과 이유를 기록하십시오. Linux에서 bwrap 테스트 skip은 실패로 취급하십시오.
```

### F-S17

```text
설명서 4장 S17 "배포"를 하십시오.
- D-5, D-10, D-15 답이 없으면 시작하지 말고 보고하십시오.
- 배포 단위는 템플릿 저장소 하나와 빌드 산출물입니다. 이미지나 패키지에 vendor/yield-hermes 를 넣고, PM 환경, 버전별 공용 런타임 폴더는 배포 때 빌드하십시오. vendor/yield-hermes/tests 는 이미지에 넣지 마십시오(설명서 S17 할 일 1).
- users_root는 재배포해도 남는 위치에 두십시오.
- 게이트웨이는 워커 하나, 인스턴스 하나, 127.0.0.1(또는 프록시만 닿는 주소)에서 받게 하십시오. 샌드박스 none으로 배포하지 마십시오.
- 프록시를 거친 쿠키 위조 시험을 하고 결과를 기록하십시오.
- 배포한 환경에서 설명서 5장 수용 테스트 R-1~R-17을 모두 실행하고 결과표를 PROGRESS.md에 붙이십시오.
```

### F-0. 이어서 하기(새 세션) 프롬프트

작업 도중 세션이 끊겼거나 새 세션을 열었을 때, 또는 F-AUTO 진행이 미덥지 않아 다시 하나씩 하고 싶을 때 붙입니다. 그다음에는 평소처럼 다음 단계의 F-S<번호>를 붙입니다.

```text
당신은 Yield 수율 분석 에이전트의 백엔드를 사내 FastAPI 템플릿 구조로 옮기는 작업을 이어받습니다.

1. 설명서 <설명서 경로>/INTERNAL_BACKEND_PORTING_GUIDE.md 의 맨 앞 "바뀐 점" 절, 0장, 2.5절, 3장을 다시 읽으십시오.
2. <템플릿 경로>/docs/porting/ 의 PROGRESS.md, MAPPING.md, DECISIONS.md, QUESTIONS.md 를 읽으십시오.
3. Hermes 엔진은 <템플릿 경로>/vendor/yield-hermes 에 있어야 합니다. 없고 따로 된 yield-hermes 폴더로 진행 중이면 "F-MOVE가 먼저 필요합니다"라고 보고하고 멈추십시오.
4. 마지막으로 끝난 단계와 남은 질문을 세 줄로 보고하고 멈추십시오.

F-1의 규칙 1~6은 그대로 지킵니다.
```

### F-AUTO. 한 번에 진행하는 프롬프트 (선택)

S0부터 S17까지 사내 LLM이 스스로 진행합니다. 추천은 S0~S6을 하나씩 마친 뒤 S7부터 아래 "F-AUTO 이어서" 변형으로 넘기는 것입니다.
F-AUTO의 마지막 문단에는 빈 양식을 만드는 지시가 있으므로, 진행 기록이 이미 있는 상태에서 이 원문을 그대로 붙이지 마십시오.

```text
당신은 Yield 수율 분석 에이전트의 백엔드를 사내 FastAPI 템플릿 구조로 옮기는 코딩 에이전트입니다.

먼저 설명서 <설명서 경로>/INTERNAL_BACKEND_PORTING_GUIDE.md 를 처음부터 끝까지 읽으십시오.
특히 0장(원칙, 금지 사항, 미확정 처리, 진행 기록), 2장(방향 결정), 3장(템플릿 분석과 대응표)을 정확히 따르십시오.

작업 위치:
- 사내 FastAPI 템플릿 저장소(작업 위치, 한 프로젝트): <템플릿 경로>
- Hermes 엔진: <템플릿 경로>/vendor/yield-hermes (설명서 2.5절. S0에서 들여옴)
- 들여올 원본(bundle에서 받은 yield-hermes 클론, S0에서만 씀): <원본 경로>
- 진행 기록 폴더: <템플릿 경로>/docs/porting/

규칙:
1. 단계 프롬프트를 기다리지 않고 S0부터 S17까지(이어서 할 때는 멈춘 단계부터) 순서대로 스스로 진행합니다. 각 단계는 설명서 4장의 해당 단계와 부록 F의 F-S<번호> 지시를 스스로 읽고 따릅니다.
2. 단계마다 확인 명령을 실제로 실행하고 결과를 docs/porting/PROGRESS.md 에 부록 E 양식으로 기록합니다.
3. 모르는 값은 추측하지 않습니다. docs/porting/QUESTIONS.md 에 질문을 쓰고 멈춥니다.
4. 비밀값(비밀번호, API 키, 토큰, 쿠키 값)과 실제 사번은 출력하지도, 파일에 쓰지도 않습니다.
5. 원본 Hermes 파일(vendor/yield-hermes 안에서 yield_addons/ 밖)은 고치지 않습니다. yield_addons/ 안을 고치면 vendor/VENDOR.md 의 로컬 변경 표에 적습니다.
6. 테스트를 지우거나 skip으로 바꾸거나 기대값을 출력에 맞춰 고치지 않습니다.
7. S6의 압축 확인은 Hermes가 스스로 압축하게 두고 로그로만 판정합니다. 모델에게 직접 요약을 시키거나 요약 형식으로 판정하지 않습니다(S6 3번의 4).

다음 경우에만 멈추고 사람에게 보고합니다:
(1) QUESTIONS.md 에 사람의 답이 필요한 질문이 생겼을 때
(2) S2 대응표 승인을 기다릴 때. DECISIONS.md 에 승인이 적힐 때까지 S3로 가지 않습니다.
(3) 확인 명령이나 테스트가 실패했고 설명서 6장으로 해결하지 못했을 때
(4) S6에 필요한 사내 LLM 정보가 없을 때
(5) 배포처럼 되돌리기 어려운 작업 직전
(6) Hermes 엔진이 <템플릿 경로>/vendor/yield-hermes 가 아니라 따로 된 폴더에 있을 때. F-MOVE가 먼저 필요합니다

단계를 마칠 때마다 PROGRESS.md 에 기록하고, 한 줄로만 보고한 뒤 다음 단계로 갑니다.
F-S<번호>가 "끝나면 … 보고하고 멈추십시오"라고 하면 이 한 줄 보고로 대신하고 다음 단계로 갑니다. 단, S2의 승인 대기와 모르는 값·실패 때 멈추라는 지시는 그대로 따릅니다.
멈췄다가 내가 "계속"이라고 하면 PROGRESS.md 를 읽고 멈춘 단계부터 이어 갑니다.

처음에는 docs/porting/ 폴더와 다섯 파일(PROGRESS.md, TEMPLATE_MAP.md, MAPPING.md, QUESTIONS.md, DECISIONS.md)을 빈 양식으로 만든 뒤 S0부터 시작하십시오.
단, docs/porting/ 에 파일이 이미 있으면 새로 만들지 말고 그 기록을 읽어 멈춘 단계부터 이어서 합니다.
```

### F-AUTO 이어서. 중간부터 F-AUTO로 넘어갈 때, 세션이 끊겼을 때

S0~S6을 하나씩 마친 뒤 S7부터 F-AUTO로 넘길 때, 또는 F-AUTO로 진행하던 세션이 끊겼을 때 씁니다.
위 F-AUTO를 그대로 붙이되, 마지막 문단("처음에는 docs/porting/ 폴더와 다섯 파일을 …"으로 시작하는 두 줄) 대신 다음 문단을 넣습니다.

```text
진행 기록은 이미 있습니다. docs/porting/ 폴더를 새로 만들지 말고 PROGRESS.md, MAPPING.md, DECISIONS.md, QUESTIONS.md를 읽어 멈춘 단계부터 이어서 진행하십시오.
```

### F-MOVE. 두 폴더에서 vendor로 옮기기 (325dffe5d0 판으로 진행했을 때 필수)

템플릿 폴더와 yield-hermes 폴더를 따로 두고 S7까지 진행했으면 S8 전에 한 번 붙입니다(2.8절). `<...>`는 사람이 채웁니다. 끝나면 새 세션에서 F-0을 붙이고 S8부터 갑니다.

```text
당신은 Yield 백엔드 이식 작업을 이어받아, 따로 있던 yield-hermes 폴더를 사내 템플릿 저장소 안 vendor/yield-hermes 로 옮깁니다. 이 템플릿 저장소 하나가 한 프로젝트이고 한 배포 단위가 됩니다. 지금까지 S7까지 끝났습니다.

먼저 읽을 것:
1. 설명서 <설명서 경로>/INTERNAL_BACKEND_PORTING_GUIDE.md 의 맨 앞 "325dffe5d0 판(12월 7일 오전) 이후 바뀐 점", 0장, 2.5~2.8절, 4장 S3·S6·S7, 부록 B.2, 부록 G.
2. <템플릿 경로>/docs/porting/ 의 PROGRESS.md, MAPPING.md, DECISIONS.md, QUESTIONS.md, TEMPLATE_MAP.md.

경로:
- 템플릿 저장소(새 작업 위치): <템플릿 경로>
- 옛 yield-hermes 폴더: <옛 Hermes 경로>
- 지금 쓰는 Hermes Python(S3의 PY): <PY 경로>
- users_root(사번 폴더)를 이미 만들었으면 그 경로: <users_root 경로 또는 "없음">

규칙:
- F-1의 규칙 1~6을 지킵니다. 원본 Hermes 파일은 vendor/yield-hermes 안에서 yield_addons/ 밖의 파일입니다.
- 옛 폴더 <옛 Hermes 경로>는 지우거나 옮기거나 고치지 않습니다. 되돌릴 때 씁니다.
- 템플릿 저장소에서는 새 브랜치 porting/vendor-move 에서만 커밋합니다. push와 merge는 하지 않습니다.
- 이미 끝낸 S0~S7을 처음부터 다시 하지 않습니다. 아래 순서의 확인만 합니다.
- 번호마다 실행한 명령과 핵심 결과를 PROGRESS.md 의 "## F-MOVE vendor 이동" 블록(부록 E 양식)에 적습니다.

순서:
1. 출처 커밋 찾기. 옛 폴더에서 git log -1 --format=%H 와 git rev-parse origin/yield/original-plus-tools 를 실행합니다. 출처 커밋은 git merge-base HEAD origin/yield/original-plus-tools 의 출력입니다. 옛 폴더에 .git 이 없거나 이 명령이 실패하면 QUESTIONS.md 에 적고 멈춥니다.
2. 옛 폴더의 변경 확인. 옛 폴더에서 git diff --stat <출처 커밋> 과 git status --porcelain --untracked-files=all 을 실행합니다. yield_addons/ 밖 파일이 바뀌었으면 멈춥니다. build/, yield_results/, node_modules/, .build/, hermes_cli/web_dist/, ui-tui/dist/ 밖에 추적되지 않은 파일이 있으면 그 목록을 보고하고 멈춥니다.
3. 들여오기. 템플릿 루트에서 git switch -c porting/vendor-move 를 하고, 설명서 2.6절 "들여오기 절차" 1~5번을 <원본> 대신 옛 폴더로 실행합니다. 트리 해시 두 줄이 다르면 멈춥니다.
4. 로컬 변경 옮기기. 템플릿 루트에서 다음을 실행합니다.
   git -C <옛 Hermes 경로> diff --binary <출처 커밋> > vendor/.work/move.patch
   git apply --stat vendor/.work/move.patch
   grep -lE "(PASSWORD|API_KEY|SECRET|TOKEN)\s*[:=]\s*['\"]?[A-Za-z0-9]" vendor/.work/move.patch
   마지막 줄이 파일 이름을 출력하면 비밀값이 섞였을 수 있으므로 내용을 출력하지 말고 멈춥니다. 아니면 git apply --directory=vendor/yield-hermes vendor/.work/move.patch 로 적용합니다. 바뀐 파일을 vendor/VENDOR.md 의 로컬 변경 표에 적고 "vendor-local: S5·S6 변경 옮김" 커밋을 만듭니다. 패치가 비어 있으면 이 커밋은 만들지 않습니다.
5. venv 확인. <PY 경로>가 옛 폴더 안에 있으면 venv를 옮기지 말고, vendor/yield-hermes 에서 설명서 S3 할 일 3으로 저장소 밖 <HERMES_VENV> 에 다시 만듭니다. 옛 폴더 밖이면 그대로 두고 아래 두 줄을 실행합니다.
   (vendor/yield-hermes 에서) PY -c "import hermes_cli, oracledb, plotly, langchain_core, yaml"
   (템플릿 루트에서) PY -c "import hermes_cli; print(hermes_cli.__file__)"
   두 번째 줄의 ModuleNotFoundError는 정상입니다. 첫 줄이 실패하거나 두 번째 줄이 옛 폴더 경로를 출력하면 venv를 다시 만듭니다. 다시 만들 패키지를 받을 수 없으면(오프라인) 멈춥니다. 이 뒤로 PY는 확인을 통과한 Python입니다.
6. 빌드 산출물과 S3 완료 조건. vendor/yield-hermes 에서 설명서 S3 할 일 6(prepare_runtime.py, shared_runtime.py)을 실행합니다. 할 일 4(화면·TUI 빌드)는 없어졌습니다. 공용 런타임을 YIELD_TOOLS_DIR 같은 설정으로 저장소 밖에 두었으면 그 폴더를 그대로 씁니다. 그다음 S3 완료 조건 세 줄을 실행하고, HT yield_addons/tests -q 의 통과/실패/skip 수를 PROGRESS.md 의 S3 기준선과 비교합니다. 다르면 이유를 찾고, 모르면 멈춥니다.
7. 링크 정리. 옛 폴더를 가리키는 plugins/yield 링크를 정리합니다.
   - S6 임시 HERMES_HOME: vendor/yield-hermes 에서 설명서 S6 할 일 2의 첫 네 줄(export HERMES_HOME, mkdir, cp, ln)을 실행해 새로 만듭니다. config.yaml.template 에 S6 값이 이미 들어 있으므로 model, providers, auxiliary 는 다시 쓰지 않습니다.
   - users_root 가 있으면 <users_root>/*/.hermes/plugins/yield 링크마다 대상을 출력합니다(Linux: readlink, Windows: dir /AL). 옛 폴더를 가리키는 링크만 지웁니다. 게이트웨이가 다음 기동 때 새 경로로 만듭니다. Windows junction 은 cmd /c rmdir <링크> 로 지우고 PowerShell Remove-Item -Recurse 는 쓰지 않습니다.
8. S6 다시 확인. 7번의 HERMES_HOME 으로 설명서 S6 확인 명령을 실행합니다. 압축 시험은 S6 3번의 4)와 부록 G의 기준으로 한 번 합니다. 모델에게 직접 요약을 시키지 말고 로그로만 판정합니다. 성공 줄 세 가지와 실패 줄 없음을 PROGRESS.md 에 적습니다. 시험 뒤 threshold_tokens 와 protect_last_n 을 지웁니다.
9. S7 다시 확인. vendor/yield-hermes 에서 설명서 S7 확인 명령 네 줄을 실행합니다.
10. 템플릿 도구에서 vendor 빼기. 설명서 2.7절대로 TEMPLATE_MAP.md 에 적은 lint, format, type-check, test 도구에 vendor/ 제외를 넣습니다. 2.7절 확인 명령이 0을 출력하고, 템플릿 테스트 결과가 S1 기록과 같은지 봅니다. 템플릿 설정을 바꾼 것은 "porting: 템플릿 도구에서 vendor 제외" 커밋으로 남깁니다.
11. 기록 고치기.
    - DECISIONS.md: "<오늘 날짜> Hermes를 템플릿 안 vendor/yield-hermes 로 옮김. 방법: 파일 복사(git archive), 출처 커밋 <해시>. 결정: 2026-12-08 주인".
    - MAPPING.md, TEMPLATE_MAP.md: 옛 Hermes 경로를 vendor/yield-hermes 로 바꿉니다. 대응표에 "Hermes 엔진 코드" 행(설명서 3.2절)을 더하고, 부록 B.2의 hermes_repo, hermes_python, users_root, tools_dir, node, tui_dir 의 출처를 적습니다.
    - PROGRESS.md: 지난 블록의 옛 경로를 새 경로로 바꾸고, 바꾼 블록 끝에 "- 경로: F-MOVE에서 고침" 한 줄을 더합니다. 지난 결과 숫자는 바꾸지 않습니다.
    - 이 변경을 "porting: vendor 이동 기록" 커밋으로 남깁니다.
12. 보고하고 멈춥니다. 커밋 목록, 트리 해시 두 줄, venv를 다시 만들었는지, 6번 테스트 수 비교, 8번 압축 판정 세 줄, 9번 결과, 남은 질문을 보고합니다. 내가 확인하고 브랜치를 합칠 때까지 S8로 가지 않습니다.

다음 경우에는 그 자리에서 멈추고 보고합니다:
(1) 1번에서 출처 커밋을 찾지 못할 때
(2) 2번에서 yield_addons/ 밖 변경이나 모르는 파일이 있을 때
(3) 3번 트리 해시가 다를 때
(4) 4번 패치가 적용되지 않거나 비밀값 패턴이 보일 때
(5) 5번에서 venv를 다시 만들 수 없을 때
(6) 6번, 8번, 9번이 실패하고 설명서 6장과 부록 G.7로 풀리지 않을 때
```

---

## 부록 G. S6 압축 시험 상세

S6 3번의 4) "압축 유발"의 전체 절차입니다. 3-1(단순 대화)과 3-2(도구 한 번 호출)가 성공한 상태에서 시작합니다. 판정 기준은 S6 3번의 4)에 있습니다. 요약하면 모델에게 직접 요약을 시키지 않고, 요약 내용으로 판정하지 않고, 로그로만 판정합니다.

이 절차는 원본 커밋에서 OpenAI 호환 엔드포인트를 `company-llm` 사용자 정의 provider로 두고 끝까지 돌려 확인했습니다. 그때 압축이 연달아 두 번 커밋됐습니다(17→9, 9→5 메시지). 요약 호출은 133초와 220초가 걸렸습니다(측정).

### G.1 압축이 짧은 시험에서 잘 안 도는 이유

1. **임계값이 큽니다.** 압축은 요청 토큰이 `threshold_tokens` 이상일 때만 돕니다(`agent/context_compressor.py:3011`). 임계값은 `(context_length - max_tokens) × threshold`입니다. 512K 미만 창은 비율이 최소 0.75로 올라가고(`:2764-2768`), 64,000 토큰 아래로는 내려가지 않습니다(`:2799`, `agent/model_metadata.py:274`).
2. **`context_length`를 64,000 아래로 두면 에이전트가 뜨지 않습니다**(`agent/agent_init.py:2068`). 오류 문구에 `at least 64K context`가 들어 있습니다. 그래서 `compression.threshold_tokens`를 씁니다. 비율 임계값과 이 값 중 작은 쪽에서 압축이 돕니다(`agent/context_compressor.py:2751-2756`, `hermes_cli/config_defaults.py:589-592`).
3. **메시지가 적으면 사전 검사를 건너뜁니다.** 메시지 수가 `protect_first_n + protect_last_n + 1`(기본 3+20+1=24) 이하이고 대략 추정치가 임계값 미만이면 검사하지 않습니다(`agent/turn_context.py:456-459`). 대략 추정치에는 시스템 프롬프트와 도구 정의(약 34,000 토큰, 측정)가 빠집니다. 실제 요청이 임계값을 넘어도 이 검사에서 빠질 수 있으므로 `protect_last_n`을 4로 줄입니다.
4. **`--oneshot --resume`의 처음 몇 턴은 미뤄집니다.** 새 프로세스에는 직전 실제 사용량이 없어서 대략 추정치만으로는 압축하지 않습니다(`agent/context_compressor.py:2983-3000`). 로그는 `Skipping preflight compression: rough estimate ~N >= M is not anchored on real usage (last real provider prompt 0); deferring to the next response`입니다(`agent/turn_context_compaction.py:285-289`). 실패가 아닙니다. 같은 세션으로 턴을 1~3번 더 보냅니다.
5. **보호 구간이 크면 요약할 중간이 없습니다.** 최근 구간은 `context_length`의 2.5%를 10,000~25,000 토큰 사이로 자른 값입니다(`agent/context_compressor.py:926-927`, `:2239`). 중간 구간이 작으면 `Compression refused: compressed transcript would be larger than the original`로 거절됩니다(`agent/conversation_compression.py:3172`).

압축 요약 호출은 `call_llm(task="compression")`으로 나갑니다(`agent/context_compressor.py:3803-3809`). 이 요청에는 도구 정의가 없고, 사용자 메시지 하나만 들어갑니다. `max_tokens`도 보내지 않습니다.

### G.2 설정

S6 2번의 시험용 `HERMES_HOME`을 그대로 씁니다. `auxiliary.compression.provider: "main"`과 `auxiliary.title_generation.provider: "main"`이 이미 있어야 합니다. 아래 두 가지를 더합니다.

```yaml
model:
  provider: "company-llm"
  default: "<사내 모델 이름>"
  context_length: <사내 모델의 실제 컨텍스트 창>   # 64000 이상. 예: 128000
compression:
  threshold_tokens: <3-1의 in= 값 + 16000>       # 예: in=34200이면 50000
  protect_last_n: 4
```

3-1의 입력 토큰은 아래 명령으로 봅니다.

```sh
grep "API call #1" "$HERMES_HOME/logs/agent.log" | head -1 | grep -o "in=[0-9]*"
```

설정이 읽혔는지 확인합니다. 넣은 값이 그대로 나와야 합니다.

```sh
PY - <<'PYEOF'
from hermes_cli.config import load_config
c = load_config()
print(c["model"].get("context_length"), c["compression"]["threshold_tokens"], c["compression"]["protect_last_n"])
print(c["auxiliary"]["compression"], c["auxiliary"]["title_generation"])
PYEOF
```

### G.3 시험 글 만들기

긴 글 6개를 만듭니다. 내용은 무엇이든 됩니다. 아래 명령은 이 설명서의 일부를 잘라 씁니다. 글 하나가 대략 3,000~5,000 토큰입니다.

```sh
mkdir -p build/s6-turns
for i in 1 2 3 4 5 6; do
  { echo "아래 참고 글 ${i}번을 읽고 '읽음 ${i}'라고만 답하세요. 도구는 쓰지 마세요."; echo
    sed -n "$((i*150)),$((i*150+140))p" yield_addons/docs/INTERNAL_BACKEND_PORTING_GUIDE.md; } > build/s6-turns/t$i.txt
done
wc -c build/s6-turns/*.txt
```

### G.4 압축 유발

S6 3번의 4) "실행"의 명령을 저장소 루트에서 실행합니다. `--query-file`은 저장소 루트 기준 경로나 절대 경로로 줍니다.

- 마지막 두 질문 중 하나에서 압축이 돕니다. 압축 중에는 응답이 몇 분 걸릴 수 있습니다.
- `Messages:` 숫자가 이전보다 작아지면 압축이 커밋된 것입니다.
- 압축이 아직 안 돌았으면 같은 `--resume` 명령으로 질문을 한두 번 더 보냅니다(G.1의 4번).

### G.5 판정 명령

```sh
L="$HERMES_HOME/logs/agent.log"
grep "Preflight compression: ~" "$L" | tail -1
grep "context compression done: session=$SID" "$L" | tail -1
grep "Auxiliary compression: using" "$L" | tail -1
grep "context compression attempt telemetry" "$L" | tail -1 | grep -o '"aux_provider":"[^"]*"\|"commit_status":"[^"]*"\|"failure_class":[^,]*\|"fallback_used":[^,]*\|"main_provider":"[^"]*"'
grep "Sending response" "$L" | grep "$SID" | tail -1
grep -h "Summary generation failed\|no endpoint credentials\|Compression refused" "$HERMES_HOME"/logs/*.log   # 출력이 없어야 합니다
```

| 확인 | 기대하는 줄 | 근거 |
| --- | --- | --- |
| 압축이 시작됨 | `Preflight compression: ~N tokens >= M threshold (model <모델>, ctx <창>)` | `agent/turn_context_compaction.py:365` |
| 압축이 끝남 | `context compression done: session=<SID> messages=A->B` (B < A) | `agent/conversation_compression.py:4224` |
| 요약 호출이 사내로 감 | `Auxiliary compression: using main (<모델>) at <사내 LLM 주소>/v1` | `agent/auxiliary_client.py:7509-7511` |
| 실패나 대체 경로 없음 | `"aux_provider":"main"`, `"commit_status":"committed"`, `"failure_class":null`, `"fallback_used":false`, `"main_provider":"custom"` | `agent/conversation_compression_telemetry.py:83` |
| 압축 뒤 답이 나옴 | `[Local] Sending response (N chars) to <SID>` | |

- 이름을 붙인 사용자 정의 provider는 로그에 `provider=custom`으로 찍힙니다. `company-llm`이 아니어도 정상입니다.
- 압축이 한 턴에 두 번 연달아 돌 수 있습니다. 둘 다 `committed`면 성공입니다.
- 압축된 세션의 `state.db`에는 `[CONTEXT COMPACTION — REFERENCE ONLY]`로 시작하는 사용자 메시지가 생깁니다. 이 메시지의 내용과 형식은 판정에 쓰지 않습니다.

외부 provider로 가지 않았는지는 S6 확인 명령의 마지막 두 grep으로 봅니다.

### G.6 시험 뒤 되돌리기

1. `compression:` 블록의 `threshold_tokens`와 `protect_last_n`을 지웁니다.
2. `model.context_length`는 실제 창 크기가 확인됐으면 남기고, 아니면 지웁니다. 자동 감지가 실패하는 엔드포인트면 남깁니다(G.7의 마지막 표).
3. `PROGRESS.md`에 세션 ID, G.5의 성공 줄, 압축 전후 메시지 수를 적습니다.

### G.7 실패할 때 확인할 것

**압축이 아예 시작되지 않음.**

| 증상 | 원인 | 대처 |
| --- | --- | --- |
| `Preflight compression`도 `Skipping preflight compression`도 없음 | 메시지 수와 대략 추정치가 사전 검사 문턱 아래입니다(`agent/turn_context.py:456-459`) | `protect_last_n: 4`가 읽혔는지 확인합니다. 턴을 더 보냅니다 |
| `Skipping preflight compression: ... not anchored on real usage (last real provider prompt 0)` | 새 프로세스라 실제 사용량이 아직 없습니다(`agent/context_compressor.py:2983-3000`) | 같은 세션으로 턴을 1~3번 더 보냅니다 |
| `Skipping preflight compression: same-session cooldown active` | 직전 요약 실패 뒤 대기 시간입니다. 60, 300, 900초 순서로 늘어납니다(`agent/context_compressor.py:795`) | 이전 실패 원인을 먼저 찾고 새 세션으로 다시 시작합니다 |
| 에이전트가 뜨지 않고 `at least 64K context` 문구 | `context_length`가 64,000 미만입니다(`agent/agent_init.py:2068`) | `context_length`를 실제 값으로 둡니다. 임계값은 `threshold_tokens`로 낮춥니다 |

**요약 호출이 사내로 가지 않음.**

| 증상 | 원인 | 대처 |
| --- | --- | --- |
| `resolve_provider_client: custom/main requested but no endpoint credentials found` | `main` 경로가 주소나 키를 못 찾았습니다(`agent/auxiliary_client.py:5137`) | `key_env` 이름과 환경변수 이름이 같은지 봅니다. 샌드박스 안이면 S11의 환경 전달 목록을 봅니다 |
| `Auxiliary compression: main provider company-llm is unavailable and no fallback_chain ...` | 주 provider가 그 순간 쓸 수 없습니다(`agent/auxiliary_client.py:4635-4638`) | 3-1이 같은 시점에 되는지 먼저 봅니다 |
| `Auxiliary auto-detect: no provider available (tried: ...)` | 주 provider가 비어 있습니다(`agent/auxiliary_client.py:4660`) | `model.provider`와 `providers.company-llm`이 둘 다 있는지 봅니다 |
| `Auxiliary compression: using <main이 아닌 provider>` | `auxiliary.compression.provider`가 `main`이 아닙니다 | `main`으로 고칩니다 |

**요약 호출은 사내로 갔지만 실패함.** 아래 줄이 판정 근거입니다. 요약 본문은 보지 않습니다.

| 증상 (로그) | 원인 | 대처 |
| --- | --- | --- |
| `Summary generation failed (output hit the token cap; summary is incomplete)` | 요약 응답의 `finish_reason`이 `length`입니다(`agent/context_compressor.py:3877-3880`, `:771`). 압축 요청은 `max_tokens`를 보내지 않으므로 서버 기본 출력 한도에 걸린 것입니다. 추론 모델은 추론 토큰이 그 한도를 먹습니다 | 사내 서버의 기본 출력 한도와 추론을 끄는 방법을 묻습니다 |
| `Summary generation failed (LLM returned empty content)` | 200 응답의 `content`가 비어 있습니다(`agent/context_compressor.py:3861-3862`, `:778`) | 직접 요청을 보내 요약이 응답 JSON의 어느 필드에 오는지 봅니다 |
| `Summary generation failed with a terminal access or quota error` | 401, 403, 할당량 오류입니다(`agent/context_compressor.py:757`) | 키 권한과 할당량을 봅니다 |
| `Summary generation failed with a network/connection error` | 연결 실패입니다(`agent/context_compressor.py:764`) | 사내 CA와 프록시 환경변수를 봅니다 |
| `Context compression still streaming after 300s ... extending wait (ceiling 600s)` | 요약 호출이 느립니다(`agent/conversation_compression.py:1090`) | 실패가 아닙니다. 진행이 있으면 600초까지 기다립니다 |
| `Context compression made no progress for Ns ...; continuing without ...` | `compression.context_timeout_seconds`(기본 120초)나 `context_total_ceiling_seconds`(기본 600초)에 닿았습니다(`agent/conversation_compression.py:1309`, `hermes_cli/config_defaults.py:650-655`) | 사내 모델이 느리면 두 값을 늘립니다 |
| `Summary generation failed — inserting deterministic fallback context summary` | 요약 실패 뒤 고정 문구 요약을 넣었습니다(`agent/context_compressor.py:5298`). 대화는 이어지지만 압축된 내용은 사라집니다 | 실패로 판정합니다. 바로 앞의 실패 줄로 원인을 찾습니다 |
| `Compression refused: compressed transcript would be larger than the original` | 중간 구간이 작습니다(`agent/conversation_compression.py:3172`) | 시험 글을 더 넣습니다. `context_length`가 실제보다 크면 최근 구간이 커지므로 실제 값을 넣습니다 |
| `Reasoning is mandatory for this endpoint and cannot be disabled` 뒤 `retrying at the floor effort` | 서버가 추론 끄기를 거부해 낮은 추론 단계로 다시 보냅니다 | 재시도가 성공하면 실패가 아닙니다 |

**컨텍스트 길이 자동 감지 실패.**

| 증상 | 원인 | 대처 |
| --- | --- | --- |
| `Could not determine context length for model '<모델>' ... falling back to 256,000 tokens` | 모델 이름이 Hermes 목록에 없고 엔드포인트가 창 크기를 주지 않습니다(`agent/model_metadata.py:266-269`). 실제 창이 128K면 압축 전에 서버가 400을 돌려줍니다 | `model.context_length`에 실제 값을 넣습니다. `Preflight compression` 줄의 `ctx` 값이 실제 창과 같은지 봅니다 |
| 압축 턴에 400, 본문에 `tools`, `anyOf`, `function` | 요약 호출이 아니라 압축 뒤 본 호출입니다. 요약 요청에는 도구 정의가 없습니다(`agent/context_compressor.py:3803-3809`) | S6 5번의 "도구 정의 형식"으로 갑니다. 스키마는 직접 고치지 않습니다 |
