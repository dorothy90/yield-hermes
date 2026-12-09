# Y-Agent 화면과 Windows 앱 이식: 사내 모델에 붙여 넣을 프롬프트

사람이 사내 LLM에게 그대로 붙여 넣는 프롬프트입니다. 설명서는 `yield_addons/docs/INTERNAL_FRONTEND_PORTING_GUIDE.md`입니다. 각 프롬프트는 `text` 블록 하나입니다. `<...>` 자리만 사람이 채웁니다.

## 쓰는 순서

- **기본은 하나씩 진행입니다.** FW-1을 처음 한 번 붙입니다. 그다음 단계마다 FW-W0~FW-W8을 하나씩 붙입니다.
- 세션이 끊겼거나 새 세션을 열었으면 FW-1 대신 FW-0을 붙이고, 이어서 다음 단계의 FW-W 프롬프트를 붙입니다.
- 사내 모델이 멈추고 질문하면 `docs/porting/FRONTEND_QUESTIONS.md`의 "답" 칸을 채운 뒤 "답을 적었습니다. 이어서 하십시오."라고 말합니다. 결정이면 `FRONTEND_DECISIONS.md`에도 적습니다.
- 사내 npm 미러가 정해지지 않았으면 FW-W1, FW-W2를 건너뛰고 FW-W3으로 갈 수 있습니다. 커밋된 빌드 결과(`dist`)를 씁니다.
- 백엔드 이식은 별도 설명서(`INTERNAL_BACKEND_PORTING_GUIDE.md`)와 별도 프롬프트(F-1, F-S0~F-S17, F-0)로 진행합니다. 한 세션에 두 쪽 프롬프트를 섞지 않습니다.

채울 자리는 다음과 같습니다.

| 자리 | 뜻 |
| --- | --- |
| `<설명서 경로>` | 이 두 문서가 든 폴더. 보통 `<HERMES 루트>/yield_addons/docs` |
| `<템플릿 경로>` | 사내 FastAPI 템플릿 저장소의 맨 위 폴더(`Y-agent/`) |
| `<HERMES 루트>` | 그 안에서 Hermes 엔진이 든 폴더. 사내 구조에서는 `<템플릿 경로>/third_party/hermes` |
| `<포트>`, `<사내 Y-Agent 주소>`, `<게이트웨이 시험 주소>` | 그 단계에서 쓸 주소. 모르면 비워 두면 사내 모델이 묻습니다 |

---

## FW-1. 시작 프롬프트

```text
당신은 Y-Agent 웹 화면과 Windows 앱(Electron)을 사내 환경으로 옮기는 코딩 에이전트입니다.

먼저 설명서 <설명서 경로>/INTERNAL_FRONTEND_PORTING_GUIDE.md 를 처음부터 끝까지 읽으십시오.
특히 0장(원칙, 금지 사항, 미확정 처리, 진행 기록), 1장(구조), 2장(경로 목록), 7장(사람이 정할 것)을 정확히 따르십시오.

작업 위치:
- 사내 FastAPI 템플릿 저장소: <템플릿 경로>
- Hermes 엔진과 화면 코드가 든 폴더(HERMES 루트): <HERMES 루트>
- 화면 코드: <HERMES 루트>/yield_addons/yagent_frontend
- 진행 기록 폴더: <템플릿 경로>/docs/porting/ (백엔드 기록과 같은 폴더. 백엔드 파일은 읽기만 합니다)

규칙:
1. 한 번에 한 단계만 합니다. 내가 단계 프롬프트를 줄 때까지 다음 단계로 가지 않습니다.
2. 단계마다 확인 명령을 실제로 실행하고 결과를 docs/porting/FRONTEND_PROGRESS.md 에 설명서 부록 B 양식으로 기록합니다.
3. 모르는 값은 추측하지 않습니다. docs/porting/FRONTEND_QUESTIONS.md 에 WQ-번호로 질문을 쓰고 멈춥니다.
4. 비밀값(API 키, 토큰, 쿠키 값, npm 인증 토큰, 코드 서명 인증서와 비밀번호)과 실제 사번은 출력하지도, 파일에 쓰지도 않습니다. 시험 사번은 TEST0001, TEST0002만 씁니다.
5. 백엔드 코드(<템플릿 경로>/src/ 와 HERMES 루트 안에서 yield_addons/yagent_frontend/ 밖의 모든 파일)를 고치지 않습니다. 고쳐야 할 것 같으면 질문으로 쓰고 멈춥니다.
6. 화면 소스(harness_console/src)와 앱 코드(desktop/*.cjs)를 고치지 않습니다. 커밋된 harness_console/dist 를 덮어쓰지 않습니다.
7. 테스트를 지우거나 skip으로 바꾸거나 기대값을 출력에 맞춰 고치지 않습니다.
8. Windows PowerShell에서는 curl 대신 curl.exe 를 씁니다. 설명서 명령의 PY 는 0.6절대로 $PY 를 정의한 뒤 & $PY 로 바꿔 씁니다. py 런처를 쓰지 않습니다.
9. 같은 출처 통과를 증명하는 check_multiuser.py chat 에는 반드시 --origin <브라우저가 여는 주소> 를 붙입니다.

지금은 설명서만 읽으십시오. 그리고 docs/porting/ 에 FRONTEND_PROGRESS.md, FRONTEND_QUESTIONS.md, FRONTEND_DECISIONS.md 를 빈 양식으로 만드십시오.
FRONTEND_PROGRESS.md 맨 위에는 설명서 부록 B의 머리 양식을 채우십시오. 백엔드 진행 상황은 docs/porting/PROGRESS.md 에서 마지막으로 끝난 S 단계를 읽어 적으십시오.
그다음 설명서를 이해한 내용을 다섯 줄 이하로 요약해 보고하고 멈추십시오.
```

---

## 단계 프롬프트 (FW-W0~FW-W8)

### FW-W0

```text
설명서 3장 W0 "반입 확인과 기준선"을 하십시오.
- HERMES 루트의 실제 경로를 확인해 FRONTEND_PROGRESS.md 맨 위에 적으십시오.
- 확인 명령 1~4를 HERMES 루트에서 그대로 실행하십시오.
- .env 같은 비밀 파일은 이름만 확인하고 열지 마십시오.
- node_modules, desktop/dist, .env 가 있으면 지우지 말고 이름만 기록하고 질문으로 올리십시오.
- 빠진 파일이 있거나 connectors/data 파일 수가 6이 아니면 다른 곳에서 채우지 말고 FRONTEND_QUESTIONS.md 에 적고 멈추십시오.
- 완료 조건을 하나씩 확인해 FRONTEND_PROGRESS.md 에 기록하고 보고하십시오.
```

### FW-W1

```text
설명서 3장 W1 "의존성 설치"를 하십시오.
- 먼저 FRONTEND_DECISIONS.md 에서 WD-1(사내 npm 미러) 답을 찾으십시오. 없으면 FRONTEND_QUESTIONS.md 에 WD-1 질문을 쓰고 멈추십시오.
- 미러 인증 토큰은 내가 사용자 .npmrc 에 넣습니다. 당신은 토큰을 보거나 쓰지 마십시오. npm config get registry 로 주소만 확인하십시오.
- harness_console 에서 npm ci 만 쓰십시오. npm install 은 쓰지 마십시오.
- 실패하면 오류 코드(ENOTFOUND, E401, ENAMETOOLONG 등)와 설명서 6장의 해당 행을 보고하고 멈추십시오.
- 완료 조건(npm ci 성공, package-lock.json 변경 없음)을 기록하고 보고하십시오.
```

### FW-W2

```text
설명서 3장 W2 "빌드와 화면 테스트"를 하십시오.
- harness_console 에서 npx tsc --noEmit, npx vitest run 을 실행하십시오. vitest 의 passed, failed, skipped 수를 기록하십시오.
- 빌드는 반드시 저장소 밖 임시 폴더로 하십시오: npm run build -- --outDir <임시 폴더>\dist-check --emptyOutDir
- 인자 없는 npm run build 는 실행하지 마십시오. 커밋된 dist 를 덮어씁니다.
- 임시 빌드와 커밋된 dist 의 파일 수를 비교하고, 임시 빌드 index.html 이 가리키는 /assets/ 파일이 모두 있는지 확인하십시오. 해시 붙은 파일 이름이 다른 것은 실패가 아닙니다.
- 마지막에 git status --short -- dist 가 비어 있는지 확인하십시오.
- 실패한 테스트가 있으면 이름을 기록하고 멈추십시오. 테스트를 고치지 마십시오.
- 완료 조건을 기록하고 보고하십시오.
```

### FW-W3

```text
설명서 3장 W3 "Windows PC 로컬 시험"을 하십시오. 포트는 <포트> 를 쓰십시오.
- 먼저 docs/porting/PROGRESS.md 에서 백엔드 S3, S6 이 끝났는지 확인하십시오. 끝나지 않았으면 멈추고 보고하십시오.
- 라우터는 설명서 W3 할 일 2 의 PowerShell 명령으로 띄우십시오(--sandbox none --ui yagent). <...> 값은 백엔드 PROGRESS.md 의 S3, S5, S6 기록에서 가져오고, 기록에 없으면 질문으로 올리고 멈추십시오. LLM 키는 내가 넣습니다. 비밀값은 출력하지 마십시오.
- 확인 명령을 다른 PowerShell 창에서 그대로 실행하십시오.
- 브라우저 시험을 할 수 없으면 그 사실을 적고, 나에게 브라우저 항목(설명서 W3 할 일 4~5)을 해 달라고 요청하고 멈추십시오. 나는 결과를 FRONTEND_PROGRESS.md 에 적습니다.
- 라우터와 yagent_ui.py 를 고치지 마십시오.
- 완료 조건을 기록하고 보고하십시오. 보고에는 브라우저 개발자 도구에서 본 404 목록을 넣으십시오.
```

### FW-W4

```text
설명서 3장 W4 "React pod nginx 설정과 이미지"를 하십시오.
- 먼저 FRONTEND_DECISIONS.md 에서 WD-2(nginx 이미지, Ingress), WD-3(FastAPI 서비스 주소), WD-6(base 경로), WD-7(사번 표시) 답을 찾으십시오. 없는 것은 질문으로 올리십시오. WD-3 답이 없어도 설정 파일은 <FASTAPI_SERVICE>:<PORT> 자리표시를 둔 채 만들 수 있습니다.
- 설명서 W4 "이 단계의 전제"를 확인하십시오. WD-6 이 전용 호스트의 / 가 아니거나 WD-7 이 쿠키 원문 meta 를 허용하지 않으면, 바꿀 줄과 확인 명령을 나에게 받기 전에는 진행하지 마십시오.
- 배포 설정 폴더는 docs/porting/TEMPLATE_MAP.md 에서 찾고, 그 아래 yagent-web/ 를 만드십시오. 자리가 없으면 묻고 멈추십시오.
- 설명서 부록 A 를 한 글자도 바꾸지 말고 yagent-web/default.conf 로 복사하십시오. 바꿀 것은 <FASTAPI_SERVICE>:<PORT> 한 곳뿐입니다.
- Dockerfile 은 설명서 W4 할 일 3 예시를 따르되 기반 이미지는 WD-2 답을 쓰십시오. 빌드 컨텍스트는 <템플릿 경로> 이고 COPY 원본은 그 기준 상대 경로입니다.
- nginx -t 는 클러스터 밖에서 운영 주소를 해석하지 못해 실패합니다. 설명서 W4 할 일 4 대로 해석 가능한 주소를 넣은 시험용 사본으로 실행해 결과 두 줄을 기록하십시오.
- 중계 시험을 할 곳이 있으면 확인 명령을 모두 실행해 기대값과 비교하십시오. 없으면 "W4 중계 시험 미실시, W6에서 실행"이라고 기록하십시오.
- proxy_set_header Host $host 로 바꾸지 마십시오. CORS 헤더와 proxy_cache 를 넣지 마십시오.
- 완료 조건을 기록하고 보고하십시오.
```

### FW-W5

```text
설명서 3장 W5 "사내 FastAPI 게이트웨이 경로 확인"을 하십시오. 게이트웨이 시험 주소는 <게이트웨이 시험 주소> 입니다.
- 이 단계는 확인만 합니다. 게이트웨이 코드를 고치지 마십시오. yagent_ui.py 를 게이트웨이에 복사하지 마십시오.
- 먼저 docs/porting/PROGRESS.md 에서 백엔드 S12 가 끝났는지, FRONTEND_DECISIONS.md 에 WD-9 답이 있는지, 그 답대로 설명서 2.2절 브리지와 test_yagent_ui.py 가 백엔드 단계에 들어가 구현이 끝났는지 확인하십시오. 하나라도 아니면 멈추고 보고하십시오.
- <템플릿 경로>/src/ 에서 /harness/skills, /harness/mcp, /harness/workflows 를 grep 으로 찾아 결과를 기록하십시오.
- 확인 명령을 nginx 없이 게이트웨이 주소에 직접 실행하십시오. <rid>, <sid> 가 아직 없으면 마지막 두 줄은 W8 로 미루십시오.
- 기대값과 다른 줄이 있으면 경로, 받은 상태, 기대 상태를 FRONTEND_QUESTIONS.md 에 적고, 설명서 2.2절 표의 해당 행을 붙이고 멈추십시오.
- 완료 조건을 기록하고 보고하십시오.
```

### FW-W6

```text
설명서 3장 W6 "쿠버네티스 배포"를 하십시오. 사내 주소는 https://<사내 Y-Agent 주소> 입니다.
- 레지스트리, 네임스페이스, Ingress 제품을 모르면 질문으로 올리고 멈추십시오.
- Deployment 의 상태 확인은 GET /healthz 로 하십시오. /api/health 를 쓰지 마십시오.
- Ingress 의 WebSocket 허용과 유휴 시간 제한(3600초 이상)을 확인하고, 설정 근거를 기록하십시오. 바꿀 권한이 없으면 요청 내용을 질문으로 올리십시오.
- 배포 뒤 시험은 설명서 W6 할 일 5 대로 두 곳에서 나눠 하십시오. 쿠키를 직접 넣는 W4 확인 명령 전체는 내가 허락한 port-forward 시험 주소(http://127.0.0.1:8080)에서만 실행하십시오. 사내 주소에서는 W6 확인 명령만 실행하십시오.
- 사내 주소에서는 실제 사번 쿠키가 붙습니다. meta 값, 저장소 값, 사번을 출력하지 말고 있음/형식 일치만 True/False 로 기록하십시오.
- 쿠키 위조 시험(사내 주소로 다른 쿠키를 보내 봄)을 하고, 자기 계정으로 처리되는지 거절되는지만 기록하십시오.
- 운영 설정 문법은 pod 안에서 nginx -t 로 확인하십시오.
- React pod 이미지와 매니페스트에 비밀값을 넣지 마십시오.
- 완료 조건을 기록하고 보고하십시오.
```

### FW-W7

```text
설명서 3장 W7 "Windows 앱(Electron)"을 하십시오. 앱이 띄울 주소는 https://<사내 Y-Agent 주소>/ 입니다.
- 먼저 FRONTEND_DECISIONS.md 에서 WD-1(Electron 다운로드 미러 또는 캐시), WD-4(코드 서명), WD-5(배포와 자동 업데이트) 답을 찾으십시오. 없는 것은 질문으로 올리십시오. WD-4, WD-5 답이 없어도 서명 없는 시험 빌드는 진행할 수 있습니다.
- Windows PC 의 desktop 폴더에서 npm ci, 개발 모드(npm start), npm run build:win 순서로 하십시오.
- 운영 빌드에 ALLOW_HTTP_APP_URL=1 을 쓰지 마십시오.
- 코드 서명 값(CSC_LINK, CSC_KEY_PASSWORD)은 내가 빌드 PC 환경에 넣습니다. 당신은 값을 보거나 쓰지 마십시오.
- main.cjs, preload.cjs, electron-builder.cjs 를 고치지 마십시오.
- 만든 .exe 와 latest.yml 이름, 크기를 기록하십시오. 자동 업데이트를 쓰기로 했으면 설명서 W7 할 일 7 의 갱신 시험을, 쓰지 않기로 했으면 할 일 8 의 기록을 하십시오. 설치와 WR-12 는 다른 Windows PC 에서 하고 결과를 기록하십시오. 직접 못 하면 나에게 요청하고 멈추십시오.
- 완료 조건을 기록하고 보고하십시오.
```

### FW-W8

```text
설명서 3장 W8 "수용 테스트"를 하십시오. 사내 주소는 https://<사내 Y-Agent 주소> 입니다.
- 설명서 4장 WR-1~WR-12 를 순서대로 하십시오. W7 을 하지 않았으면 WR-12 는 "미실시"로 적으십시오.
- TEST0001, TEST0002 쿠키를 직접 넣는 시험은 port-forward 시험 주소에서만, 사내 주소에서는 내가 준비한 시험 계정 두 개로 하십시오. 사번 값은 출력하지 마십시오.
- 브라우저 항목을 직접 할 수 없으면 항목 번호와 방법을 나에게 주고 멈추십시오. 나는 결과를 FRONTEND_PROGRESS.md 에 적습니다.
- 항목마다 통과/실패와 근거(명령 출력의 핵심 줄 또는 캡처 파일 이름)를 기록하십시오.
- 실패는 먼저 설명서 5장(알려진 한계)에 있는지 보고, 있으면 "알려진 한계 N"으로 적으십시오. 없으면 6장을 보고, 그래도 원인을 모르면 질문으로 올리십시오.
- 화면이나 백엔드 코드를 고쳐 통과시키지 마십시오.
- 마지막에 WR 항목별 결과표를 보고하십시오.
```

---

## FW-0. 이어서 하기(새 세션) 프롬프트

세션이 끊겼거나 새 세션을 열었을 때 붙입니다. 그다음에는 평소처럼 다음 단계의 FW-W 프롬프트를 붙입니다.

```text
당신은 Y-Agent 웹 화면과 Windows 앱(Electron)을 사내 환경으로 옮기는 작업을 이어받습니다.

1. 설명서 <설명서 경로>/INTERNAL_FRONTEND_PORTING_GUIDE.md 의 0장, 1장, 2장, 7장을 다시 읽으십시오.
2. <템플릿 경로>/docs/porting/ 의 FRONTEND_PROGRESS.md, FRONTEND_QUESTIONS.md, FRONTEND_DECISIONS.md 를 읽으십시오.
3. 백엔드 진행 상황을 docs/porting/PROGRESS.md 에서 읽고, FRONTEND_PROGRESS.md 머리에 적힌 백엔드 단계와 다르면 머리를 고치십시오.
4. 마지막으로 끝난 W 단계, 진행 중이던 단계, 답이 없는 질문(WQ 번호)을 세 줄로 보고하고 멈추십시오.

작업 위치:
- 사내 FastAPI 템플릿 저장소: <템플릿 경로>
- HERMES 루트: <HERMES 루트>

FW-1 의 규칙 1~9 는 그대로 지킵니다.
```
