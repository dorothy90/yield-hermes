# 최근 1주일 변경 사내 이식: 사내 모델에 붙여 넣을 프롬프트 (2026-12-07 ~ 2026-12-14)

사람이 사내 LLM에게 그대로 붙여 넣는 프롬프트입니다. 형식은 `INTERNAL_FRONTEND_PORTING_PROMPTS.md`와 같습니다. 각 프롬프트는 `text` 블록 하나이고, `<...>` 자리만 사람이 채웁니다.

이 문서는 지난 1주일 동안 원본 저장소(`yield-hermes`, 브랜치 `yield/original-plus-tools`)에 들어간 커밋 중 사내에 옮길 것만 작은 단계로 나눈 것입니다. **모든 단계는 주인의 사내 저장소(Y-agent)에 적용합니다.** 원본 저장소를 새로 clone해 고치는 것이 아닙니다. 백엔드 전체를 갱신하거나 교체하는 단계는 없습니다. 단계마다 바뀐 파일만 옮깁니다.

사내에서는 GitHub에 접근하지 못할 수 있습니다. 그래서 바뀐 내용은 이 문서 안에 모두 있습니다. 단계 프롬프트에 바뀐 점의 요지를, 부록 P에 패치 원문(P1~P14)을 넣었습니다. 커밋 해시는 참고용입니다.

2026-12-16 추가: WADS 리포트 원문 표시와 글자 요약, good/bad wafer(DF_GOOD_BAD_WF) 지침(WK-S10, WK-S11, 패치 P11)와 새 사번 첫 대화의 Hermes 환영·프로필 안내 끄기(WK-S12, 패치 P12·P13). 번호는 뒤에 붙였지만 배포(WK-S8) 전에 합니다.

2026-12-18 추가: 사번 dashboard 를 기본으로 샌드박스 없이(none) 띄움(WK-S13, 패치 P14). 사내에서는 사번 간 격리가 필요 없고 쿠버네티스 파드에 bwrap 이 없을 수 있다는 주인 결정입니다. seatbelt·bwrap·auto 는 남아 있어 이름을 주면 그대로 씁니다. WK-S12 다음, 배포(WK-S8) 전에 합니다.

2026-12-21 추가: 누적 맵 집계를 matrix 하나로 합침(WK-S14). 기준 하나(group_by)와 기준 둘(matrix)로 나뉘어 있던 누적 맵 집계를 aggregate.matrix 하나로 합칩니다. 패치 파일 없이 <클론 폴더>의 원본 커밋 9ef173111e 차이로 옮깁니다. WK-S13 다음, 배포(WK-S8) 전에 합니다.

2026-12-27 추가: 예전 화면 web_console 을 지움(WK-S15). `/` 와 `/index.html` 은 Y-Agent 화면 하나만 내고, `yield_addons/web_console/`, 라우터의 `/legacy/`·`/yield-ui/*`·`--ui console` 이 없어집니다. `--ui yagent` 는 배포 스크립트 호환용으로 남고, `YIELD_UI=console` 이 남아 있어도 경고 뒤 yagent 로 시작합니다. 사내에는 이미 없을 수 있어 먼저 읽기만 하고 있는 것만 지웁니다. 패치 파일 없이 할 일 목록(원본 커밋 b021aa2d5d)으로 옮깁니다. WK-S14 다음, 배포(WK-S8) 전에 합니다.

2026-12-27 추가: Oracle 조회 최적화, 공정명 양표기, PT2H 지원, 테스트 정리(WK-S16). 기간 리포트가 큰 웨이퍼 테이블을 두 번만 읽고, 최신 측정일은 새 도구 get_latest_measurement 로 답합니다. 공정명이 'PT1H' 로 저장된 행과 'PT1H TEST' 로 저장된 행을 같은 검사로 찾습니다(PT1C, PT2H 동일). PT2H 는 표시 항목이 있는 제품만 리포트·표에 자동으로 들어갑니다. 패치 파일 없이 <클론 폴더>의 원본 커밋 ea732de8b6, 327b2a7311 차이로 옮깁니다. WK-S15 다음, 배포(WK-S8) 전에 합니다.

2026-12-28 추가: memory·delegation 툴셋 활성화 및 기존 사번 홈 보정(WK-S17). 설정 템플릿의 platform_toolsets.cli·api_server 에 memory, delegation 을 켜서 memory·delegate_task 도구가 모델에 갑니다. 이미 만들어진 사번 홈은 도구 목록이 직전 기본 목록과 정확히 같을 때만 새 목록으로 바꾸고, 직원이 직접 고친 목록은 그대로 둡니다. 패치 파일 없이 <클론 폴더>의 원본 커밋 441c63a271 차이로 옮깁니다. WK-S16 다음, 배포(WK-S8) 전에 합니다.

2026-12-28 추가: 웨이퍼 맵 갤러리 필터·표시 수정(WK-S18). LOT 이 여럿이면 모든 LOT 의 PNG 를 3열 타일로 보이고 누르면 확대합니다. 매트릭스 결과는 매트릭스를 처음부터 엽니다. 채팅 본문의 맵 PNG 는 "<제목> · 갤러리에서 보기" 버튼으로 바꿔 중복을 없앱니다. 갤러리에 넣을지는 도구 이름 대신 아티팩트 kind(wafer-map, matrix)로 정해서, 새로 만드는 분석 리포트의 주차별 BIN 누적 맵도 갤러리에 나옵니다. 패치 파일 없이 <클론 폴더>의 원본 커밋 901d0c4cbf, a9cc5e9763 차이로 옮기고 dist 는 사내에서 다시 빌드합니다. WK-S17 다음, 배포(WK-S8) 전에 합니다.

2026-12-29 추가: 웨이퍼 맵 갤러리 A/B/C 보기 전환 모드(WK-S19). 대화 아래에 항상 펼쳐져 있던 갤러리를 A 서랍(기본값), B 분할, C 비교 가운데 골라 봅니다. 입력창 위 버튼이나 주소 /?gallery=a|b|c 로 바꾸고, 버튼으로 고른 방식은 브라우저에 저장됩니다. 갤러리에 무엇이 들어가는지는 WK-S18 과 같습니다. 화면만 바뀝니다. 패치 파일 없이 <클론 폴더>의 원본 커밋 7f662a4b25 차이로 옮기고 dist 는 사내에서 다시 빌드합니다. WK-S18 다음, 배포(WK-S8) 전에 합니다.

2026-12-29 추가: execute_code 이미지 자동 수거와 plt.show() 자동 저장(WK-S20). 모델이 execute_code 로 사번 작업 폴더에 저장한 PNG·JPEG 를 아티팩트로 공개하고, 최종 답변에 빠진 그림은 답변 끝에 붙입니다. plt.show() 는 outputs/figure_*.png 로 저장되어 같은 방법으로 보입니다. 기존 사번 홈의 config.yaml 에는 라우터가 terminal.env_passthrough 의 MPLBACKEND 를 한 번 더합니다. 백엔드만 바뀌고 dist 는 그대로입니다. 패치 파일 없이 <클론 폴더>의 원본 커밋 a9ad5f6ff9 차이로 옮깁니다. WK-S19 다음, 배포(WK-S8) 전에 합니다.

2026-12-30 추가: 불량 웨이퍼 메뉴(WK-S21). 채팅에서 등록한 불량 웨이퍼를 왼쪽 메뉴 "불량 웨이퍼"에서 불량 이름별로 모아 봅니다. 웨이퍼별 맵·수율·불량 수를 보고, 이름 변경·삭제·등록 해제를 하고, 새 대화로 분석을 시작합니다. 백엔드와 화면이 함께 바뀝니다. 패치 파일 없이 <클론 폴더>의 원본 커밋 65a648364e 차이로 옮기고 dist 는 사내에서 다시 빌드합니다. 실제 Oracle 연결에서는 아직 확인하지 않았으므로 사내에서 확인합니다. WK-S20 다음, 배포(WK-S8) 전에 합니다.

2026-12-30 추가: 메인 채팅 폭 확장(WK-S22). 글과 입력창은 740px 에서 860px 로 넓히고, 표·리포트·본문 이미지는 가운데 정렬로 최대 1200px 까지 넓힙니다. 화면이 좁으면 채팅 영역에 맞춰 줄어듭니다. CSS 파일 두 개만 바뀌고 백엔드 변경은 없습니다. 패치 파일 없이 <클론 폴더>의 원본 커밋 8c7e870b3b 차이로 옮기고 dist 는 사내에서 다시 빌드합니다. 실제 execute_code 로 만든 이미지와 데스크톱 앱에서는 아직 확인하지 않았습니다. WK-S21 다음, 배포(WK-S8) 전에 합니다.

2026-12-31 추가: 웨이퍼별 맵 보기와 설정 메뉴(WK-S23). 맵을 LOT별로 나누지 않고 웨이퍼 한 장을 타일 하나로 보이며, 500장이 넘어도 24장씩 넘겨 봅니다. 보기 방식은 서랍(기본값)과 답변 안에서 보기 두 가지로 줄고, 왼쪽 메뉴 아래의 새 "설정" 창에서 고릅니다. 설정 창에서는 모델, 말투와 개인 지침, 기억, 긴 대화 요약, 작업 위임, 명령 실행 승인도 사번별로 바꿉니다. 고를 수 있는 모델은 운영자가 새 파일 yield_addons/model_choices.yaml 에 적습니다. WK-S4(LOT별 PNG)와 WK-S19(A/B/C 보기)의 동작을 대체합니다. 백엔드와 화면이 함께 바뀌며 라우터를 다시 시작해야 반영됩니다. 패치 파일 없이 <클론 폴더>의 원본 커밋 3810859a2e 차이로 옮기고 dist 는 사내에서 다시 빌드합니다. 실제 모델 대화로 확인하지 못한 항목은 WK-S23 에 적었습니다. WK-S22 다음, 배포(WK-S8) 전에 합니다.

2026-12-31 추가: 도메인 용어집에 팹아웃 자재와 웨이퍼 테스트 기준 오늘(WK-S24). "팹아웃 자재"(fabout, fab out)는 웨이퍼 테스트가 찍힌 웨이퍼를 뜻하고, 어느 검사인지 되묻지 않고 검사별로 찾습니다. 웨이퍼 테스트 질문의 "오늘"은 전날 07:00부터 오늘 07:00 전까지(KST)입니다. 지침 파일 domain-notes.md 하나만 바뀌고 코드와 dist 는 그대로입니다. 이 파일은 플러그인이 시작할 때 한 번만 읽으므로 라우터와 사번 dashboard 를 다시 시작해야 반영됩니다. 패치 파일 없이 WK-S24 안에 넣은 원본 커밋 a66c407f8d 차이로 옮깁니다. WK-S23 다음, 배포(WK-S8) 전에 합니다.

2026-12-31 추가: 웨이퍼 테스트의 모든 날짜에 07시 기준(WK-S25). WK-S24 의 "오늘" 기준을 어제, 특정일, 기간으로 넓힙니다. 날짜 D 는 D-1 일 07:00부터 D 일 07:00 전까지(KST)이고, 12/27 은 12/26 07:00 ~ 12/27 07:00 입니다. WK-S24 에서 빠진 DF_GMS_YIELD_WEEKLY 행 정의도 되살립니다. 지침 파일 domain-notes.md 하나만 바뀌고 코드와 dist 는 그대로입니다. 기간 리포트 등 일부 도구는 아직 자정 기준이며 그 목록을 WK-S25 에 적었습니다. 라우터와 사번 dashboard 를 다시 시작해야 반영됩니다. 패치 파일 없이 WK-S25 안에 넣은 원본 커밋 a007e74b1c 차이로 옮깁니다. WK-S24 다음, 배포(WK-S8) 전에 합니다.

2026-12-31 추가: 학습 승인(WK-S26). 꺼 두었던 자동 학습을 다시 켜되, 스킬은 직원이 새 "설정 > 학습 승인"에서 승인해야 저장됩니다. 개인 선호(memory)는 바로 저장하고 curator 는 계속 끕니다. 기존 사번 홈은 dashboard 를 시작할 때 한 번 새 정책으로 바뀝니다. 자동 학습을 켜지 말라던 백엔드 설명서 문장과 test_auto_learning_off.py 를 대체합니다. 백엔드와 화면이 함께 바뀌며 라우터와 사번 dashboard 를 다시 시작해야 반영됩니다. 패치 파일 없이 WK-S26 안에 넣은 원본 커밋 797d198ea0 차이로 옮기고 dist 는 사내에서 다시 빌드합니다. WK-S25 다음, 배포(WK-S8) 전에 합니다.

2026-12-31 추가: 지침을 핵심과 스킬 3개로 분리(WK-S27). 매 턴 들어가는 domain-notes.md 를 9,391자에서 2,518자로 줄이고, 테이블 상세를 yield 스킬 3개(prb-yield-data, wads-reports, lot-history-legend)로 옮깁니다. 빠진 사실은 없습니다. 스킬 폴더 3개를 함께 옮겨야 합니다. dist 변경은 없습니다. 라우터와 사번 dashboard 를 다시 시작해야 반영됩니다. 패치 파일 없이 WK-S27 안에 넣은 원본 커밋 d871624135 차이로 옮깁니다. WK-S26 다음, 배포(WK-S8) 전에 합니다.

2026-12-31 추가: 맵 도구 인자 혼선 방지(WK-S28). 백그라운드 맵 작업이 다른 대화가 남긴 인자 파일로 실행되던 문제를 막습니다. 인자를 --args 한 줄 JSON 으로 명령에 넣고, 이름이 같은 다른 파일이 둘이면 거절합니다. 잘못된 시각 형식을 거절하고, 맵 결과마다 적용한 조건을 적습니다. dist 변경은 없습니다. 라우터와 사번 dashboard 를 다시 시작해야 반영됩니다. 패치 파일 없이 WK-S28 안에 넣은 원본 커밋 23fb4c51e9 차이로 옮깁니다. WK-S27 다음, 배포(WK-S8) 전에 합니다.

2027-01-02 추가: 설정 화면 정리(WK-S29). 설정 창의 배치, 여백, 색만 바꿉니다. 말투와 관련 설정을 묶음으로 모으고, 학습 승인 카드의 버튼을 한 줄에 두고, 개인 지침 입력칸을 3줄로 줄이고, 모바일 배치를 고칩니다. 동작, 문구, 저장하는 값, API 는 그대로입니다. 화면만 바뀌고 백엔드 변경은 없습니다. 패치 파일 없이 WK-S29 안에 넣은 원본 커밋 fc44a7f83f 차이로 옮기고 dist 는 사내에서 다시 빌드합니다. WK-S28 다음, 배포(WK-S8) 전에 합니다.

## 쓰는 순서

- WK-1을 처음 한 번 붙입니다. 그다음 아래 순서로 하나씩 붙입니다. 이 문서에 적힌 순서와 같습니다.
  WK-S1 → WK-S2 → … → WK-S7 → WK-S10 → WK-S11 → WK-S12 → WK-S13 → WK-S14 → WK-S15 → WK-S16 → WK-S17 → WK-S18 → WK-S19 → WK-S20 → WK-S21 → WK-S22 → WK-S23 → WK-S24 → WK-S25 → WK-S26 → WK-S27 → WK-S28 → WK-S29 → WK-S8 → WK-S9
- 세션이 끊겼으면 WK-1 대신 WK-0을 붙이고 다음 단계 프롬프트를 이어서 붙입니다.
- 사내 모델이 멈추고 질문하면 `docs/porting/WEEK_QUESTIONS.md`의 "답" 칸을 채운 뒤 "답을 적었습니다. 이어서 하십시오."라고 말합니다.
- 이 문서와 부록 P는 사내 모델이 읽을 수 있는 곳(예: `<설명서 경로>`)에 둡니다. 사내 모델은 WK-S1에서 부록 P의 패치 블록을 명령 하나로 파일에 뽑아 씁니다.
- 기존 이식(백엔드 F-S 단계, 프론트 FW-W 단계)과 같은 세션에서 섞지 않습니다.

채울 자리는 다음과 같습니다.

| 자리 | 뜻 |
| --- | --- |
| `<사내 저장소>` | 주인의 사내 Y-agent 저장소 맨 위 폴더. `src/`(회사 FastAPI 게이트웨이), `third_party/hermes`(엔진과 yield 플러그인), 배포 설정이 들어 있음 |
| `<HERMES 루트>` | 그 안의 엔진 폴더. 보통 `<사내 저장소>/third_party/hermes`. 사내에서 다른 이름(예: `vendor/yield-hermes`)을 쓰면 그 경로 |
| `<클론 폴더>` | 주인이 `git clone --branch yield/original-plus-tools https://github.com/dorothy90/yield-hermes <클론 폴더>` 로 사내 저장소 밖 별도 폴더에 받아 둔 원본. 읽기 전용 참고용이며 고치지 않음 |
| `<설명서 경로>` | 이 문서가 든 폴더. 보통 `<클론 폴더>/yield_addons/docs` |
| `<사내 Y-Agent 주소>` | 화면 확인에 쓸 사내 주소. 모르면 비워 두면 사내 모델이 묻습니다 |

## 커밋 분류

`git log --since='7 days ago'`의 13개 커밋입니다(오래된 것부터). 맨 아래 `bf8e9fc46f`, `71a69962cd`는 이 문서를 처음 쓴 뒤 더한 수정입니다. 분류는 Claude와 Codex가 따로 매기고 맞춰 본 결과입니다.

| 커밋 | 바꾼 것 | 분류 | 이번 문서 | 이유 또는 단계 |
| --- | --- | --- | --- | --- |
| `9f828a03e6` | 백엔드 설명서 S6 압축 시험을 로그 판정으로, 부록 G | 테스트·문서만 | 뺌 | 설명서는 문서로 전달. 백엔드 설명서 "바뀐 점" 표에 있음 |
| `8fc81d0259` | 백엔드 설명서를 템플릿 안 엔진 폴더 구조로, F-MOVE | 테스트·문서만 | 뺌 | 같음 |
| `5210ad66dd` | Y-Agent 웹 화면과 Windows 앱을 가져와 백엔드에 맞춤 | 웹·앱 | 뺌 | 프론트 설명서와 FW-W0~W8이 이미 다룸. FW는 최신 `dist`(WK-S6 뒤)로 진행 |
| `b2479aef21` | 답변 중 보낸 질문이 전송되지 않던 화면 버그 | 웹·앱 | 뺌 | 위와 같음. 최신 `dist`에 들어 있음 |
| `0d4f183418` | 웨이퍼 bin 맵을 fail 이름(PRMT_NM)으로 색칠, 범례 | yield 플러그인 | 넣음 | WK-S2 (P1) |
| `40ffd7b65d` | 프론트 이식 설명서와 FW 프롬프트 | 테스트·문서만 | 뺌 | 문서 |
| `b4ed4751af` | 백엔드 S12 화면 브리지, 프론트 WD-9 정리 | 테스트·문서만 | 뺌 | 문서 |
| `c4a9283e83` | 불량 wafer 묶음을 아이템으로 저장, `wafer_item_id`로 다시 그림 | yield 플러그인 | 넣음 | WK-S3 (P2) |
| `44532a136f` | 엔진에서 안 쓰는 기능 대량 삭제 | 사내와 무관(일부 yield) | 일부 | 삭제는 뺌. yield 설정 템플릿 도구 목록·칸반 감시 끔, 사번 홈 `.no-bundled-skills`만 WK-S7 (P8) |
| `3a9519541b` | 2차 대량 삭제(언어, 플러그인, CI, web, ui-tui), dashboard를 `serve`로 | 사내와 무관(일부 yield) | 뺌 | 엔진 삭제와 묶인 변경. yield 쪽(설치 extra, pytest 분리, `serve` 전환)은 백엔드 설명서 "바뀐 점" 표 S3 행이 이미 다룸 |
| `dd74c3fc81` | 공용 런타임에 npm·uv도 설치(npx·uvx MCP) | yield 플러그인(런타임) | 넣음 | WK-S7 (P7) |
| `aa8ed1ab34` | 맵 PNG를 lot마다 5×5 한 장, 답변 본문에 그림으로 | yield 플러그인 + 웹 | 넣음 | WK-S4 (P3), WK-S6 (P5) |
| `c6b7c21486` | 맵 PNG 제목에 이름표·검사, 본문 맵 그림 폭을 같게 | yield 플러그인 + 웹 | 넣음 | WK-S5 (P4), WK-S6 (P6) |
| `0a94e017e1` | 한글 글꼴(나눔고딕, OFL)을 플러그인에 넣어 PNG 제목 이름표를 항상 그림 | yield 플러그인 | 넣음 | WK-S5 (P9 + 글꼴 파일 반입) |
| `bf8e9fc46f`, `71a69962cd` | 분해형(NFD) 한글 이름표를 조합형(NFC)으로 바꿔 PNG 제목에 □ 대신 글자를 그림 | yield 플러그인 | 넣음 | WK-S5 (P10) |
| `161ef6259a` | WADS 리포트 원문 표시 도구 `get_wads_reports`, HTML 정제(`wads_html.py`), WADS 전용 CSP | yield 플러그인 | 넣음 | WK-S11 (P11) |
| `52f124f95d` | behavior.md·domain-notes.md에 WADS 지침 한 줄씩 | yield 플러그인 | 넣음 | WK-S11 (P11) |
| `d9df7f7fd3` | `get_wads_reports`가 표시한 리포트마다 원문 글자(제목, 표 행, 그림 설명)를 결과 표 `text` 열로 모델에 줌(리포트당 3,000자, 호출당 15,000자) | yield 플러그인 | 넣음 | WK-S11 (P11) |
| `42804822b6` | `get_wads_reports` 시각은 KST 벽시계만(오프셋 없음·+09:00), Z 등 다른 오프셋은 검증 오류 | yield 플러그인 | 넣음 | WK-S11 (P11) |
| `d79d522339` | WADS 지침: domain-notes.md에 `DF_GOOD_BAD_WF` 정의, behavior.md에 good/bad 조인, 맵 직접 호출, PNG 'M lot 중 N lot', 경로 금지, END_TM 기간, 요약은 text 값만, 0건 재확인 | yield 플러그인 | 넣음 | WK-S11 (P11) |
| `bb3340c5dc` | 엔진 설정 `onboarding.first_contact: off`(첫 메시지 안내를 붙이지 않음) | 엔진(작은 패치) | 넣음 | WK-S12 (P12). 엔진 테스트 `tests/agent/test_onboarding.py` 변경은 뺌 |
| `47cb2dcf93` | 설정 템플릿과 router.py가 사번 홈에 `first_contact: off` | yield 플러그인 | 넣음 | WK-S12 (P13) |
| `988c7aa948` | router.py `--sandbox`(`YIELD_SANDBOX`) 기본값 `auto` → `none`, none 경고 문구에서 `LOCAL TEST MODE` 뺌 | yield 플러그인 | 넣음 | WK-S13 (P14). README·PORTING·백엔드/프론트 설명서 문장 수정은 문서라 뺌 |
| `9ef173111e` | 누적 맵 집계를 `aggregate.matrix` 하나로 합침(`group_by`·`group_oper` 제거, `matrix.columns` 생략 가능, rows 만 주면 그룹별 맵), 화면의 누적 맵 데이터·갤러리와 `dist` | yield 플러그인 + 화면 | 넣음 | WK-S14 (패치 없이 `<클론 폴더>`의 차이로 옮김) |
| `b021aa2d5d` | 예전 화면 web_console 제거(`yield_addons/web_console/` 삭제, router.py 의 `UI_DIST`·`/legacy`·`/legacy/`·`/yield-ui/*`·console 분기·`Router.ui` 제거, `--ui` 는 `yagent` 하나로 호환 유지, `YIELD_UI=console` 은 경고 후 yagent), 테스트 두 파일, README·PORTING | yield 플러그인 + 화면 | 넣음 | WK-S15 (패치 없이 할 일 목록으로, 사내에 있는 것만) |
| `ea732de8b6` | Oracle 문장별 로그, 기간 리포트 SQL 을 기간 시작 이후로 좁혀 두 번만 읽음, `get_latest_measurement` 도구(60초 캐시), 제품 목록을 `DF_ALL_PARA_PRB` 에서 읽음(5분 캐시), 공정명 양표기(`process_names.py`), PT2H 리포트·표·맵, domain-notes.md, 새 테스트 다섯 파일 | yield 플러그인 | 넣음 | WK-S16 (패치 없이 `<클론 폴더>`의 차이로 옮김). README 문장 수정은 문서라 뺌 |
| `327b2a7311` | 겹치는 테스트 정리(테스트 아홉 파일) | 테스트·문서만 | 넣음 | WK-S16 (같은 방법) |
| `441c63a271` | 설정 템플릿 platform_toolsets.cli·api_server 에 memory·delegation 추가, router.py 가 직전 기본 목록과 같은 기존 사번 홈만 새 목록으로 보정(PREVIOUS_TOOLSETS), 새 테스트 test_memory_delegation_on.py | yield 플러그인 | 넣음 | WK-S17 (패치 없이 `<클론 폴더>`의 차이로 옮김) |
| `901d0c4cbf` | 갤러리 판정(`is_wafer_map`)을 도구 이름 대신 아티팩트 kind(wafer-map, matrix) 기준으로 바꿈, 분석 리포트의 주차별 BIN 누적 맵에 kind='wafer-map', 테스트 두 파일 | yield 플러그인 | 넣음 | WK-S18 (패치 없이 `<클론 폴더>`의 차이로 옮김). README 문장 수정은 문서라 뺌 |
| `a9cc5e9763` | 갤러리에 모든 LOT 의 PNG 를 3열 타일로 보이고 확대, 매트릭스 기본 열림, 채팅 본문의 맵 PNG 를 갤러리 버튼으로 바꿈, 테스트 다섯 파일과 `dist` | 화면 | 넣음 | WK-S18 (같은 방법, `dist` 는 사내에서 다시 빌드) |
| `7f662a4b25` | 갤러리 보기 방식 A 서랍(기본값)·B 분할·C 비교 전환(버튼, `/?gallery=`, localStorage `yagent_gallery_mode`), 입력창 위 요약 막대, 맵 두 장 나란히 비교, 새 테스트 세 파일과 도우미, `dist` | 화면 | 넣음 | WK-S19 (같은 방법, `dist` 는 사내에서 다시 빌드) |
| `a9ad5f6ff9` | `execute_code` 실행 중 작업 폴더에 저장된 PNG·JPEG 를 아티팩트로 공개하고 답변 끝에 붙임(`code_images.py`, 훅 네 개), `plt.show()` 를 PNG 로 저장하는 matplotlib 백엔드(`mpl/yield_mpl_backend.py`), router.py·start_dashboard.sh 의 `MPLBACKEND`·`PYTHONPATH`, 설정 템플릿과 기존 사번 홈의 `terminal.env_passthrough`, JPEG 화면 표시, 새 테스트 test_code_images.py | yield 플러그인 | 넣음 | WK-S20 (패치 없이 `<클론 폴더>`의 차이로 옮김). `dist` 변경 없음. README 문장 수정은 문서라 뺌 |
| `65a648364e` | 왼쪽 메뉴 "불량 웨이퍼"(목록·검색·맵 타일·확대·이름 변경·삭제·등록 해제·채팅으로 분석), `/wafer-items` API 5개, 웨이퍼별 맵 요약과 사번 홈 캐시(`wafer_item_maps.py`), 등록 시각 `created_at` 열, 새 테스트 다섯 파일과 도우미, `dist` | yield 플러그인 + 화면 | 넣음 | WK-S21 (패치 없이 `<클론 폴더>`의 차이로 옮김, `dist` 는 사내에서 다시 빌드) |
| `8c7e870b3b` | 메인 채팅의 글·입력창 폭 860px, 표·리포트·본문 이미지 폭 최대 1200px(`web.css`), 740px 덮어쓰기 제거(`yuri.css`), `dist` | 화면 | 넣음 | WK-S22 (패치 없이 `<클론 폴더>`의 차이로 옮김, `dist` 는 사내에서 다시 빌드) |
| `3810859a2e` | 웨이퍼별 맵 타일(24장씩 쪽 나눔, 확대, 서랍·답변 안에서 보기), LOT별 나눔 제거, 25장씩 이어 그린 PNG, `/results/{id}/wafers` API 와 `wafer_tiles.py`, 설정 메뉴(`Settings.tsx`), `/harness/settings/models` 와 운영자용 `model_choices.yaml`, 새 사번 홈의 `delegation.max_concurrent_children: 3`, 새 테스트, `dist` | yield 플러그인 + 라우터 화면 브리지 + 화면 | 넣음 | WK-S23 (패치 없이 `<클론 폴더>`의 차이로 옮김, `dist` 는 사내에서 다시 빌드). WK-S4, WK-S19 의 동작을 대체 |
| `a66c407f8d` | domain-notes.md에 용어집 추가: 팹아웃 자재(웨이퍼 테스트가 찍힌 웨이퍼, 검사를 되묻지 않고 검사별로 조회), 웨이퍼 테스트 기준 오늘(전날 07:00 ~ 오늘 07:00 KST). 10,000자 상한 때문에 겹치는 문장과 편집자용 절을 뺌 | yield 플러그인(지침) | 넣음 | WK-S24 (패치 없이 단계 안에 넣은 차이로 옮김). `dist` 변경 없음 |
| `a007e74b1c` | domain-notes.md의 07시 기준을 웨이퍼 테스트 질문의 모든 날짜로 넓힘(날짜 D = D-1일 07:00 ~ D일 07:00 KST), 시간대 항목 수정, `DF_GMS_YIELD_WEEKLY` 행 정의 복원. 10,000자 상한 때문에 용어집 문장을 줄임 | yield 플러그인(지침) | 넣음 | WK-S25 (패치 없이 단계 안에 넣은 차이로 옮김). `dist` 변경 없음 |
| `797d198ea0` | 자동 학습(`background_review`)을 다시 켜고 모든 스킬 쓰기를 승인 대기로 둠, "설정 > 학습 승인" 탭과 배지, `/learning/pending` API(목록·승인·거절), 스킬 폴더 직접 쓰기 차단(`learning_guard.py`), 기존 사번 홈 이전(router.py), behavior.md 한 줄, 새 테스트 세 파일, `test_auto_learning_off.py` 삭제, `dist` | yield 플러그인 + 화면 | 넣음 | WK-S26 (패치 없이 단계 안에 넣은 차이로 옮김, `dist` 는 사내에서 다시 빌드) |
| `d871624135` | domain-notes.md를 매 턴 핵심(2,518자)으로 줄이고 테이블 상세를 플러그인 스킬 3개(`plugins/yield/skills/`)로 옮김, 스킬 등록(`_register_skills`), check_discovery.py 보고 항목, 사실 보존 테스트 | yield 플러그인(지침) | 넣음 | WK-S27 (같은 방법, 스킬 폴더 3개 복사). `dist` 변경 없음 |
| `23fb4c51e9` | 백그라운드 맵 명령을 `--args '<JSON>'` 한 줄로, 상대 이름 `--args-file`의 두 폴더 조회와 겹침 거절, 보고서 `args:`·`applied:` 줄, 시각 형식 오류 안내, 맵 요약의 조건 한 줄, 새 테스트 두 파일, README·PORTING·백엔드 설명서 | yield 플러그인 | 넣음 | WK-S28 (같은 방법). `dist` 변경 없음 |
| `fc44a7f83f` | 설정 창의 배치·여백·색 정리(`Settings.css`, `Settings.tsx`, `settings-controls.tsx`): 분류 아이콘, 설정 묶음, 말투 목록, 학습 승인 카드, 개인 지침 입력칸 3줄, 모바일 배치. 테스트 선택자 1개, `dist`. 동작 변경 없음 | 화면 | 넣음 | WK-S29 (패치 없이 단계 안에 넣은 차이로 옮김, `dist` 는 사내에서 다시 빌드) |
| (저장소 밖) | `DF_WADS_REPORT` 더미 HTML 적재 스크립트 | 개발용 더미 데이터 | 뺌 | 사내 테이블에는 실제 데이터가 있음. WK-S10에서 테이블 구조만 확인 |

두 분류가 달랐던 곳: Codex는 `5210ad66dd`·`b2479aef21`을 이식 대상으로, `3a9519541b`의 `serve` 전환·`shared_runtime.py`·설치 extra를 반영 대상으로 봤습니다. 이 문서는 앞의 둘을 기존 FW 단계에 맡기고, `3a9519541b`는 엔진 삭제와 묶여 있고 백엔드 설명서 변경표가 이미 다뤄서 뺐습니다. `dd74c3fc81`은 그 커밋 위에서 만든 것이라, P7은 설치 반복문만 `3a9519541b` 이전 파일에 맞춰 다시 뽑았습니다.

`src/`(회사 FastAPI 게이트웨이)를 고치는 단계는 없습니다. 예외는 WK-S13 3번 하나입니다. 사내 게이트웨이가 router.py 대신 사번 프로세스를 띄우면, 그 샌드박스 기본값(설정·환경변수)만 `none`으로 바꿉니다(코드는 지우지 않음). 바뀐 곳은 `<HERMES 루트>/yield_addons` 안, 프론트 파드가 내주는 `dist`, 그리고 WK-S12의 P12가 고치는 `<HERMES 루트>` 안 엔진 파일 두 개(`agent/onboarding.py`, `hermes_cli/config_defaults.py`)입니다. 배포(WK-S8)는 기존 배포 절차로 바뀐 파일이 이미지에 들어가게 하는 것뿐이고, 주인 승인 뒤에 합니다.

---

## WK-1. 시작 프롬프트

```text
당신은 원본 yield-hermes 저장소의 최근 1주일 변경을 주인의 사내 저장소로 옮기는 코딩 에이전트입니다.

먼저 <설명서 경로>/INTERNAL_PORTING_PROMPTS_WEEK_2026-12-14.md 를 처음부터 끝까지 읽으십시오. "커밋 분류" 표와 부록 P를 특히 보십시오.

작업 위치:
- 사내 저장소: <사내 저장소> (src/ 는 회사 FastAPI 게이트웨이, third_party/hermes 는 엔진과 yield 플러그인)
- HERMES 루트: <HERMES 루트>
- 진행 기록 폴더: <사내 저장소>/docs/porting/

규칙:
1. 모든 변경은 사내 저장소 안 파일에 합니다. 원본 저장소를 직접 clone하거나 내려받지 않습니다. 주인이 받아 둔 <클론 폴더>는 읽기만 합니다. 외부 인터넷 접근이 필요하면 멈추고 묻습니다.
2. 백엔드 전체를 갱신하거나 교체하지 않습니다. 단계가 지정한 파일만 바꿉니다. <사내 저장소>/src/ 는 고치지 않습니다(예외: WK-S13 3번의 게이트웨이 샌드박스 기본값 한 곳).
3. 한 번에 한 단계만 합니다. 내가 다음 단계 프롬프트를 줄 때까지 다음 단계로 가지 않습니다. 단계 순서는 WK-S1~WK-S7, WK-S10, WK-S11, WK-S12, WK-S13, WK-S14, WK-S15, WK-S16, WK-S17, WK-S18, WK-S19, WK-S20, WK-S21, WK-S22, WK-S23, WK-S24, WK-S25, WK-S26, WK-S27, WK-S28, WK-S29, WK-S8, WK-S9 입니다.
4. 패치는 WK-S1 에서 명령으로 뽑은 docs/porting/week/P1.patch ~ P14.patch 를 씁니다. 손으로 복사하거나 PowerShell 의 > , Out-File, Set-Content 로 저장하지 않습니다(BOM, CRLF, 줄 끝 공백 때문에 패치가 깨집니다). 적용은 <사내 저장소> 맨 위에서 git apply --check --directory=<HERMES 루트의 저장소 기준 상대 경로, 슬래시로> <패치 파일> 로 먼저 확인하고, 통과하면 --check 를 빼고 같은 옵션으로 적용합니다. 보통 --directory=third_party/hermes 입니다.
5. --check 가 실패하면 먼저 같은 옵션의 git apply --reverse --check 로 이미 들어간 패치인지 봅니다. 통과하면 "이미 들어감"으로 적고 적용하지 않습니다. 둘 다 실패하면 --ignore-whitespace 를 붙여 다시 확인하고, 그것으로 통과했으면 적용에도 같은 옵션을 씁니다. 그래도 실패하면 실패한 파일과 hunk 를 기록하고, 단계의 "바뀐 점"과 패치 내용을 보고 함수 이름으로 위치를 찾아 손으로 옮깁니다. 사내 파일에 원본에 없는 사내 수정이 있으면 지우지 말고 두 쪽을 합칩니다. 합치는 방법을 모르겠으면 질문으로 쓰고 멈춥니다.
6. 단계마다 확인 명령을 실제로 실행하고 결과를 docs/porting/WEEK_PROGRESS.md 에 적습니다(단계, 적용 방법: git apply/손으로, 바꾼 파일, 테스트 passed/failed/skipped 수, 화면 확인 결과).
7. 모르는 값은 추측하지 않습니다. docs/porting/WEEK_QUESTIONS.md 에 WKQ-번호로 질문을 쓰고 멈춥니다.
8. 비밀값(API 키, DB 비밀번호, 토큰, 쿠키 값, 접속 문자열, 환경변수 값)과 실제 사번은 출력하지도, 파일에 쓰지도 않습니다. 명령 결과를 기록할 때 실제 사번이 든 경로, 인증 헤더, DB 예외 원문은 가립니다. YIELD_* 값은 항목별 같음/다름만, fallback_reason 은 "조회 실패"/"행 없음" 같은 분류만 적습니다. 시험 사번은 TEST0001, TEST0002만 씁니다.
9. 테스트를 지우거나 skip 으로 바꾸거나 기대값을 출력에 맞춰 고치지 않습니다. 패치에 든 테스트 변경은 그대로 적용합니다.
10. Windows PowerShell 기준입니다. $PY 는 이 Windows PC 의 Hermes 환경 python.exe 절대 경로(백엔드 PROGRESS.md 의 S3 기록)이고, 세션마다 $PY 에 넣고 & $PY 로 실행합니다. py 런처를 쓰지 않습니다. curl 대신 curl.exe, npm 대신 npm.cmd 를 씁니다. Windows PC, 공용 런타임을 준비하는 곳, 실제 백엔드 파드는 서로 다른 곳입니다. 단계가 "파드에서"라고 한 확인은 Windows 에서 하지 않습니다.
11. 진행 기록(docs/porting/WEEK_*.md)과 뽑은 패치(docs/porting/week/)는 이 작업이 만든 파일입니다. git status 에서 이 둘은 "예상한 변경"으로 봅니다.

지금은 문서만 읽으십시오. 먼저 <사내 저장소>에서 git status --short 를 실행해 결과를 보관하십시오(규칙 8 대로 가림). 그다음 docs/porting/ 에 WEEK_PROGRESS.md, WEEK_QUESTIONS.md 를 빈 양식으로 만들고 첫 줄에 그 결과를 적으십시오. 같은 이름 파일이 이미 있으면 덮어쓰지 말고 멈추십시오.
그다음 이해한 내용을 다섯 줄 이하로 요약해 보고하고 멈추십시오.

참고: 원본은 내가 이미 <클론 폴더> 에 받아 두었습니다. 이 폴더는 읽기만 하는 참고용이고 고치지 않습니다. 패치가 안 맞을 때 원본 파일을 비교하는 데 쓰고, 글꼴 파일(yield_addons/plugins/yield/fonts/NanumGothic-Regular.ttf)도 여기서 복사합니다. 모든 수정은 <사내 저장소> 에만 합니다.
```

---

## 단계 프롬프트 (WK-S1~WK-S29)

### WK-S1. 기준선과 이미 들어간 것 확인

```text
WK-S1 "기준선"을 하십시오. 이 단계는 사내 코드 파일을 바꾸지 않습니다.
1. <사내 저장소>에서 git status --short 를 실행해 기록하십시오. 규칙 11 의 파일을 뺀 커밋 안 된 변경이 있으면 그 목록을 질문으로 올리고 멈추십시오.
1-1. 부록 P 를 패치 파일로 뽑으십시오. <사내 저장소> 맨 위에서 아래 한 줄을 그대로 실행합니다(문서를 UTF-8 로 읽고, 네 개 백틱 diff 블록 안만 LF 로 저장합니다).
   & $PY -c "import re,pathlib,sys; d=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').replace(chr(13)+chr(10),chr(10)); f=chr(96)*4; o=pathlib.Path('docs/porting/week'); o.mkdir(parents=True,exist_ok=True); m=re.findall('^### (P[0-9]+)[.].*?\n'+f+'diff\n(.*?)^'+f+'\n', d, re.S|re.M); [open(o/(k+'.patch'),'w',encoding='utf-8',newline=chr(10)).write(v) for k,v in m]; print(sorted(k for k,_ in m))" "<설명서 경로>/INTERNAL_PORTING_PROMPTS_WEEK_2026-12-14.md"
   출력이 P1 부터 P14 까지 열네 개인지 확인하십시오(문자열 순 정렬이라 'P1', 'P10', 'P11', 'P12', 'P13', 'P14', 'P2', … 로 나옵니다). 이 단계에서 파일을 바꾸는 것은 이 패치 파일 저장뿐입니다.
2. <HERMES 루트>에서 플러그인 테스트를 돌려 passed/failed/skipped 수를 기록하십시오:
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider
   이미 실패하는 테스트가 있으면 이름을 모두 적으십시오. 이후 단계는 "새 실패 0"으로 판정합니다.
3. 아래 표시가 사내 파일에 있는지 Select-String -SimpleMatch 로 찾아 단계별로 "표시 있음/없음"을 적으십시오. 표시는 후보일 뿐입니다. 표시가 있으면 그 단계 패치를 git apply --reverse --check 로 확인해 "전체 들어감/일부만/판정 불가"로 적습니다. 건너뛰는 것은 "전체 들어감"뿐입니다. "일부만"이면 그 단계에서 규칙 5 의 손 옮기기로 빠진 hunk 만 넣습니다.
   - WK-S2: yield_addons/plugins/yield/tools/load_wafer_maps.py 에 FAIL_COLOR_SOURCE
   - WK-S3: yield_addons/plugins/yield/wafer_items.py 파일, load_wafer_maps.py 에 wafer_item_id
   - WK-S4: yield_addons/plugins/yield/results.py 에 MAX_LOT_PNGS
   - WK-S5: results.py 에 MAX_TITLE_LABEL, load_wafer_maps.py 에 map_label (P9 는 results.py 에 BUNDLED_HANGUL_FONT, P10 은 results.py 에 unicodedata.normalize("NFC"))
   P4, P9, P10 은 같은 파일을 차례로 고쳐서, 뒤 패치가 들어가 있으면 앞 패치의 --reverse --check 는 실패합니다(P9 가 들어가면 P4 가, P10 이 들어가면 P9 가 실패). 그래서 이 셋은 뒤에서부터 판정합니다. P10 의 --reverse --check 가 통과하면 P4, P9, P10 모두 "전체 들어감"입니다(P10 문맥은 P4 의 제목 코드와 P9 테스트 끝에 걸쳐 있음). P10 이 실패하면 P9 를, P9 도 실패하면 P4 를 같은 방법으로 봅니다. 앞 패치의 역방향 실패만으로 "일부만"이라 적고 손으로 다시 넣지 않습니다.
   - WK-S6: yield_addons/yagent_frontend/harness_console/src/web/web.css 에 web-inline-map-reference, artifact-presentation.tsx 에 ref.mime.startsWith('image/')
   - WK-S7: yield_addons/prepare_runtime.py 에 "npm", yield_addons/router.py 에 .no-bundled-skills, yield_addons/config.yaml.template 에 dispatch_in_gateway
   - WK-S11 (P11): yield_addons/plugins/yield/tools/wads_reports.py 파일, yield_addons/plugins/yield/dashboard/plugin_api.py 에 HTML_CSP_BY_KIND
   - WK-S12: P12 는 agent/onboarding.py 에 "first_contact", P13 은 yield_addons/config.yaml.template 에 first_contact
   - WK-S13 (P14): yield_addons/router.py 에 os.environ.get("YIELD_SANDBOX", "none"). router.py 에 LOCAL TEST MODE 가 남아 있으면 아직 안 들어간 것입니다.
   P11 은 P2 가 고친 test_yield_plugin.py 의 도구 목록 줄을, P13 은 P8 이 넣은 config.yaml.template 줄 바로 앞을 고칩니다. 그래서 P11·P13 이 들어간 뒤에는 P2·P8 의 --reverse --check 가 실패합니다. WK-S1 은 WK-S11·WK-S12 전에 합니다. 나중에 다시 판정할 때 P11·P13 이 "전체 들어감"이면, P2·P8 의 역방향 실패만으로 "일부만"이라 적지 말고 그 파일의 해당 줄을 직접 보고 판정하십시오.
4. 웹 화면 폴더(yield_addons/yagent_frontend/harness_console)가 없으면 WK-S6 은 "FW 미진행으로 건너뜀"으로 적으십시오.
5. 기록을 마치고 표를 보고한 뒤 멈추십시오.
```

### WK-S2. 웨이퍼 bin 맵을 fail 이름으로 색칠 (원본 0d4f183418)

```text
WK-S2 를 하십시오. WK-S1 에서 "전체 들어감"이었으면 "이미 들어감"이라 적고 멈추십시오.
바뀐 점(요지):
- load_wafer_maps.py: 맵 조회 한 번에 DF_BIN_SYMBOL_CD_REGEXP 를 한 번 읽어(SELECT DISTINCT LOT_CD, OPER_DESC, PRMT_NM, PRMT_SEQ, PRB_PRMT_SYM_CD) (LOT_CD, 검사)별로 bin 코드 → fail 이름 표를 만듭니다. 검사는 "PT1H TEST"→"PT1H", "PT1C TEST"→"PT1C"로 맞춥니다. 한 코드가 여러 fail 에 있으면 PRMT_SEQ 가 가장 작은 것, 같으면 이름순입니다. 색은 테이블 전체 이름순 순위로 고정합니다. 조회가 실패하거나 대상 (LOT_CD, 검사)에 행이 없으면 예전 색(빨강=fail)으로 그리고 scope.bin_fail_colors 에 fallback 이유를 남깁니다. 새 함수: _fail_color, _load_fail_colors, fail_class. 상수: FAIL_COLOR_SOURCE, FAIL_COLOR_TESTS, PASS_LABEL, OTHER_LABEL, PASS_COLOR, OTHER_COLOR.
- map_bin_plot.py: HTML 맵이 같은 fail_class 로 칸 색과 범례(그림에 나온 이름과 die 수), hover 의 fail 이름을 그립니다.
- map_page_result.py: 여러 페이지 결과의 die_counts 를 합칩니다.
- results.py: PNG 도 같은 분류와 색, 범례를 씁니다. 모델에게 보이는 scope 에서는 codes 를 빼고 실제로 나온 fail 만 남깁니다.
- 새 테스트 tests/test_bin_fail_colors.py (6건).
할 일:
1. docs/porting/week/P1.patch 를 WK-1 규칙 4~5 대로 적용하십시오.
2. & $PY -m pytest yield_addons/tests/test_bin_fail_colors.py -q -p no:cacheprovider 가 6 passed 인지 확인하십시오.
3. & $PY -m pytest yield_addons/tests -q -p no:cacheprovider 로 WK-S1 대비 새 실패가 0 인지 확인하십시오.
4. DF_BIN_SYMBOL_CD_REGEXP 가 사내 Oracle 에 있는지는 이 단계에서 확인하지 않습니다(없어도 예전 색으로 그립니다). WK-S9 에서 화면으로 봅니다.
5. 결과를 WEEK_PROGRESS.md 에 적고 보고한 뒤 멈추십시오.
```

### WK-S3. 불량 wafer 묶음을 아이템으로 저장 (원본 c4a9283e83)

```text
WK-S3 을 하십시오. WK-S1 에서 "전체 들어감"이었으면 "이미 들어감"이라 적고 멈추십시오.
바뀐 점(요지):
- 새 파일 plugins/yield/wafer_items.py: 사번 HERMES_HOME 의 yield/wafer_items.db(SQLite)에 아이템(id, title, oper, LOT/wafer 쌍)을 저장합니다. 도구 이름은 화면의 카드가 그리는 kanban_create, kanban_comment, kanban_list 를 그대로 씁니다. 같은 제목이면 같은 아이템에 더하고, 다른 검사로는 같은 제목을 거절합니다. 사번마다 따로입니다.
- plugins/yield/__init__.py: 엔진이 tools.override 를 허락할 때만 이 도구를 등록하고, 아니면 경고 로그를 남깁니다.
- load_wafer_maps.py: wafer_item_id 인자. 주면 그 아이템의 LOT/wafer 쌍과 oper 로 그립니다. 다른 선택 인자와 함께 주면 거절합니다.
- instructions/behavior.md: 불량 묶음 등록·조회는 kanban_* 로 하고, 다시 볼 때 wafer_item_id 를 넘기라는 한 줄.
- config.yaml.template: plugins.entries.yield.allow_tool_override: true.
- 테스트: tests/test_wafer_items.py(새), test_yield_plugin.py 수정.
할 일:
1. docs/porting/week/P2.patch 를 적용하십시오.
2. 사번 config.yaml 을 만드는 곳을 찾으십시오. 원본 router.py 는 사번 config.yaml 이 없을 때만 템플릿에서 만듭니다. 그래서 템플릿을 고쳐도 이미 있는 사번의 config.yaml 에는 들어가지 않습니다.
   - 새 사번: 템플릿(yield_addons/config.yaml.template)과 사내 게이트웨이·배포 설정 중 실제로 쓰는 곳을 적으십시오. 게이트웨이나 배포 설정이면 파일 이름과 줄을 적고, plugins.entries.yield.allow_tool_override: true 를 넣을지 질문으로 올리십시오.
   - 이미 있는 사번: 이 값이 들어가는 길이 없으면 "기존 사번 미반영"과 필요한 방법(예: 값 한 줄 추가)을 질문으로 올리고 멈추십시오. 기존 config.yaml 전체를 덮어쓰거나 실제 사번 홈을 직접 고치지 마십시오.
3. & $PY -m pytest yield_addons/tests/test_wafer_items.py yield_addons/tests/test_yield_plugin.py -q -p no:cacheprovider 를 실행하십시오.
4. 전체 플러그인 테스트로 새 실패가 0 인지 확인하십시오.
5. 결과를 기록하고 보고한 뒤 멈추십시오.
```

### WK-S4. 맵 PNG 를 lot마다 5×5 한 장으로 (원본 aa8ed1ab34, 백엔드)

참고: 이 단계의 LOT별 PNG 는 WK-S23 에서 LOT 구분 없이 25장씩 이어 그린 PNG 로 바뀝니다. 뒤 단계가 이 파일 위에 쌓이므로 순서대로 이 단계도 합니다.

```text
WK-S4 를 하십시오. WK-S1 에서 "전체 들어감"이었으면 "이미 들어감"이라 적고 멈추십시오. WK-S2 가 먼저 들어가 있어야 합니다(results.py 의 같은 함수를 고칩니다).
바뀐 점(요지):
- results.py render_wafer_pngs: die 맵 PNG 를 lot마다 한 장, 5칸×5줄(max_cols=5)로 그립니다. 파일 이름 wafer_binmaps_NN_<LOT>.png, 제목 "<LOT> wafer bin maps by fail name" 또는 "<LOT> wafer bin maps (red = fail)". 범례는 lot마다 셉니다.
- 상한: MAX_LOT_PNGS = 12 (lot 12장까지, 넘으면 마지막 제목에 "(PNG 12/14 lots)"), MAX_LOT_WAFERS = 25 (lot 하나에 25장을 넘으면 WF 번호가 낮은 25장, 제목에 "(25/27 wafers)"). 나머지는 die CSV 와 HTML 맵에 있습니다.
- 제목이 가운데 칸 이름과 겹치지 않게 위쪽 여백(tight_layout rect)을 주고, 제목이 길면 그림 폭을 넓힙니다.
- 누적 맵 PNG(wafer_cummap.png), artifact_ref 형식, API 는 그대로입니다.
- 테스트: tests/test_wafer_png_per_lot.py(새, 4건), test_run_tool.py 와 test_yield_plugin.py 의 기대 파일 이름·제목 수정.
할 일:
1. docs/porting/week/P3.patch 를 적용하십시오.
2. & $PY -m pytest yield_addons/tests/test_wafer_png_per_lot.py -q -p no:cacheprovider 가 4 passed 인지 확인하십시오.
3. 전체 플러그인 테스트로 새 실패가 0 인지 확인하십시오.
4. 결과를 기록하고 보고한 뒤 멈추십시오.
```

### WK-S5. 맵 PNG 제목에 이름표와 검사 (원본 c6b7c21486, 백엔드)

```text
WK-S5 를 하십시오. WK-S1 에서 P4, P9, P10 이 모두 "전체 들어감"이어도 4번의 글꼴 파일 확인(존재, 크기, SHA-256, fonts/OFL.txt)은 하고, 통과하면 "이미 들어감"이라 적고 멈추십시오. WK-S3, WK-S4 가 먼저 들어가 있어야 합니다.
바뀐 점(요지):
- load_wafer_maps.py: 선택 인자 map_label(1~100자). wafer_item_id 로 부르고 map_label 이 없으면 아이템 이름을 씁니다.
- results.py: 결과 scope["filters"] 의 map_label 과 oper 를 읽어 PNG 제목 앞에 "<이름표> · <검사> · " 를 붙입니다. 검사는 FAIL_COLOR_TESTS 로 PT1H/PT1C 로 줄이고, 모르는 값은 원문을 씁니다. 이름표에 같은 검사가 영숫자 경계로 이미 있으면(대소문자 무시) 검사를 다시 붙이지 않습니다. 이름표는 40자(MAX_TITLE_LABEL)까지, 넘으면 39자 + "…". 둘 다 없으면 제목은 예전 그대로입니다.
- results.py _render_panels: 한글이 든 제목은 설치된 한글 글꼴(HANGUL_FONTS: Malgun Gothic, Apple SD Gothic Neo, AppleGothic, NanumGothic, Nanum Gothic, Noto Sans CJK KR, Noto Sans KR)을 DejaVu Sans 뒤 대체 글꼴로 써서 그립니다. 한글 글꼴이 없으면 이름표를 뺀 제목(plain_title)을 그려 □ 가 나오지 않게 합니다. 파일 제목(갤러리 이름, alt)은 이름표를 그대로 가집니다. suptitle 에 parse_math=False 를 줍니다.
- instructions/behavior.md 13행 끝: wafer_item_id 없이 같은 LOT 의 맵을 불량마다 따로 부를 때는 map_label 에 불량 이름을 넣으라는 한 줄.
- 테스트: tests/test_wafer_png_titles.py(새, 7건), test_wafer_items.py 끝 1건, test_run_tool.py 와 test_yield_plugin.py 의 기대 제목에 "PT1H · " 가 붙음.
- P9(원본 0a94e017e1): 한글 글꼴 NanumGothic-Regular.ttf(OFL)를 yield_addons/plugins/yield/fonts/ 에 두고 _hangul_font 가 fontManager.addfont 로 먼저 씁니다. 파일이 없거나 깨지면 위의 설치 글꼴 찾기와 이름표 빼기로 돌아갑니다. P9 에는 fonts/OFL.txt 와 테스트 2건(test_wafer_png_titles.py 끝)이 들어 있고, 이진 파일인 .ttf 는 패치로 못 옮깁니다.
- P10(원본 bf8e9fc46f, 71a69962cd): render_wafer_pngs 가 map_label 을 40자로 자르기 전에 unicodedata.normalize("NFC", ...) 로 바꿉니다(표준 라이브러리만). macOS 파일 이름 등에서 온 분해형 한글은 U+1100대 자모로 들어오고, 나눔고딕과 DejaVu Sans 모두 그 글리프가 없어 □ 로 그려졌습니다. 아이템 이름 기본값도 같은 map_label 로 들어오므로 함께 고쳐집니다. 갤러리 이름과 alt 도 NFC 가 됩니다. 파일 이름은 lot 로만 만들어 바뀌지 않습니다. 테스트 1건(test_wafer_png_titles.py 끝, 파일 제목과 PNG 에 실제로 그린 제목이 모두 NFC 이고 글리프 누락 경고가 없는지)이 들어 있습니다.
할 일:
1. docs/porting/week/P4.patch 를 적용하십시오.
2. & $PY -m pytest yield_addons/tests/test_wafer_png_titles.py yield_addons/tests/test_wafer_items.py -q -p no:cacheprovider 를 실행하십시오.
3. 전체 플러그인 테스트로 새 실패가 0 인지 확인하십시오.
4. 글꼴 파일(P9): 직접 내려받지 않습니다(규칙 1). <HERMES 루트>/yield_addons/plugins/yield/fonts/NanumGothic-Regular.ttf 가 없으면 <클론 폴더>/yield_addons/plugins/yield/fonts/NanumGothic-Regular.ttf 를 같은 경로로 복사합니다. <클론 폴더>에도 없으면 "주인이 원본 커밋 0a94e017e1 의 같은 경로 파일(google/fonts 저장소 ofl/nanumgothic 의 공개 배포본과 같은 파일)을 사내 반입 절차로 넣어 달라"는 질문(WKQ)을 쓰고 멈추십시오. 파일이 있으면 Get-FileHash -Algorithm SHA256 로 확인합니다. 크기 2054744 바이트, SHA-256 76f45ef4a6bcff344c837c95a7dcc26e017e38b5846d5ae0cdcb5b86be2e2d31 이 아니면 멈추고 질문하십시오. 맞으면 P9.patch 를 적용하고(P4 뒤), git check-ignore 로 .ttf 가 무시되지 않는지 본 뒤 2·3번 테스트를 다시 돌립니다. 이 파일은 yield_addons 안에 있어 WK-S8 이미지에 함께 들어가야 합니다.
4-1. P10: P9 뒤에 docs/porting/week/P10.patch 를 적용하십시오(4번에서 멈췄으면 P10 도 그 답 뒤로 미룹니다). 확인은 & $PY -m pytest yield_addons/tests/test_wafer_png_titles.py -q -p no:cacheprovider -k decomposed 가 1 passed 인지, 그리고 3번 전체 테스트의 새 실패가 0 인지입니다.
5. 결과를 기록하고 보고한 뒤 멈추십시오.
```

### WK-S6. 답변 본문에 맵 PNG 그림, 같은 폭 (원본 aa8ed1ab34, c6b7c21486, 화면)

```text
WK-S6 을 하십시오. WK-S1 에서 "전체 들어감"이었거나 웹 화면 폴더가 없으면 그대로 적고 멈추십시오.
이 단계는 프론트(React 파드가 내주는 화면)의 원본 소스와 빌드 결과를 바꿉니다. 프론트 설명서 FW 규칙 6("src 를 고치지 않고 dist 를 덮어쓰지 않음")의 예외로, 이 단계에 한해 P5·P6 이 고치는 harness_console/src/web 아래 소스 2개와 테스트 3개, 그리고 harness_console/dist 만 바꿉니다. 회사 src/ 와 다른 React 프로젝트는 고치지 않습니다. 먼저 프론트 파드 이미지가 실제로 이 harness_console/dist 를 쓰는지 배포 설정(Dockerfile 의 COPY)에서 확인하십시오. 다른 dist 를 쓰면 질문으로 올리고 멈추십시오.
바뀐 점(요지):
- src/web/artifact-presentation.tsx: 답변 본문의 맵 참조가 image/* 이면 그 자리에 그림(<img>)을 그리고 "갤러리에서 보기" 버튼을 그대로 둡니다. HTML·matrix 링크는 예전처럼 버튼만입니다. 갤러리, 다운로드는 그대로입니다.
- src/web/web.css: .web-inline-map-reference 안의 맵 PNG 만, 이미지 틀(처음 그릴 때는 4:3, 크기를 안 뒤에는 실제 비율)을 풀고 폭 상한 min(100%, var(--image-preview-max-width)), 높이 자동으로 둡니다. 같은 크기 PNG 가 521px/391px 로 다르게 보이던 문제를 고칩니다. 원본 PNG 보다 키우지는 않습니다.
- 테스트: artifact-presentation.test.tsx, session-html-artifacts.test.tsx 수정, web-layout.test.tsx 끝 1건.
할 일:
1. docs/porting/week/P5.patch, P6.patch 를 차례로 적용하십시오.
2. FRONTEND_DECISIONS.md 에서 WD-1(사내 npm 미러) 답을 찾으십시오.
   - 미러가 있으면: harness_console 에서 npm.cmd ci 를 한 뒤, 패치 전 상태(git stash 로 잠시 되돌림)와 패치 후 상태에서 각각 .\node_modules\.bin\vitest.cmd run 을 돌려 실패 목록을 비교하십시오(새 실패 0 이 통과). 그다음 npm.cmd run build 로 dist 를 다시 만드십시오(이 단계에 한해 허락).
   - 미러가 없으면: 내가 반입한 원본 dist 폴더(원본 커밋 c6b7c21486 시점)로 바꿉니다. 바꾸기 전에 지금 dist 를 docs/porting/week/dist-backup 으로 복사해 두고, git log 로 사내에서 dist 를 따로 고친 커밋이 있는지 확인하십시오. 있으면 바꾸지 말고 질문으로 올리십시오. 반입본이 없어도 질문으로 올리고 멈추십시오. 이때 vitest 는 "미실시(npm 미러 없음)"로 적습니다.
3. 새 dist 의 index.html 이 가리키는 /assets/ 파일이 모두 있는지, assets 안 CSS 한 개에 web-inline-map-reference 가 들어 있는지 확인하십시오.
4. 프론트 파드 배포는 WK-S8 에서 합니다. 이 단계에서는 하지 않습니다.
5. 결과를 기록하고 보고한 뒤 멈추십시오.
```

### WK-S7. 공용 런타임과 설정 템플릿 (원본 dd74c3fc81, 44532a136f 의 yield 부분)

```text
WK-S7 을 하십시오. P7, P8 마다 WK-S1 에서 "전체 들어감"이었으면 그 패치는 건너뜁니다. P8 은 P2(WK-S3) 뒤에 적용합니다.
바뀐 점(요지):
- P7 yield_addons/prepare_runtime.py: PM 으로 node 만 받던 것을 npm(node 포함)과 uv 도 받습니다. 사번 환경은 설치가 꺼져 있어(HERMES_DISABLE_LAZY_INSTALLS=1) npx·uvx 로 띄우는 MCP 서버가 이 npm·uv 를 씁니다. 이미 준비한 공용 저장소는 한 번 다시 돌려야 합니다.
- P8 yield_addons/config.yaml.template: platform_toolsets 의 cli 와 api_server 를 [terminal, file, code_execution, clarify, todo, skills, session_search, yield] 로 명시하고(브라우저, 웹, tts, 이미지, 메모리, cron, 위임 도구는 끔), kanban.dispatch_in_gateway: false, kanban.notify_in_gateway: false 를 넣습니다. disabled_toolsets 에 kanban 을 넣지 않습니다(yield 의 kanban_* 도구까지 꺼집니다).
- P8 yield_addons/router.py: 사번 홈을 만들 때 .hermes/.no-bundled-skills 파일을 만들어 필수 스킬만 깔리게 합니다.
할 일:
1. docs/porting/week/P7.patch, P8.patch 를 적용하십시오. 사내가 router.py 를 쓰지 않고 게이트웨이(src/)가 사번 홈을 만들면 router.py hunk 는 적용하되, 게이트웨이 쪽 반영은 하지 말고 그 위치를 질문으로 올리십시오. config.yaml 을 게이트웨이나 배포 설정이 만들면 WK-S3 2번과 같이 질문으로 올리십시오.
2. 공용 런타임 다시 준비는 Windows PC 가 아니라 공용 런타임을 준비하는 곳(실제 OS·아키텍처, 보통 백엔드 이미지 빌드)에서 합니다. 먼저 그곳에서 PM 이 npm·uv 를 어디서 받는지(사내 미러, 반입 캐시)를 백엔드 PROGRESS.md 의 S3 기록에서 확인하십시오. 기록이 없거나 외부 다운로드가 필요하면 실행하지 말고 질문으로 올리십시오. 확인되면 S3 기록과 같은 인자로 prepare_runtime.py 를 다시 돌리고, 준비된 저장소에서 node, npm, npx, uv, uvx 의 경로와 버전(--version)을 적으십시오. YIELD_* 값은 이전 기록과 같음/다름만 적습니다. 실제 반영은 WK-S8 배포로 합니다.
3. & $PY -m pytest yield_addons/tests -q -p no:cacheprovider 로 새 실패가 0 인지 확인하십시오.
4. 결과를 기록하고 보고한 뒤 멈추십시오.
```

### WK-S10. 사내 WADS 테이블 확인 (읽기만, 2026-12-16 추가)

```text
WK-S10 을 하십시오. 이 단계는 사내 코드 파일을 바꾸지 않습니다. 확인용 결과 폴더만 만들었다가 지웁니다.
사내 WADS 테이블에는 실제 데이터가 있습니다. 원본 저장소의 더미 적재는 옮기지 않습니다. 테이블을 만들거나, 행을 넣거나, 고치지 마십시오.
원본 도구(WK-S11)가 읽는 테이블은 DF_WADS_REPORT 하나입니다. good/bad wafer 는 지침에 따라 모델이 query_db 로 DF_GOOD_BAD_WF 를 읽습니다. 이 두 테이블만 씁니다. DF_WADS_GOOD_BAD_LOT, DF_WADS_WF_LIST, DF_WADS_MAIN_OPER, WADS_TABLE 은 이번 이식에서 쓰지 않습니다. DF_WADS_REPORT 에 기대하는 모양은 다음과 같습니다.
- LOTCD: 문자. 제품 코드(예: 4SS)
- CATEGORY: 문자. 원본 데이터의 값은 'PT1H_TEST' 하나
- PARAMETER: 문자. fail 파라미터 이름(예: 'IGATE(P)')
- END_TM: TIMESTAMP 또는 DATE. KST 벽시계 시각
- HTML: CLOB. 리포트 원문. 구성은 트렌드 scatterplot, wafer list 표, 유사 parameter list 표, bad map 10개입니다. 그림은 모두 <img> 의 base64(data:image/...)이고 스크립트는 없습니다.
DF_GOOD_BAD_WF 에 기대하는 모양은 다음과 같습니다. 리포트 1건당 1행입니다.
- OPER_PARA: 문자. 리포트 CATEGORY || '_' || PARAMETER (예: 'PT1H_TEST_IGATE(P)')
- END_TM: TIMESTAMP 또는 DATE. 리포트 END_TM 과 같은 값
- LOT_CD: 문자. 리포트 LOTCD (예: 4SS)
- GOOD_WF, BAD_WF: 문자(VARCHAR2 4000 등). 'LOT_ID.두 자리 wafer 번호'를 ', ' 로 이은 목록 (예: 'TSSK226.15, TSSK545.03')
- 리포트와의 조인: LOTCD = LOT_CD, CATEGORY || '_' || PARAMETER = OPER_PARA, END_TM = END_TM
0. 이 단계와 WK-S11 의 run_tool.py 확인은 공통으로 다음을 지킵니다.
   - 백엔드 PROGRESS.md 의 S5 에서 list_tables 확인을 한 곳(사내 Oracle 에 닿는 곳)에서, 그곳의 python 으로 실행합니다. 그곳이 이 Windows PC 가 아니면 쓸 python 경로와 셸을 먼저 적으십시오.
   - 모든 명령은 Set-Location -LiteralPath <HERMES 루트> 뒤에 실행합니다. 명령마다 $LASTEXITCODE 를 적습니다.
   - 결과 폴더 위치: HERMES_DASHBOARD_FILES_ROOT 가 설정되어 있으면 run_tool.py 는 --workdir 대신 그 폴더(사번 Files 영역)에 결과를 씁니다. Test-Path Env:HERMES_DASHBOARD_FILES_ROOT 로 있는지만 보고(값은 출력하지 않음), True 이면 이 PowerShell 세션에서만 Remove-Item Env:HERMES_DASHBOARD_FILES_ROOT 를 한 뒤 실행합니다.
   - build/wads-check 가 이미 있으면 지우거나 재사용하지 말고 멈추십시오.
   - 실제 리포트 HTML 과 인자 JSON 은 커밋하지 않습니다. 오류나 질문으로 멈출 때도 멈추기 전에 build/wads-check 를 지웁니다.
1. 인자 JSON 파일은 & $PY -c 로 UTF-8(BOM 없음)로 쓰십시오. PowerShell 의 > , Out-File, Set-Content 는 BOM 때문에 JSON 읽기가 깨질 수 있어 쓰지 않습니다. 예:
   & $PY -c "import json,pathlib; p=pathlib.Path('build/wads-check'); p.mkdir(parents=True,exist_ok=True); (p/'cols.json').write_text(json.dumps({'table':'DF_WADS_REPORT'}),encoding='utf-8')"
   그다음:
   & $PY yield_addons/plugins/yield/run_tool.py list_tables --args-file build/wads-check/cols.json --workdir build/wads-check
   출력의 status, summary 를 적고, 결과 폴더(build/wads-check/yield_results/<result_id>/list_tables.csv)의 COLUMN_NAME, DATA_TYPE 을 표로 적습니다.
   같은 방법으로 {'table':'DF_GOOD_BAD_WF'} 를 build/wads-check/gb.json 에 쓰고 list_tables 를 한 번 더 실행해 같은 표를 적습니다.
2. 판정은 테이블마다(DF_WADS_REPORT, DF_GOOD_BAD_WF) A, B, C 중 하나로 적습니다. 아래 "다섯 컬럼"은 각 테이블에 기대하는 다섯 컬럼입니다. DF_GOOD_BAD_WF 만 A 가 아니면, 원문 표시는 되고 good/bad wafer 질문만 안 되는 상태입니다. 이 상태로 진행해도 되는지를 WKQ 로 묻고 멈추십시오.
   - A "소유 테이블, 컬럼 일치": 다섯 컬럼이 같은 이름으로 나오고 형식이 위와 맞습니다. 3번으로 갑니다.
   - B "소유 테이블 아님": 결과가 0건입니다. list_tables 와 query_db 는 USER_TABLES, USER_TAB_COLUMNS 만 봅니다. WK-S11 도구는 스키마 이름 없이 DF_WADS_REPORT 를 읽으므로, 같은 이름의 동의어나 뷰로 다섯 컬럼을 읽을 수 있으면 원문 표시는 됩니다. 하지만 WADS 건수·추이를 query_db 로 묻는 질문은 되지 않습니다. 실제 스키마 이름, 같은 이름의 동의어나 뷰가 있는지, 그 다섯 컬럼 이름과 형식, 앱 계정 SELECT 권한, 그리고 "원문 표시만 되고 WADS 통계 질문은 안 되는 상태로 진행해도 되는지"를 WKQ 로 묻고 멈추십시오. 주인이 진행을 승인하면 3번으로 갑니다. 도구 코드에 스키마 이름을 붙이거나 지침을 바꾸지 마십시오(별도 승인).
   - C "멈춤": 테이블이 없거나, 권한이 없거나, 아래처럼 구조가 다르거나, 확인할 수 없습니다. 답이 올 때까지 멈춥니다.
   - 구조가 다른 경우: 이름이 다르거나(예: LOT_CD, END_TIME), 컬럼이 빠졌거나, HTML 이 CLOB 이나 문자 형식이 아니거나, 키와 원문이 다른 테이블로 나뉘어 있으면 멈추십시오. 다른 점을 "원본 기대 / 사내 실제" 표로 질문하십시오. 도구, 지침, 테스트를 사내 이름에 맞춰 혼자 고치지 마십시오.
3. 화면 시험(WK-S9 6·7번)에 쓸 값을 WKQ 로 주인에게 물으십시오.
   - 실제 리포트 한 건의 LOTCD, PARAMETER, END_TM 날짜
   - 리포트가 6건 이상 있는 LOTCD 와 기간 하나
   - 사내 리포트 한 건에 든 그림 수와 표 수. 주인이 알려 준 사내 구성(트렌드 scatterplot 1, wafer list 표, 유사 parameter list 표, bad map 10)이면 그림 11, 표 2 이상입니다
   값은 WEEK_QUESTIONS.md 의 답 칸에서만 읽습니다. HTML 원문은 어디에도 출력하지 않습니다.
4. build/wads-check 를 지우고, 결과를 기록하고 보고한 뒤 멈추십시오.
```

### WK-S11. WADS 리포트 원문 표시 도구 (원본 161ef6259a, 52f124f95d, 2026-12-16 추가)

```text
WK-S11 을 하십시오. WK-S10 판정이 A 이거나, B 이고 주인이 진행을 승인했으며, WK-S10 3번의 값을 받았을 때만 시작합니다. 아니면 멈추십시오. WK-S1 에서 P11 이 "전체 들어감"이었으면 1~3번은 건너뛰고 4·5번만 하십시오. run_tool.py 확인(4·5번)은 WK-S10 0번을 그대로 지킵니다.
바뀐 점(요지):
- 새 도구 get_wads_reports (tools/wads_reports.py)
  - 입력: lot_cd(필수, 정확 일치), start_time·end_time(필수, END_TM 기준 [start, end), KST 벽시계 시각. 오프셋 없음이나 +09:00 만 받고 Z·+00:00 등 다른 오프셋은 "오프셋 없이 같은 KST 시각으로 다시 넣으라"는 검증 오류로 거부. 공유 시각 타입 PlantTime 은 그대로), parameters(선택, PARAMETER 정확 일치, 최대 20개), max_reports(기본 5, 1~10)
  - 조회: SET TRANSACTION READ ONLY 뒤에 고정 SELECT 한 문장만 실행합니다(SELECT LOTCD, CATEGORY, PARAMETER, END_TM, HTML FROM DF_WADS_REPORT WHERE … ORDER BY END_TM DESC). 값은 모두 바인드 변수로 넘깁니다.
  - 최신순 max_reports 건만 HTML(CLOB)을 읽고, 나머지는 키만 셉니다. 요약은 "WADS 리포트 N건 중 M건 표시(END_TM 최신순)."입니다.
- 모델에게 가는 것은 키 표 wads_reports(lotcd, category, parameter, end_tm, displayed, html_bytes, note, text)입니다. text 는 표시한 리포트마다 정제한 원문의 글자 부분입니다(제목, 표 행은 셀을 " | "로 이음, 그림은 "[그림: alt]"만, base64·style·태그 없음). 리포트당 3,000자, 호출당 15,000자 상한이고 넘으면 "…[잘림: …]" 또는 "[생략: …]"으로 표시합니다. 원문 HTML 은 리포트마다 정제한 HTML artifact(kind "wads-report") 파일로만 저장합니다. 원문이 4M자를 넘거나, 비었거나, 정제 뒤 남은 내용이 없으면 표시하지 않고 note 에 사유를 적습니다.
- 정제(tools/wads_html.py)는 표준 라이브러리 html.parser 로 만든 허용 목록 방식입니다.
  - 내용째 지움: script, iframe, object, 인라인 svg 등
  - 속성 지움: 이벤트 속성(on*), href
  - img: data:image/(png|jpeg|gif|webp|svg+xml);base64 만 남기고, 외부 URL img 는 지움
  - style: url( 이나 @import 가 든 것은 지움
  - 남김: 표, 제목, figure, style
- dashboard/plugin_api.py: kind 가 wads-report 인 artifact 에만 다음 CSP 를 줍니다.
  sandbox; default-src 'none'; img-src data:; style-src 'unsafe-inline'; frame-ancestors 'self'; base-uri 'none'; form-action 'none'
  다른 HTML artifact 의 CSP(sandbox allow-scripts ...), artifact_ref 형식, API 는 그대로입니다.
- plugin.yaml, tools/registry.py: 등록 한 줄씩
- instructions/behavior.md 일곱 줄: WADS 건수·목록·추이는 query_db(HTML 컬럼 제외)로, 원문은 get_wads_reports 로 처리합니다. 리포트 END_TM 기간을 맵 측정 기간으로 쓰지 않습니다. good/bad wafer 는 리포트 키를 먼저 찾고 DF_GOOD_BAD_WF 를 같은 LOT_CD·OPER_PARA·END_TM 으로 조회합니다. 목록을 쪼개 load_wafer_maps 를 직접 호출합니다(execute_code·terminal 우회 금지, 예시 포함). PNG 가 'N/M lots' 이면 M lot 중 N lot 이라고 말하고 서버 경로를 쓰지 않습니다. 리포트 요약은 text 의 값만 쓰고 시각에 Z 를 붙이지 않습니다. '이번 달' 같은 기간은 END_TM 조건으로 넣습니다. 원문 도구가 0건이어도 기간 없이 다시 확인하기 전에는 없다고 단정하지 않습니다.
- instructions/domain-notes.md 두 줄: DF_WADS_REPORT 정의(HTML 은 query_db 로 읽지 않음), DF_GOOD_BAD_WF 정의와 조인 키
- 화면은 바꾸지 않습니다. 답변에 든 artifact 링크를 기존 화면(FW 단계)이 틀(iframe)로 띄웁니다. 갤러리에는 들어가지 않습니다.
- 테스트: tests/test_wads_reports.py(새, 21건), test_yield_plugin.py 의 도구 목록에 get_wads_reports 추가
할 일:
1. <사내 저장소> 맨 위에서 docs/porting/week/P11.patch 를 WK-1 규칙 4~5 대로 적용하십시오.
2. <HERMES 루트> 에서 & $PY -m pytest yield_addons/tests/test_wads_reports.py yield_addons/tests/test_yield_plugin.py -q -p no:cacheprovider 를 실행하십시오. test_wads_reports.py 가 21 passed 인지 적습니다.
3. 전체 플러그인 테스트로 새 실패가 0 인지 확인하십시오.
4. CATEGORY 값 확인: WK-S10 판정이 A 일 때만 합니다. B 이면 "query_db 불가로 건너뜀"이라고 적습니다.
   WK-S10 1번처럼 & $PY -c 로 build/wads-check/cat.json 에 아래 JSON 을 쓰십시오.
   {"table": "DF_WADS_REPORT", "group_by": ["CATEGORY"], "aggregates": [{"function": "count", "alias": "N"}]}
   그다음 & $PY yield_addons/plugins/yield/run_tool.py query_db --args-file build/wads-check/cat.json --workdir build/wads-check 를 실행합니다. HTML 컬럼은 고르지 않습니다.
   'PT1H_TEST' 외의 값이 있으면 값과 건수를 적으십시오. domain-notes.md 줄을 고칠지는 질문으로 올리고, 혼자 고치지 마십시오.
5. 실제 읽기: WK-S10 3번 답의 키로 아래 JSON 을 build/wads-check/one.json 에 쓰십시오(4번과 같은 방법).
   {"lot_cd": "<LOTCD>", "parameters": ["<PARAMETER>"], "start_time": "<END_TM 날짜>T00:00:00", "end_time": "<다음 날짜>T00:00:00", "max_reports": 1}
   그다음 & $PY yield_addons/plugins/yield/run_tool.py get_wads_reports --args-file build/wads-check/one.json --workdir build/wads-check 를 실행합니다.
   - 적을 것: 출력의 status, summary, 결과 폴더 wads_reports.csv 의 displayed, html_bytes, note. 결과 폴더가 build/wads-check/yield_results 아래인지도 적습니다.
   - status 가 empty 이거나 displayed 가 True 인 행이 없으면 아래 개수 세기는 하지 말고, note 를 적어 질문으로 올리십시오.
   - 결과 폴더의 .html 파일 하나에서 다음 세 가지 개수를 셉니다. 원문은 출력하지 않고 개수만 적습니다.
     & $PY -c "import pathlib,sys; t=pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').lower(); print(t.count('<img '), t.count('<table'), t.count('<script'))" "<html 파일 경로>"
     기대값: img 와 table 은 WK-S10 3번에서 주인이 알려 준 수(보통 img 11, table 2 이상), script 는 0
   - img 가 기대보다 적으면 사내 원문에 허용하지 않는 그림 형식(외부 URL img, 인라인 svg 등)이 있을 수 있습니다. 개수만 적어 질문으로 올리십시오. 정제 규칙을 혼자 넓히지 마십시오.
   - 오류가 나면 분류만 적고(ORA-00942 테이블 없음, ORA-01031 권한 없음, DPY-4024 시간 초과 등) 질문으로 올리십시오.
6. build/wads-check 를 지우고, 결과를 기록하고 보고한 뒤 멈추십시오.
```

### WK-S12. 새 사번 첫 대화의 환영·프로필 안내 끄기 (원본 bb3340c5dc, 47cb2dcf93, 2026-12-16 추가)

```text
WK-S12 를 하십시오. WK-S1 에서 "전체 들어감"이었던 패치(P12, P13)는 건너뜁니다. 이 단계는 <HERMES 루트> 안 엔진 파일 두 개를 작은 패치로 고칩니다. 엔진 전체를 갱신하거나 교체하지 않습니다.
배경:
- 엔진(Hermes)은 설치 뒤 첫 메시지에 시스템 메모를 붙입니다. 그러면 모델이 답 끝에 "Hermes에 처음 오신 것을 환영합니다 — /help 를 치면 … 사용자 프로필을 만들어 … 만드시겠어요?" 같은 안내를 씁니다.
- 메모 문구는 agent/onboarding.py 의 PLAIN_INTRO_NOTE 와 profile_build_directive 입니다. first_contact_turn_note 가 둘 중 하나를 고르고, tui_gateway/prompt_turn.py 와 gateway/run_turn_prepare.py 가 그 결과를 붙입니다.
- 기존 설정 onboarding.profile_build: off 는 프로필 제안만 끄고 자기소개 안내는 남깁니다.
바뀐 점(요지):
- P12(엔진)
  - agent/onboarding.py: config 의 onboarding.first_contact 가 "off"(대소문자, 앞뒤 공백 무시)이면 first_contact_turn_note 가 None 을 돌려줍니다. 메모를 붙이지 않고 profile_build_offered 표시도 남기지 않습니다.
  - hermes_cli/config_defaults.py: DEFAULT_CONFIG["onboarding"] 에 "first_contact": "on" 한 줄
  - 기본값 on 에서는 엔진 동작이 그대로입니다. 다른 엔진 파일은 바꾸지 않습니다.
  - 원본의 엔진 테스트 변경(tests/agent/test_onboarding.py)은 사내에 엔진 테스트 폴더가 없을 수 있어 패치에서 뺐습니다. 대신 P13 테스트와 아래 5번 명령이 엔진 코드를 실제로 불러 확인합니다.
- P13(yield)
  - config.yaml.template: onboarding.first_contact: "off"
  - router.py _prepare_home: 새 사번 홈과 이미 있는 사번 홈 모두에 onboarding.first_contact 를 "off" 로 넣습니다. 학습 끔 스위치를 넣는 자리와 같고, 다른 설정은 그대로 둡니다. 이미 있는 사번 홈에는 그 사번의 dashboard 가 다음에 시작될 때 들어갑니다.
  - 테스트: tests/test_first_contact_off.py(새, 1건)
할 일:
1. 엔진 구조 확인: <HERMES 루트>/agent/onboarding.py 에 "def first_contact_turn_note" 와 "PLAIN_INTRO_NOTE" 가 있는지 Select-String -SimpleMatch 로 찾으십시오. 있으면 그 함수의 인자(config, config_path, session_history_empty, install_has_prior_sessions), 첫 조기 반환 검사, profile_build_mode 와 mark_seen 호출 위치를 적고, hermes_cli 아래에서 DEFAULT_CONFIG 의 "onboarding" 사전 위치를 적으십시오. 하나라도 원본과 대응이 불분명하면 질문하고 멈추십시오. 함수가 없으면 사내 엔진이 이 구조 이전 버전입니다. "엔진 첫 대화 안내 구조 다름"을 질문으로 올리고 멈추십시오. 엔진을 통째로 갱신하지 마십시오.
2. docs/porting/week/P12.patch 를 WK-1 규칙 4~5 대로 적용하십시오. 손으로 옮겨야 하면 아래 두 군데만 바꿉니다.
   - agent/onboarding.py 의 first_contact_turn_note 안: "if not session_history_empty or install_has_prior_sessions" 로 시작하는 첫 검사(return None 하는 곳) 바로 뒤에 아래 두 줄을 넣습니다. 들여쓰기는 그 함수 본문과 같게 합니다. 이 검사는 profile_build 를 보거나 mark_seen 을 부르기 전에 있어야 합니다.
     if str(_onboarding_section(config).get("first_contact", "")).strip().lower() == "off":
         return None
     _onboarding_section 이 없는 버전이면 대신 아래 세 줄을 씁니다(Mapping 은 파일에 이미 import 된 것, 없으면 from collections.abc import Mapping).
     section = config.get("onboarding") if isinstance(config, Mapping) else None
     if isinstance(section, Mapping) and str(section.get("first_contact", "")).strip().lower() == "off":
         return None
     다른 설정 파일은 고치지 않습니다.
   - DEFAULT_CONFIG 의 "onboarding" 사전: Select-String 으로 hermes_cli 아래에서 "profile_build": "ask" 를 찾아, 그 줄 바로 뒤에 "first_contact": "on", 한 줄을 넣습니다.
3. <사내 저장소> 맨 위에서 docs/porting/week/P13.patch 를 적용하십시오. P8(WK-S7)과 P12 뒤입니다. 설정 파일에 쓰는 값은 따옴표를 붙인 "off" 입니다(따옴표 없는 off 는 YAML 에서 false 로 읽혀 꺼지지 않습니다).
   사내에서 router.py 를 쓰지 않고 게이트웨이(src/)나 배포 설정이 사번 config.yaml 을 만들면, router.py hunk 는 적용하되 그쪽 반영은 하지 마십시오. 대신 파일 이름과 줄을 질문으로 올리십시오(WK-S3 2번과 같음).
4. <HERMES 루트> 에서 & $PY -m pytest yield_addons/tests/test_first_contact_off.py -q -p no:cacheprovider 가 1 passed 인지 확인하십시오. 이 테스트는 엔진을 별도 프로세스로 불러, 새 사번 홈과 이미 있는 사번 홈에서 첫 대화 메모가 None 인지 봅니다.
5. 엔진 직접 확인: <HERMES 루트> 에서 아래 명령이 "None False True" 를 출력하는지 확인하십시오. off 이면 안내가 없고(None), 그때 프로필 제안 표시 파일도 쓰지 않으며(False), 설정이 없으면(기본값) 예전처럼 안내가 붙는다(True)는 뜻입니다. 쓰는 파일은 임시 폴더 안입니다.
   & $PY -c "import pathlib,tempfile; from agent.onboarding import first_contact_turn_note as f; p=pathlib.Path(tempfile.mkdtemp())/'c.yaml'; a=f({'onboarding':{'first_contact':'off'}}, p, session_history_empty=True, install_has_prior_sessions=False); e=p.exists(); print(a, e, f({}, p, session_history_empty=True, install_has_prior_sessions=False) is not None)"
6. 전체 플러그인 테스트로 새 실패가 0 인지 확인하십시오.
7. 결과를 기록하고 보고한 뒤 멈추십시오. 화면 확인은 배포(WK-S8) 뒤 WK-S9 8번에서 합니다.
```

### WK-S13. 사번 dashboard 샌드박스 기본 끔 (원본 988c7aa948, 2026-12-18 추가)

```text
WK-S13 을 하십시오. WK-S1 에서 P14 가 "전체 들어감"이었으면 2번 적용은 건너뛰고 1번과 3~6번만 합니다.
배경:
- 주인 결정: 사내에서는 사번끼리 격리할 필요가 없습니다(서로의 대화와 파일을 봐도 됩니다). 쿠버네티스 파드에 bwrap·pasta 가 없을 수 있으므로 사번 dashboard 는 기본으로 샌드박스 없이(none) 띄웁니다.
- seatbelt, bwrap, auto 는 지우지 않습니다. --sandbox 나 YIELD_SANDBOX 로 이름을 주면 이전과 똑같이 동작합니다(auto 는 macOS 에서 seatbelt, Linux 에서 bwrap. 필요한 명령이 없으면 시작을 거부).
바뀐 점(요지):
- P14(yield)
  - router.py: --sandbox 의 기본값을 os.environ.get("YIELD_SANDBOX", "auto") 에서 os.environ.get("YIELD_SANDBOX", "none") 으로. 도움말과 모듈 설명 문장도 같은 뜻으로.
  - router.py: NO_SANDBOX_WARNING 문구에서 "LOCAL TEST MODE" 를 빼고 "NO SANDBOX: every employee's dashboard runs unconfined as this OS user and can read every other employee's folder" 로. 시작할 때 한 번, 사번 dashboard 를 띄울 때마다 한 번 남는 경고 로그는 그대로입니다.
  - tests/test_router.py: 새 테스트 test_router_starts_unconfined_unless_a_sandbox_is_named(5건). 아무것도 주지 않으면 none 이고 경고가 남습니다. --sandbox bwrap, YIELD_SANDBOX=bwrap, --sandbox seatbelt 는 그 값 그대로이고 경고가 없습니다. --sandbox none 은 YIELD_SANDBOX=bwrap 보다 앞섭니다.
  - 사번 홈 만들기, 포트 배정, Oracle 터널 포트, 공용 런타임, 중계, 화면은 바꾸지 않습니다.
할 일:
1. 사번 dashboard 프로세스를 누가 띄우는지 확인하십시오(읽기만). 배포 설정(Deployment 의 command·args, Dockerfile 의 CMD·ENTRYPOINT)이 <HERMES 루트>/yield_addons/router.py 를 실행하는지, <사내 저장소>/src/ 게이트웨이(예: choose_sandbox 를 옮긴 app/services/sandbox.py)가 띄우는지 보십시오. src/ 와 배포 설정 폴더에서 Select-String -SimpleMatch 로 "choose_sandbox", "YIELD_SANDBOX", "--sandbox", "LOCAL TEST MODE" 를 찾아 파일:줄로 적습니다. 둘 다 쓰면 둘 다 적습니다.
2. router.py 쪽: docs/porting/week/P14.patch 를 WK-1 규칙 4~5 대로 적용하십시오(P13 뒤). 손으로 옮겨야 하면 parser.add_argument("--sandbox", ...) 의 기본값 "auto" 를 "none" 으로, NO_SANDBOX_WARNING 문자열을 위 문구로 바꾸고, 테스트는 패치의 새 함수를 그대로 옮깁니다. choose_sandbox, SANDBOX_TOOLS, AUTO_SANDBOX, sandbox_policy, bwrap_command, dashboard_command, 시작 거부 검사, 경고 로그 호출은 지우지도 고치지도 않습니다.
3. 게이트웨이 쪽(1번에서 src/ 가 사번 프로세스를 띄운다고 나왔을 때만): 게이트웨이의 샌드박스 기본값만 "none" 으로 바꾸십시오. 기본값은 설정 클래스의 필드 기본값과 그것을 덮는 환경변수 이름(예: YIELD_SANDBOX)의 기본값입니다. 이 한 곳 수정만 WK-1 규칙 2 의 "src/ 는 고치지 않습니다"의 예외입니다. app/services/sandbox.py 의 choose_sandbox, seatbelt·bwrap 명령 함수, 시작 거부 검사, 경고 로그 코드는 지우지 않습니다. 게이트웨이에 "LOCAL TEST MODE" 경고 문구가 있으면 문구만 위와 같이 바꾸고 로그 호출은 남깁니다. 기본값을 정하는 곳이 둘 이상이거나 불분명하면 후보 파일:줄을 질문(WKQ)으로 올리고 멈추십시오. 배포 매니페스트(ConfigMap, Deployment 의 env)에 YIELD_SANDBOX 나 게이트웨이의 같은 설정이 auto·bwrap·seatbelt 로 박혀 있으면 여기서 고치지 말고 파일:줄과 값 이름만 적습니다. 그 변경은 WK-S8 에서 주인 승인과 함께 합니다.
4. 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_router.py -q -p no:cacheprovider -rs -k "unconfined or sandbox"
   새 테스트 5건이 passed 인지 보고, 전체 플러그인 테스트(& $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs)가 새 실패 0 인지 확인하십시오. 3번에서 게이트웨이를 고쳤으면 게이트웨이 테스트(템플릿 테스트 폴더 전체, test_gateway_sandbox.py 포함)도 -rs 로 돌립니다.
   bwrap skip 기록: 백엔드 가이드 S11 의 "Linux bwrap은 반드시 실제 실행", "skip이면 완료가 아닙니다"는 bwrap 이 기본이던 때의 조건입니다. 이제 bwrap 은 이름을 줄 때만 쓰므로, bwrap·pasta 가 없는 곳(Windows PC, bwrap 없는 파드)에서 test_gateway_sandbox.py 와 test_router.py 의 bwrap 테스트가 skip 되면 실패로 적지 말고 "skip: bwrap 없음(기본 none)"으로 skip 수와 -rs 의 이유 줄을 WEEK_PROGRESS.md 에 기록하십시오. 그 밖의 skip 이나 실패는 평소대로 적습니다. 테스트를 지우거나 skip 조건을 고치지 않습니다(규칙 9).
5. 기본값 직접 확인(<HERMES 루트>에서, YIELD_SANDBOX 를 비운 세션: Remove-Item Env:YIELD_SANDBOX -ErrorAction SilentlyContinue):
   & $PY yield_addons/router.py --help | Select-String -SimpleMatch "none (the default"
   & $PY -c "import sys; sys.path[0:0]=['yield_addons','.']; import router; print('LOCAL TEST MODE' in router.NO_SANDBOX_WARNING, router.choose_sandbox('auto','linux'), router.choose_sandbox('none','linux'))"
   첫 명령은 한 줄이 나와야 하고, 둘째 명령은 "False bwrap none" 이어야 합니다(auto 를 이름으로 주면 여전히 bwrap).
6. 실행 확인(router.py 를 쓸 때만, Windows PC): 프론트 설명서 W3 할 일 2 의 PowerShell 명령에서 --sandbox none 만 빼고 같은 인자로 라우터를 띄우십시오. 시작 로그에 "NO SANDBOX:" 로 시작하는 경고가 있고 "LOCAL TEST MODE" 는 없는지 보십시오. 이어서 curl.exe -s -o NUL -w "%{http_code}" -H "Cookie: lastuser=TEST0001" http://127.0.0.1:<라우터 포트>/api/health 가 200 이고, 로그에 "starting TEST0001's dashboard on port ... without a sandbox" 가 남는지 확인한 뒤 라우터를 끄십시오(Ctrl+C). 게이트웨이가 띄우는 경우 같은 확인은 WK-S8 4번에서 파드로 합니다.
7. 결과를 기록하고 보고한 뒤 멈추십시오.
하지 말 것: seatbelt·bwrap·auto 코드나 경고 로그 지우기, bwrap 테스트 지우기·skip 조건 바꾸기, 배포 매니페스트 직접 고치기(WK-S8 에서 승인 뒤), 사번 홈·포트 배정·Oracle 터널 포트·공용 런타임·화면 코드 고치기.
```

### WK-S14. 누적 맵 집계를 matrix 하나로 합침 (원본 9ef173111e, 2026-12-21 추가)

```text
WK-S14 를 하십시오. 누적 맵(cummap) 집계를 aggregate.matrix 하나로 합치는 변경입니다(원본 커밋 9ef173111e, 부모 8f9120b3aa).
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오.

배경:
- 지금 누적 맵은 두 갈래입니다. 기준 하나는 aggregate.group_by(+group_oper), 기준 둘은 aggregate.matrix(rows×columns). 주인 결정: 나눌 이유가 없으므로 matrix 하나로 합칩니다.
- 합친 뒤: matrix.columns 는 생략 가능. rows 만 주면 예전 group_by 와 같은 그룹별 맵(같은 집계, 9개 넘으면 드롭다운·갤러리), rows×columns 면 예전 격자. aggregate 를 아예 안 주면 전체 1장.
- 이력 열(RCP·설비·챔버·스테퍼 RCP)은 rows 의 source=legend + operation 으로 표현합니다. 기능 손실 없음.
- 지표(좌표별 fail_count/observation_count, NaN), 개별 binmap(랏별 5×5 PNG)은 바뀌지 않습니다.

바뀐 파일(<클론 폴더>에서 git show 9ef173111e --stat 로 확인):
- 백엔드 <HERMES 루트>/yield_addons/plugins/yield/tools/: load_wafer_maps.py, map_aggregate.py, map_matrix.py, map_matrix_counts.py
- 테스트 <HERMES 루트>/yield_addons/tests/: test_cummap_matrix.py(새 파일), test_map_selection_scope.py
- 화면 src: yield_addons/yagent_frontend/harness_console/src/web/ 의 wafer-map-data.ts, wafer-map-data.test.ts, wafer-map-gallery.tsx (web_console 쪽 같은 세 파일도 있으면 같이. WK-S15 뒤에는 web_console 이 없으므로 건너뜀)
- 화면 dist: harness_console/dist (다시 빌드한 결과)

할 일:
1. 읽기만: <클론 폴더>에서 git show 9ef173111e -- <위 파일> 로 차이를 보고, <사내 저장소>의 같은 파일이 원본 부모(8f9120b3aa)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. 사내에서 따로 고친 부분이 있으면 그 줄을 적습니다.
2. 적용: 같은 파일은 <클론 폴더>의 9ef173111e 버전 내용으로 바꾸고, 다른 파일은 9ef173111e 의 차이(diff)만 손으로 옮겨 사내 수정은 살리십시오. 위 목록 밖 파일은 고치지 않습니다. <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다. 충돌이 판단되지 않으면 파일:줄을 질문(WKQ)으로 올리고 멈추십시오.
3. 남은 참조 확인: <사내 저장소>에서 Select-String -SimpleMatch 로 "group_by", "group_oper" 를 yield_addons/plugins/yield 와 프론트 src 에서 찾아, 누적 맵 집계용 참조가 남았는지 파일:줄로 적으십시오. (query_db 의 group_by 와 저장된 옛 결과를 읽는 프론트 호환 코드는 정상입니다. 지우지 마십시오.)
4. 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_cummap_matrix.py yield_addons/tests/test_map_selection_scope.py -q -p no:cacheprovider -rs
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (새 실패 0)
   프론트(harness_console 에서): npx vitest run src/web/wafer-map-data.test.ts 후 전체 vitest 새 실패 0.
5. dist: 프론트 빌드 방식이 사내에서 dist 를 커밋하는 구조면 harness_console 에서 기존 빌드 명령으로 다시 빌드해 dist 를 갱신하십시오. 프론트 파드가 빌드를 직접 한다면 dist 는 건드리지 않고 그렇게 적습니다.
6. 직접 확인(가능하면 로컬 라우터로): "4SS 최근 2주 설비별 누적맵 보여줘" → 설비별 맵 여러 장(갤러리), "4SS 최근 2주 설비×챔버 누적맵 보여줘" → 행×열 격자가 나오는지, 도구 호출 인자에 aggregate.group_by 가 없고 aggregate.matrix 만 쓰였는지 적으십시오.
7. WEEK_PROGRESS.md 에 결과를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S15. 예전 화면 web_console 제거 (원본 b021aa2d5d, 2026-12-27 추가)

```text
WK-S15 를 하십시오. 예전 채팅 화면 web_console 을 지우는 변경입니다(원본 커밋 b021aa2d5d, 부모 3ce27feefb). 화면은 Y-Agent 화면(yield_addons/yagent_frontend/harness_console) 하나만 남습니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. <클론 폴더>에 b021aa2d5d 이 있으면 git show --stat b021aa2d5d 과 git show b021aa2d5d -- yield_addons/router.py yield_addons/yagent_ui.py yield_addons/tests/test_router.py yield_addons/tests/test_yagent_ui.py 로 원본 차이를 참고하십시오(web_console 삭제분은 파일이 2,574개라 --stat 로만 봅니다). 없으면 아래 할 일만으로 합니다.

배경:
- 주인 결정: 예전 화면 web_console(yield_addons/web_console/ 폴더, 라우터의 /legacy, /legacy/, /yield-ui/* 서빙, --ui console)을 지웁니다. / 와 /index.html 은 항상 Y-Agent 화면입니다.
- 사내 배포는 /legacy/, /yield-ui/* 를 이미 내지 않을 수 있습니다(프론트 설명서 INTERNAL_FRONTEND_PORTING_GUIDE.md 2.1절 표의 "옮기지 않음"). 그래서 먼저 읽기만 해서 사내에 있는 것만 지웁니다. 없는 것은 "없음"으로 적고 넘어갑니다.
- 배포 스크립트가 --ui yagent 를 쓰므로 --ui 인자는 남깁니다(값은 yagent 하나). 환경변수 YIELD_UI 에 예전 값 console 이 남아 있어도 시작은 깨지지 않습니다(경고 로그 뒤 yagent). 명령줄에서 직접 준 --ui console 은 argparse 가 거절합니다.
- 바뀌지 않는 것: Y-Agent 화면 코드와 dist, 화면 브리지(yagent_ui.py 의 /harness/skills·/harness/mcp·/harness/workflows), /harness/* 별칭, 쿠키·Origin 검사, /api/pty 차단, 사번 홈·포트·샌드박스·공용 런타임. Y-Agent dist 의 index.html 이 없으면 원래 dashboard 로 넘기는 동작도 그대로입니다.
바뀐 점(요지, 원본 기준):
- yield_addons/web_console/ 폴더 전체 삭제(추적 파일 2,574개).
- router.py:
  - 지움: UI_DIST 상수, mimetypes import(다른 곳에서 안 쓸 때), handle 의 "/legacy", "/legacy/" 분기, /yield-ui/* 서빙 블록, router.ui == "yagent" 조건, Router 의 ui 필드와 main() 의 ui=args.ui.
  - handle: GET·HEAD 에서 / 와 /index.html 은 _index(yagent_ui.DIST / "index.html", employee), 없으면 경고 "Y-Agent UI dist is missing; falling back to the original dashboard" 뒤 dashboard 로. 그 밖의 경로는 yagent_ui.static_asset(request.path, yagent_ui.DIST) 가 파일을 찾을 때만 내고, 아니면 dashboard 로.
  - UI_CHOICES = ("yagent",). 새 함수 default_ui(environ): YIELD_UI 가 없거나 yagent 면 "yagent", 그 밖의 값이면 log.warning("YIELD_UI=%r is no longer a screen (web_console was removed); serving yagent", value) 뒤 "yagent".
  - --ui 는 choices=UI_CHOICES, default=default_ui(os.environ), 도움말은 yagent 하나뿐이고 배포 스크립트용이라는 뜻으로. 경고가 형식대로 찍히게 logging.basicConfig(...) 를 main() 첫 줄로 옮김.
  - 모듈 docstring: 사용법 줄 [--ui yagent|console] → [--ui yagent], web_console·/legacy/ 문장을 "Y-Agent 화면 하나, --ui 는 호환용, 예전 화면은 2026-12-27 제거" 뜻으로, Environment 줄에 YIELD_UI 설명.
- yagent_ui.py: 모듈 docstring 의 "keeps the older web_console at /legacy/" 부분만 "유일한 화면(예전 화면은 2026-12-27 제거)" 뜻으로. 코드는 그대로.
- tests/test_router.py:
  - ui_router 픽스처: router.UI_DIST 대신 yagent_ui.DIST 를 임시 dist 로 바꾸고(monkeypatch.setattr(yagent_ui, "DIST", dist)), proxy.ui = "console" 줄을 지움. 테스트 파일 위에 import yagent_ui.
  - 그대로 두는 테스트: 쿠키 필요·사번 마커 주입(/ 와 /index.html), 화면 파일이 없으면 dashboard 로 넘어감(yagent_ui.DIST / "index.html" 을 지우고 확인).
  - 옮기는 테스트: /yield-ui/ 자산 테스트를 /assets/... 로. 쿠키 있으면 200·javascript, 없으면 401, 둘 다 dashboard 를 띄우지 않음. 경로 탈출(/assets/../../outside, %2e%2e 형태, /../outside), 없는 파일, dist 안 심볼릭 링크가 dist 밖 파일을 가리킬 때는 dist 밖 파일 내용을 내지 않고 dashboard 로 넘어감(static_asset 은 404 를 던지지 않고 None 을 돌려주므로).
  - 새 테스트: /legacy, /legacy/, /yield-ui/... 는 화면을 내지 않고 dashboard 로 넘어감(응답에 Y-Agent 화면 글자와 yield-employee 표시가 없음). --ui yagent, 인자 없음, YIELD_UI=yagent 는 경고 없이 시작, YIELD_UI=console(+ --ui yagent) 은 경고 하나 뒤 시작, 명령줄 --ui console 은 SystemExit 2. default_ui 단위 테스트.
- tests/test_yagent_ui.py: screens 픽스처에서 console dist 와 monkeypatch.setattr(router, "UI_DIST", ...) 를 지우고, _client 의 ui 인자와 Router(..., ui=ui) 를 지움. 첫 테스트는 / 와 /index.html 이 Y-Agent 화면과 사번 마커를 내는지로. test_console_flag_puts_web_console_back_at_root 대신 /legacy/, /legacy, /yield-ui/assets/... 가 가짜 dashboard 로 넘어가는지 보는 테스트.
- README.md, PORTING.md: web_console·/legacy/·/yield-ui/·--ui console 을 지금 있는 것처럼 적은 곳(Y-Agent 화면 경로 표, --ui 옵션 표, 파일 목록, "YFD-34 M0+M1: legacy chat UI" 절)을 고치고, 과거 기록 절은 크게 다시 쓰지 않고 "제거됨(2026-12-27)"으로 표시.
할 일:
1. 읽기만: 다음을 확인해 WEEK_PROGRESS.md 에 있음/없음과 파일:줄로 적으십시오.
   - <HERMES 루트>/yield_addons/web_console/ 폴더가 있는지, 있으면 <사내 저장소> 맨 위에서 git ls-files <HERMES 루트의 저장소 기준 상대 경로>/yield_addons/web_console 의 파일 수.
   - <HERMES 루트>/yield_addons 의 router.py, yagent_ui.py, tests/test_router.py, tests/test_yagent_ui.py, README.md, PORTING.md 에서 Select-String -SimpleMatch 로 "web_console", "UI_DIST", "/legacy", "yield-ui", "console", "YIELD_UI" 를 찾은 파일:줄.
   - <HERMES 루트>/yield_addons 의 다른 테스트·스크립트에서 "web_console", "UI_DIST", "/legacy", "yield-ui" 를 찾은 파일:줄(위 여섯 파일과 yield_addons/docs, yagent_frontend/PROVENANCE.md 는 빼고).
   - <사내 저장소>/src/ 와 배포 설정(Dockerfile, 매니페스트, 시작 스크립트)에서 "web_console", "/legacy", "yield-ui", "--ui", "YIELD_UI", "UI_DIST", "import router", "Router(" 를 찾은 파일:줄.
2. 지우기(1번에서 web_console 폴더가 있었을 때만): <사내 저장소> 맨 위에서 git rm -r -q <HERMES 루트의 저장소 기준 상대 경로, 슬래시로>/yield_addons/web_console 로 지우십시오(보통 third_party/hermes/yield_addons/web_console). 경로는 정확히 이것 하나만 줍니다. 지운 뒤 그 폴더에 추적하지 않는 파일(node_modules, .tmp, dist 빌드 찌꺼기 등)이 남아 있으면 그 폴더 안의 것만 지워 폴더를 비웁니다. 다른 폴더는 건드리지 않습니다. 폴더가 없었으면 "없음"으로 적고 넘어갑니다.
3. router.py(1번에서 web_console 관련 코드가 있을 때만, 있는 것만): 위 "바뀐 점"의 router.py 항목대로 고치십시오. 사내 router.py 에 원본에 없는 사내 수정이 있으면 살립니다(WK-1 규칙 5). UI_DIST 와 Router.ui 를 지우기 전에 1번 결과에서 그것을 쓰는 다른 곳(<HERMES 루트> 의 다른 파일, src/ 의 import router·Router(..., ui=...))이 없는지 확인하고, 있으면 지우지 말고 질문(WKQ)으로 올리고 멈추십시오. --ui 인자 자체는 지우지 않습니다. _index, yagent_ui.static_asset, 쿠키·Origin 검사, /api/pty 차단, /harness/* 별칭, 사번 홈·샌드박스 코드는 고치지 않습니다.
4. yagent_ui.py docstring, tests/test_router.py, tests/test_yagent_ui.py, README.md, PORTING.md 를 위 "바뀐 점"대로 고치십시오(있는 것만). 테스트는 지우지 말고 옮깁니다. 쿠키 필요·사번 마커 주입, 화면 파일 없을 때 dashboard 로 넘어감, 자산 인증, 경로 탈출·심볼릭 링크 탈출 테스트가 /assets/... 경로로 계속 있어야 합니다. 사내에서 이미 web_console 테스트를 뺐으면 무엇이 빠져 있었는지 적고, 위 새 테스트만 더합니다. yield_addons/yagent_frontend/PROVENANCE.md 는 출처 기록이므로 고치지 않습니다.
5. src/·배포 쪽: 1번에서 <사내 저장소>/src/(회사 게이트웨이)나 배포 스크립트·매니페스트에 /legacy, /yield-ui, web_console, --ui console, YIELD_UI=console 참조가 나왔으면 지우거나 고치지 말고 파일:줄과 무엇을 하는 줄인지를 WEEK_QUESTIONS.md 에 질문(WKQ)으로 올리십시오. 배포 스크립트의 --ui yagent 는 그대로 둡니다(질문 아님). 이 질문의 답이 없어도 2~4번은 할 수 있습니다. 매니페스트의 YIELD_UI=console 은 router.py 가 경고 뒤 yagent 로 시작하므로 급하지 않습니다. 그 값을 빼는 변경은 WK-S8 승인 요청에 함께 넣습니다.
6. 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_router.py yield_addons/tests/test_yagent_ui.py -q -p no:cacheprovider -rs
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (WK-S1 대비 새 실패 0)
   bwrap 테스트의 skip 은 WK-S13 4번대로 기록합니다.
7. 직접 확인(<HERMES 루트>에서, YIELD_UI 를 비운 세션: Remove-Item Env:YIELD_UI -ErrorAction SilentlyContinue):
   & $PY yield_addons/router.py --help | Select-String -SimpleMatch "{yagent}"
   & $PY -c "import sys; sys.path[0:0]=['yield_addons','.']; import router, yagent_ui; print(hasattr(router,'UI_DIST'), router.UI_CHOICES, router.default_ui({'YIELD_UI':'console'}), (yagent_ui.DIST/'index.html').is_file())"
   첫 명령은 {yagent} 가 든 줄이 나와야 하고, 둘째 명령은 YIELD_UI='console' 경고 한 줄 뒤 "False ('yagent',) yagent True" 여야 합니다.
   router.py 를 쓸 때만(Windows PC): WK-S13 6번과 같은 인자에 --ui yagent 를 붙여 라우터를 띄우고 다음을 확인한 뒤 끄십시오(Ctrl+C).
   - curl.exe -s -H "Cookie: lastuser=TEST0001" http://127.0.0.1:<라우터 포트>/ | Select-String -SimpleMatch 'name="yield-employee"' 가 한 줄(/ 가 Y-Agent 화면).
   - curl.exe -s -o NUL -w "%{http_code}" -H "Cookie: lastuser=TEST0001" http://127.0.0.1:<라우터 포트>/legacy/ 가 200 이 아니고(사번 dashboard 의 404), curl.exe -s -H "Cookie: lastuser=TEST0001" http://127.0.0.1:<라우터 포트>/legacy/ | Select-String -SimpleMatch 'yield-employee' 가 아무것도 내지 않음(/legacy/ 가 web_console 을 내지 않음).
   - $env:YIELD_UI = "console" 을 넣은 세션에서 --ui 없이 다시 띄우면 시작 로그에 "YIELD_UI='console' is no longer a screen" 경고가 있고 / 가 위와 같이 Y-Agent 화면인지. 확인 뒤 Remove-Item Env:YIELD_UI.
   게이트웨이나 React 파드가 화면을 내는 구조면 Windows 확인은 할 수 있는 것만 하고, 파드 확인은 WK-S8 4번 뒤 WK-S9 에서 합니다.
8. WEEK_PROGRESS.md 에 결과(1번 있음/없음, 지운 파일 수, 고친 파일, 테스트 passed/failed/skipped 수, 7번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).
하지 말 것: yield_addons/web_console 밖 폴더 지우기, git add -A·git add .·git reset·git stash·checkout/restore 로 되돌리기, --ui 인자나 배포 스크립트의 --ui yagent 지우기, src/·배포 매니페스트·배포 스크립트 직접 고치기(5번은 보고만), Y-Agent 화면 코드·dist·화면 브리지·/harness/* 별칭 고치기, 원본 Hermes 엔진 파일(<HERMES 루트>/yield_addons 밖) 고치기, 테스트 지우기·skip 조건 바꾸기, <클론 폴더> 수정, 비밀값 출력.
```

### WK-S16. Oracle 조회 최적화, 공정명 양표기, PT2H 지원, 테스트 정리 (원본 ea732de8b6, 327b2a7311, 2026-12-27 추가)

```text
WK-S16 을 하십시오. yield 플러그인의 Oracle 조회를 줄이고, 공정명 두 표기와 PT2H 검사를 지원하는 변경입니다(원본 커밋 ea732de8b6, 부모 2a790c8412). 이어서 겹치는 테스트를 정리합니다(원본 커밋 327b2a7311, 부모 ea732de8b6). WK-S15 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. <클론 폴더>에 두 커밋이 없으면 멈추고 주인에게 <클론 폴더> 갱신을 요청하십시오.

배경:
- 기간 리포트 한 번이 큰 테이블 DF_WF_ALL_PRB_V2 를 여러 번, 제품 전체 기간으로 읽고 있었습니다. 필요한 기간만 두 번 읽게 바꿉니다.
- 도메인 사실(주인 확인): 공정명(PROCESS, OPER_DET_DESC, PROC_GBN_CD, OPER_DESC)은 테이블·행에 따라 'PT1H' 또는 'PT1H TEST' 이며 같은 검사입니다. PT1C / PT1C TEST, PT2H / PT2H TEST 도 같습니다. PARAM_NM 은 항상 'PT1H' 입니다. 검사 순서는 FABOUT 이후 PT1H TEST → PT1C TEST → PT2H TEST 입니다.
- 바뀌지 않는 것: 웨이퍼·검사마다 가장 최근 테스트만 세는 규칙, 표의 수치 형식(×100 소수 1자리), 결과에 나오는 검사 이름('PT1H TEST'), 화면 코드와 dist, 설정 템플릿, 원본 Hermes 엔진.
바뀐 점(요지, 원본 기준):
- Oracle 쿼리 계측(oracle.py, __init__.py): 문장이 끝날 때마다 INFO 로그 한 줄 "oracle_sql tool=... tag=... execute_ms=... total_ms=... rows=... error=..." 을 남깁니다. SQL 안의 값과 바인드 값은 남기지 않습니다.
- bounded 단일 패스 리포트 SQL(yield_report_data.py): 최신 테스트 순위를 기간 시작 이후 행에서만 한 번 매깁니다. 기간 리포트는 DF_WF_ALL_PRB_V2 를 두 문장(report_values, report_wafers)으로만 읽고, 월·주·일과 lot 합계는 파이썬에서 더합니다. report_scatter.py 도 같은 행 원본을 씁니다.
- get_latest_measurement(새 파일 latest_measurement.py, registry.py, plugin.yaml): 제품의 최신 측정 시각·측정일을 검사별로 돌려주는 도구입니다. 리포트의 최근 N주/월/일 기준일과 같은 조회를 쓰고, 프로세스 안에서 60초 캐시합니다.
- 제품 목록(fetch_product_codes): 큰 웨이퍼 테이블 대신 DF_ALL_PARA_PRB 에서 읽고 5분 캐시합니다. DF_ALL_PARA_PRB 가 비었을 때만 DF_WF_ALL_PRB_V2 를 읽습니다.
- 공정명 양표기(새 파일 process_names.py): 필터는 컬럼에 함수를 씌우지 않고 IN (두 표기) 로 묶고, 결과에는 'PT1H TEST' 로 통일해 보여 줍니다. 리포트, 산점도, bin 비교, 개별·누적 맵, fail 색, 불량 아이템(wafer_items.py)이 이 규칙을 씁니다. query_db 는 공정명 컬럼의 eq/ne/in 을 두 표기로 넓히고(새 연산 in 추가), 결과와 group_by 에는 저장된 표기를 그대로 냅니다.
- PT2H: DF_ALL_PARA_PRB 에 PT2H 의 YIELD_TABLE='o' 항목이 있는 제품은 수율 리포트·테이블에 PT2H 를 PT1C 다음에 자동으로 넣습니다. 없는 제품의 표는 그대로입니다. 맵의 fail 이름 색도 PT2H 를 지원합니다.
- domain-notes.md: 위 도메인 사실과 get_latest_measurement 사용을 반영하고, 'TEST' 를 붙여 조인하라는 옛 문장을 지웁니다.

바뀐 파일(<클론 폴더>에서 git show --stat ea732de8b6, git show --stat 327b2a7311 로 확인):
- 백엔드 <HERMES 루트>/yield_addons/plugins/yield/: __init__.py, oracle.py, plugin.yaml, wafer_items.py, domain/yield_table_renderer.py, domain/yield_viz.py, instructions/domain-notes.md
- 백엔드 tools/: process_names.py(새 파일), latest_measurement.py(새 파일), load_wafer_maps.py, map_aggregate.py, map_matrix.py, query_db.py, registry.py, report_analysis.py, report_bin_maps.py, report_scatter.py, table_artifact.py, yield_report_data.py
- 테스트 <HERMES 루트>/yield_addons/tests/ (ea732de8b6): test_latest_measurement.py, test_oracle_statement_log.py, test_period_report.py, test_process_names.py, test_pt2h_support.py(새 파일 다섯), conftest.py, test_wafer_map_test_filter.py, test_yield_plugin.py
- 테스트 정리 (327b2a7311): test_map_selection_round2.py, test_map_selection_scope.py, test_plugin_api.py, test_router.py, test_router_alias.py, test_run_tool.py, test_wads_reports.py, test_wafer_png_titles.py, test_yagent_ui.py
- README.md 는 문서라 옮기지 않아도 됩니다.

할 일:
1. 읽기만: <클론 폴더>에서 git show ea732de8b6 -- <위 파일>, git show 327b2a7311 -- <위 파일> 로 차이를 보고, <사내 저장소>의 같은 파일이 원본 부모(2a790c8412)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. 사내에서 따로 고친 부분이 있으면 그 줄을 적습니다.
2. 적용: 같은 파일은 <클론 폴더>의 327b2a7311 버전 내용으로 바꾸고, 다른 파일은 두 커밋의 차이(diff)만 손으로 옮겨 사내 수정은 살리십시오. 새 파일은 그대로 복사합니다. 위 목록 밖 파일은 고치지 않습니다. <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다. 충돌이 판단되지 않으면 파일:줄을 질문(WKQ)으로 올리고 멈추십시오.
   327b2a7311 가 뺀 테스트를 빼는 것은 WK-1 규칙 9 의 "패치에 든 테스트 변경"에 해당합니다. 여기에는 WK-S15 에서 넣은 테스트 일부(/legacy 경로, --ui console 거절, default_ui 단위 테스트, 심볼릭 링크 탈출)도 들어 있습니다. 327b2a7311 에 없는 테스트는 빼지 않습니다. 사내에서만 더한 테스트는 남깁니다.
3. 남은 참조 확인: <사내 저장소>에서 Select-String -SimpleMatch 로 "||' TEST'", "_latest_test_source", "MEASURE_DATE" 를 yield_addons/plugins/yield 에서 찾아 파일:줄로 적으십시오. "||' TEST'" 는 process_names.py 한 곳만, 나머지 둘은 없어야 합니다. 사내에서 더한 코드에 PROCESS = 'PT1H TEST' 처럼 한 표기로만 거르는 곳이 있으면 고치지 말고 파일:줄을 질문(WKQ)으로 올리십시오.
4. 테스트(<HERMES 루트>에서). 핵심 테스트 네 파일은 반드시 돌립니다:
   & $PY -m pytest yield_addons/tests/test_period_report.py yield_addons/tests/test_process_names.py yield_addons/tests/test_pt2h_support.py yield_addons/tests/test_latest_measurement.py -q -p no:cacheprovider -rs   (원본 기준 51 passed)
   전체는 선택입니다. 원본은 yield_addons/tests/ 를 작업 중 최대 555개에서 269 passed, 2 skipped(약 48초)로 줄였습니다. 555 는 커밋된 적 없는 작업 중 숫자이고, 바로 앞 커밋(2a790c8412)은 254개입니다. WK-S1 의 수와 비교할 때 이 점을 감안하십시오. 사내에서는 전체 269개 대신 핵심 테스트 네 파일과 5번 실 DB 점검으로 검증해도 됩니다. 2번에서 손으로 합친 파일이 있으면 전체도 한 번 돌립니다:
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (WK-S1 대비 새 실패 0)
5. 실 DB 점검(읽기만, WK-S10 0번을 지키되 결과 폴더는 build/wads-check 대신 build/s16-check). 인자 JSON 은 WK-S10 1번처럼 & $PY -c 로 UTF-8 로 쓰고 run_tool.py 에 --args-file, --workdir build/s16-check 로 줍니다. <LOT_CD> 는 WKQ 로 주인에게 물은 제품 코드이고, PT2H 표시 항목이 있는 제품이 있으면 하나 더 묻습니다.
   - get_latest_measurement {"lot_cd":"<LOT_CD>"}: 검사별 측정일이 나오는지. 같은 도구에 "test":"PT1H" 와 "test":"PT1H TEST" 를 각각 주면 같은 시각인지.
   - query_db {"table":"DF_WF_ALL_PRB_V2","filters":[...LOT_CD 와 최근 며칠의 MEASURETIME_START...],"group_by":["PROCESS"],"aggregates":[count]}: 사내에 어떤 표기가 저장돼 있는지 적습니다. 정확한 인자 모양은 query_db.py 의 QueryDBInput 을 봅니다.
   - render_yield_table {"lot_cd":"<LOT_CD>","period":{"kind":"recent","weeks":4,"grains":["week"]}}: status 가 success 인지, 걸린 시간, 표의 lot/wafer 수와 PT1H 값이 적용 전 같은 기간 리포트와 같은지. 사내에 'PT1H' 로만 적힌 행이 있으면 그만큼 늘 수 있으므로 차이를 적습니다. PT2H 제품이면 PT2H 열이 PT1C 다음에 있는지, 아니면 PT2H 열이 없는지.
   - 인덱스 확인: 사내 DB 에 DF_WF_ALL_PRB_V2 의 (LOT_CD, PROCESS) 인덱스나 PROCESS 파티션이 있으면, PROCESS IN ('PT1H', 'PT1H TEST') 조건이 그 인덱스나 파티션을 타는지 실행 계획으로 확인하십시오. 앱 계정으로 볼 수 없으면 주인이나 DB 담당자에게 WKQ 로 요청합니다. 인덱스를 만들거나 힌트를 넣지 마십시오. 인덱스도 파티션도 없으면 "없음"으로 적습니다.
   끝나면 build/s16-check 를 지웁니다.
6. WEEK_PROGRESS.md 에 결과(1번 같음/다름, 고친 파일, 3번 참조, 테스트 passed/failed/skipped 수, 5번 점검 결과와 걸린 시간, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 사내 DB 에 쓰기나 인덱스 만들기, 327b2a7311 에 없는 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S17. memory·delegation 툴셋 활성화 및 기존 사번 홈 보정 (원본 441c63a271, 2026-12-28 추가)

```text
WK-S17 을 하십시오. Hermes 원본 도구 가운데 꺼 두었던 memory 와 delegation(delegate_task)을 켜는 변경입니다(원본 커밋 441c63a271, 부모 145689551d). WK-S16 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. <클론 폴더>에 이 커밋이 없으면 멈추고 주인에게 <클론 폴더> 갱신을 요청하십시오.

배경:
- 설정 템플릿의 platform_toolsets.cli 와 platform_toolsets.api_server 는 terminal, file, code_execution, clarify, todo, skills, session_search, yield 만 켜고 있었습니다. 여기에 memory, delegation 을 더합니다.
- 사번 홈의 config.yaml 은 처음 만들 때 템플릿을 복사하므로, 이미 만들어진 홈은 템플릿만 바꿔서는 옛 목록을 그대로 가집니다. router.py 의 _prepare_home 이 이런 홈을 보정합니다.
- 바뀌지 않는 것: 직원이 직접 고친 도구 목록, 다른 플랫폼(예: slack) 목록, 모델 설정, browser·web·tts·image·cron 등 계속 꺼 둔 도구, tool_search·자동 학습·첫 대화 안내 설정, 화면 코드와 dist, 원본 Hermes 엔진.

바뀐 점(요지, 원본 기준):
- config.yaml.template: platform_toolsets.cli 와 platform_toolsets.api_server 에 memory, delegation 을 추가합니다(session_search 다음, yield 앞). 위 주석도 이에 맞게 고칩니다.
- router.py: 직전 기본 목록 PREVIOUS_TOOLSETS = [terminal, file, code_execution, clarify, todo, skills, session_search, yield] 를 둡니다. _prepare_home 에서 기존 사번 홈의 platform_toolsets.cli 또는 api_server 가 이 목록과 정확히 같을 때만 그 플랫폼을 템플릿의 현재 목록으로 바꿉니다. 직원이 직접 고친 목록, 목록이 없는 홈, 첫 템플릿처럼 hermes-cli 를 쓰는 홈은 그대로 둡니다. 새 홈은 템플릿을 그대로 받습니다.
- tests/test_memory_delegation_on.py(새 파일): 새 홈, 직전 기본 목록의 기존 홈, 직접 고친 홈·첫 템플릿 홈·목록 없는 홈을 검증하는 테스트 5개입니다.

바뀐 파일(<클론 폴더>에서 git show --stat 441c63a271 로 확인):
- 백엔드 <HERMES 루트>/yield_addons/: config.yaml.template, router.py
- 테스트 <HERMES 루트>/yield_addons/tests/: test_memory_delegation_on.py(새 파일)

할 일:
1. 읽기만: <클론 폴더>에서 git show 441c63a271 -- <위 파일> 로 차이를 보고, <사내 저장소>의 같은 파일이 원본 부모(145689551d)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. 사내에서 따로 고친 부분이 있으면 그 줄을 적습니다.
2. 적용: 같은 파일은 <클론 폴더>의 441c63a271 버전 내용으로 바꾸고, 다른 파일은 441c63a271 의 차이(diff)만 손으로 옮겨 사내 수정은 살리십시오. 새 파일은 그대로 복사합니다. 위 목록 밖 파일은 고치지 않습니다. <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다. 이미 만들어진 사번 홈의 config.yaml 은 직접 고치지 마십시오. 다음에 그 홈을 준비할 때 _prepare_home 이 보정합니다. 충돌이 판단되지 않으면 파일:줄을 질문(WKQ)으로 올리고 멈추십시오.
3. 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_memory_delegation_on.py -q -p no:cacheprovider -rs   (원본 기준 5 passed)
4. 도구 확인: 템플릿으로 만든 새 홈의 cli·api_server 도구 목록에 memory 와 delegate_task 가 들어 있는지 확인하십시오. 3번 테스트가 이것을 확인합니다. 원본에서는 두 플랫폼 모두 도구가 25개였습니다. 도구 이름 전체나 설정 값은 출력하지 말고, 플랫폼별 도구 수와 memory·delegate_task 포함 여부만 적으십시오.
5. WEEK_PROGRESS.md 에 결과(1번 같음/다름, 고친 파일, 테스트 passed/failed/skipped 수, 4번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤). 이미 떠 있는 라우터는 다시 시작해야 반영됩니다. 재시작은 배포(WK-S8)에서 합니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 기존 사번 홈 config.yaml 직접 수정, 직접 고친 도구 목록 덮어쓰기, 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S18. 웨이퍼 맵 갤러리 필터·표시 수정 (원본 901d0c4cbf, a9cc5e9763, 2026-12-28 추가)

```text
WK-S18 을 하십시오. 세션 웨이퍼 맵 갤러리에 무엇이 들어가고 어떻게 보이는지를 고치는 변경입니다. 백엔드(원본 커밋 901d0c4cbf, 부모 2f3b1553d9)와 화면(원본 커밋 a9cc5e9763, 부모 901d0c4cbf) 두 커밋입니다. WK-S17 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. <클론 폴더>에 두 커밋이 없으면 멈추고 주인에게 <클론 폴더> 갱신을 요청하십시오.
화면 폴더(harness_console)는 WK-S6 과 같은 예외로, 이 단계에 한해 아래 목록의 src 파일 11개와 dist 만 바꿉니다. 먼저 프론트 파드 이미지가 실제로 이 harness_console/dist 를 쓰는지 배포 설정(Dockerfile 의 COPY)에서 확인하십시오. 다른 dist 를 쓰면 질문(WKQ)으로 올리고 멈추십시오.

배경:
- LOT 이 여럿인 결과는 LOT 마다 PNG 가 있는데 갤러리 카드에는 첫 LOT 의 PNG 한 장만 보였습니다. 모든 LOT 의 PNG 를 3열 타일로 보이고, 타일을 누르면 확대합니다.
- 매트릭스 결과는 누적 그림(PNG)이 먼저 보이고 "매트릭스 열기"를 눌러야 매트릭스가 나왔습니다. 이제 매트릭스를 처음부터 엽니다.
- 같은 맵 PNG 가 채팅 본문과 갤러리에 두 번 보였습니다. 본문에는 "<제목> · 갤러리에서 보기" 버튼만 남깁니다. WK-S6 에서 넣은 본문 그림과 같은 폭 CSS 는 이 변경으로 없어집니다.
- 갤러리에 넣을지를 도구 이름(load_wafer_maps)으로 정해서, 분석 리포트의 주차별 BIN 누적 맵은 갤러리에 나오지 않았습니다. 이제 아티팩트 kind(wafer-map, matrix)로 정합니다.
- 바뀌지 않는 것: 일반 표, 산점도, WADS 리포트, CSV, execute_code 가 /outputs/ 에 만든 파일은 계속 갤러리에 나오지 않습니다. 맵 집계와 수치, 리포트 내용, 도구 인자, 설정 템플릿, 원본 Hermes 엔진도 그대로입니다.

바뀐 점(요지, 원본 기준):
- results.py is_wafer_map(tool_name, refs): 도구 이름을 보지 않고, refs 에 kind 가 wafer-map 또는 matrix 인 것이 하나라도 있으면 True 입니다. 인자 모양은 그대로라 부르는 쪽(results.py, dashboard/plugin_api.py)은 고치지 않습니다.
- tools/report_bin_maps.py: 주차별 BIN 누적 맵 아티팩트에 kind='wafer-map' 을 넣습니다. kind 가 없으면 results.py 가 load_wafer_maps 가 아닌 도구의 HTML 을 'html' 로 저장하기 때문입니다. 같은 리포트의 표와 산점도에는 kind 를 넣지 않습니다.
- wafer-map-gallery.tsx: 새 컴포넌트 WaferPngTiles({refs}) 가 PNG 마다 타일 버튼(이름 "<제목> 맵 확대")을 그리고, 누르면 원본 PNG 를 대화 상자로 크게 보입니다. 닫으면 포커스가 누른 타일로 돌아갑니다. 기존 캔버스 맵 확대(MapZoom)와 새 PNG 확대는 공용 ZoomDialog 하나를 씁니다.
- wafer-map-gallery.css: 타일 안 그림 폭 100%, 확대 창 .wafer-png-zoom(폭 min(1500px, 96vw), 그림 높이 80dvh 이하). 3열은 이미 있던 .wafer-map-grid 를 그대로 씁니다.
- session-wafer-gallery.tsx ResultCard: 처음 보이는 것은 matrix HTML 이 있으면 매트릭스, 없고 PNG 가 있으면 PNG 전체, PNG 도 없으면 첫 HTML(예: 리포트 BIN 누적 맵)입니다. openedId 는 undefined(아직 고르지 않음)와 null(사용자가 미리보기로 돌아감)을 구분합니다. 그래서 목록이 새로 고쳐져도 "미리보기로 돌아가기"를 누른 상태가 유지됩니다.
- artifact-presentation.tsx: 본문의 맵은 PNG 와 HTML 모두 버튼만 그립니다. 누르면 갤러리 카드로 스크롤하고 포커스를 줍니다. 카드가 없으면 새 탭을 엽니다. kind 가 matrix 면 /?matrix_viewer=<주소> 뷰어, 아니면 원본 주소입니다. 새 속성 image 가 있으면 결과 요약이 올 때까지 아무것도 그리지 않아 그림이 잠깐 보였다 사라지지 않습니다. 요약 조회가 실패하거나 맵이 아니면 원래 그림을 보입니다.
- markdown-text.tsx MarkdownImage: ArtifactPresentation 에 image 속성을 줍니다.
- web.css: .web-inline-map-reference 규칙과 주석을 지웁니다. web-layout.test.tsx 의 같은 폭 테스트 1건도 대상이 없어져 지웁니다.

바뀐 파일(<클론 폴더>에서 git show --stat 901d0c4cbf 와, git show --stat a9cc5e9763 -- yield_addons/yagent_frontend/harness_console/src 로 확인):
- 백엔드 <HERMES 루트>/yield_addons/plugins/yield/: results.py, tools/report_bin_maps.py
- 백엔드 테스트 <HERMES 루트>/yield_addons/tests/: test_plugin_api.py, test_process_names.py
- 화면 <HERMES 루트>/yield_addons/yagent_frontend/harness_console/src/web/: artifact-presentation.tsx, session-wafer-gallery.tsx, wafer-map-gallery.tsx, wafer-map-gallery.css, web.css
- 화면 src/hermes/components/assistant-ui/: markdown-text.tsx
- 화면 테스트 src/web/: artifact-presentation.test.tsx, session-html-artifacts.test.tsx, session-wafer-gallery.test.tsx, wafer-map-gallery.test.tsx, web-layout.test.tsx
- 화면 dist: harness_console/dist (다시 빌드한 결과. assets 의 해시 파일 73개가 새 이름으로 바뀌고 index.html 이 수정됨)
- README.md 는 문서라 옮기지 않아도 됩니다.

할 일:
1. 읽기만: <클론 폴더>에서 git show 901d0c4cbf -- <위 백엔드 파일>, git show a9cc5e9763 -- <위 화면 파일> 로 차이를 보고(dist 차이는 보지 않습니다), <사내 저장소>의 같은 파일이 원본 부모(2f3b1553d9)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. 사내에서 따로 고친 부분이 있으면 그 줄을 적습니다. WK-S6 을 건너뛰었거나 "웹 화면 폴더 없음"으로 끝났으면 화면 쪽은 하지 말고 그렇게 적은 뒤 백엔드만 합니다.
2. 적용: 같은 파일은 <클론 폴더>의 a9cc5e9763 버전 내용으로 바꾸고, 다른 파일은 두 커밋의 차이(diff)만 손으로 옮겨 사내 수정은 살리십시오. 위 목록 밖 파일은 고치지 않습니다. <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다. 충돌이 판단되지 않으면 파일:줄을 질문(WKQ)으로 올리고 멈추십시오. web-layout.test.tsx 의 테스트 1건을 빼는 것과 test_plugin_api.py 의 옛 테스트를 바꾸는 것은 WK-1 규칙 9 의 "패치에 든 테스트 변경"에 해당합니다.
3. 남은 참조 확인: Select-String -SimpleMatch 로 "web-inline-map-reference" 를 harness_console/src 에서 찾으십시오. 한 곳도 없어야 합니다. yield_addons/plugins/yield 에서는 "load_wafer_maps" 로 갤러리 여부를 정하는 코드가 results.py is_wafer_map 에 남지 않았는지 확인하십시오. results.py 의 kind 기본값 줄과 도구 등록의 "load_wafer_maps" 는 정상이니 지우지 마십시오.
4. 백엔드 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_plugin_api.py yield_addons/tests/test_process_names.py -q -p no:cacheprovider -rs   (원본 기준 57 passed)
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 277 passed, 2 skipped. 사내에서는 WK-S17 뒤 대비 새 실패 0)
   & $PY -m ruff check --config ./ruff.pre-commit.toml yield_addons/plugins/yield/results.py yield_addons/plugins/yield/tools/report_bin_maps.py yield_addons/tests/test_plugin_api.py yield_addons/tests/test_process_names.py   (원본 ruff 0.15.22 로 통과. ruff 나 설정 파일이 없으면 새로 설치하지 말고 "미실시"로 적습니다)
5. 화면 테스트와 빌드(harness_console 에서). FRONTEND_DECISIONS.md 의 WD-1(사내 npm 미러) 답을 따릅니다.
   - 미러가 있으면: node_modules 가 없을 때만 npm.cmd ci 를 하고 다음을 차례로 돌리십시오.
     .\node_modules\.bin\vitest.cmd run src/web/artifact-presentation.test.tsx src/web/session-html-artifacts.test.tsx src/web/session-wafer-gallery.test.tsx src/web/wafer-map-gallery.test.tsx src/web/web-layout.test.tsx   (원본 기준 31 passed)
     .\node_modules\.bin\vitest.cmd run   (원본 기준 5978 passed, 98 skipped. 사내에서는 새 실패 0)
     npm.cmd run build   (tsc 검사 뒤 dist 를 다시 만듭니다. 이 단계에 한해 허락)
   - 미러가 없으면: WK-S6 2번의 "미러가 없으면" 방법대로 하되, 반입본은 원본 커밋 a9cc5e9763 시점의 harness_console/dist 입니다. 백업 폴더는 docs/porting/week/dist-backup-s18 로 합니다. 화면 소스에 사내 수정이 있으면 반입본에는 그 수정이 없으므로 바꾸지 말고 질문(WKQ)으로 올리고 멈추십시오. vitest 는 "미실시(npm 미러 없음)"로 적습니다.
6. dist 확인: 새 dist/index.html 이 가리키는 /assets/ 파일이 모두 있는지, assets 안 CSS 에 "wafer-png-zoom" 이 있고 "web-inline-map-reference" 가 없는지 확인하십시오. 해시 파일 이름은 빌드마다 정해지므로 원본 이름과 비교하지 않습니다. 옛 해시 파일과 새 해시 파일이 섞이지 않게 dist 는 폴더 전체를 한 번에 바꿉니다.
7. 직접 확인(가능하면 로컬 라우터로. 라우터를 다시 시작하고 브라우저를 새로 고친 뒤 합니다):
   - LOT 3개 이상의 맵을 물으면 갤러리 카드에 모든 LOT 의 PNG 가 넓은 화면에서 3열로 보이고, 타일을 누르면 확대되는지. 본문에는 그림 없이 "갤러리에서 보기" 버튼만 있는지.
   - 행×열 누적 맵을 물으면 카드에 매트릭스가 바로 열려 있고, "미리보기로 돌아가기"로 PNG 를 볼 수 있는지.
   - 분석 리포트를 새로 만들면 주차별 BIN 누적 맵만 갤러리에 들어가고, 표와 산점도는 채팅에만 있는지.
8. WEEK_PROGRESS.md 에 결과(1번 같음/다름, 고친 파일, 3번 참조, 테스트 passed/failed/skipped 수, dist 를 만든 방법, 7번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

주의:
- 이미 저장된 리포트 결과에는 kind 가 소급되지 않습니다. 결과를 만들 때 kind 를 artifacts.json 에 저장하기 때문입니다. 예전 리포트의 BIN 누적 맵은 계속 채팅에만 보이고, 새로 만든 리포트부터 갤러리에 나옵니다. 저장된 artifacts.json 을 고치지 마십시오.
- 백엔드 파이썬 변경은 떠 있는 라우터와 사번 dashboard 를 다시 시작해야 반영됩니다. 화면은 새 dist 가 배포된 뒤 브라우저를 새로 고쳐야 반영됩니다. 재시작은 배포(WK-S8)에서 합니다.
- 백엔드와 화면은 함께 배포합니다. 화면만 먼저 나가면 리포트 BIN 누적 맵이 갤러리에 나오지 않습니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 저장된 결과 파일(artifacts.json) 수정, 표·산점도·WADS·CSV 에 wafer-map kind 넣기, 위 두 커밋에 없는 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S19. 웨이퍼 맵 갤러리 A/B/C 보기 전환 모드 (원본 7f662a4b25, 2026-12-29 추가)

참고: A/B/C 전환은 WK-S23 에서 없어지고 서랍과 답변 안에서 보기만 남습니다. WK-S23 이 이 단계의 파일을 고치므로 순서대로 이 단계도 합니다. WK-S23 까지 이어서 옮긴다면 B, C 의 화면 확인은 생략하고 "WK-S23 에서 대체"로 적어도 됩니다.

```text
WK-S19 를 하십시오. 세션 웨이퍼 맵 갤러리를 보는 방식을 A 서랍, B 분할, C 비교 가운데 고를 수 있게 하는 화면 변경입니다. 원본 커밋은 7f662a4b25(부모 4aa94bfc5d) 하나이고 백엔드 변경은 없습니다. WK-S18 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. <클론 폴더>에 이 커밋이 없으면 멈추고 주인에게 <클론 폴더> 갱신을 요청하십시오.
화면 폴더(harness_console)는 WK-S18 과 같은 예외로, 이 단계에 한해 아래 목록의 src 파일 13개와 dist 만 바꿉니다. WK-S18 의 화면 쪽을 하지 않았으면(웹 화면 폴더 없음, 다른 dist 사용) 이 단계도 하지 말고 그렇게 적은 뒤 멈추십시오.

배경:
- 지금까지 갤러리는 대화 아래에 항상 펼쳐져 화면 높이의 40%까지 차지했습니다. 이제 입력창 위에는 "웨이퍼 맵 N건" 요약 막대만 두고, 갤러리는 오른쪽 패널에서 봅니다.
- 전환 방법은 세 가지입니다.
  - 요약 막대의 "A 서랍", "B 분할", "C 비교" 버튼을 누릅니다.
  - 주소에 /?gallery=a, b, c 를 붙입니다. drawer, split, compare 도 되고 대소문자는 가리지 않습니다.
  - 버튼으로 고른 방식은 브라우저 localStorage 의 yagent_gallery_mode 에 drawer, split, compare 로 저장되어 다음에 열 때 그대로 적용됩니다.
- 우선순위는 주소, 저장된 값, 기본값(A 서랍) 순서입니다. 모르는 값은 무시합니다. 주소로 연 방식은 저장하지 않습니다. 버튼을 누르면 새 방식을 저장하고 주소에서 gallery 만 지웁니다. 그래서 새로 고쳐도 방금 고른 방식이 유지됩니다.
- WK-S18 까지 정한 필터·표시 규칙 6가지는 그대로입니다.
  (1) 갤러리에는 kind 가 wafer-map, matrix 인 아티팩트만 넣습니다.
  (2) LOT 이 여럿이면 모든 LOT 의 PNG 를 넓은 화면에서 3열 타일로 보이고, 누르면 확대합니다.
  (3) 매트릭스 결과는 매트릭스를 처음부터 엽니다.
  (4) 채팅 본문의 맵은 그림 대신 "<제목> · 갤러리에서 보기" 버튼만 보입니다.
  (5) 새로 만든 분석 리포트의 주차별 BIN 누적 맵은 갤러리에 나옵니다.
  (6) 일반 표, 산점도, WADS 리포트, CSV, execute_code 가 /outputs/ 에 만든 파일은 갤러리에 나오지 않습니다.
- 바뀌지 않는 것: 백엔드, 맵 집계와 수치, 도구 인자, 설정 템플릿, 원본 Hermes 엔진.

방식별 동작:
- A 서랍(기본값): "갤러리 열기"를 누르면 오른쪽에서 폭 760px 이하의 서랍이 열리고 모든 결과 카드가 보입니다. "닫기" 버튼, 바깥 배경(백드롭), ESC 로 닫고, 포커스는 "갤러리 열기"로 돌아갑니다. 맵 확대 창이 떠 있으면 ESC 는 확대 창만 닫습니다.
- B 분할: 창 폭이 1180px 이상이면 왼쪽은 채팅, 오른쪽은 고정된 갤러리(워크벤치)입니다. 갤러리 폭은 42vw 이고 480px~960px 로 제한됩니다. 결과를 한 번에 하나씩 보이고, 아래쪽 칩으로 다른 결과를 고릅니다. 고르기 전에는 가장 최근 결과를 따라가고, 고른 뒤에는 그 결과를 유지합니다. 1180px 보다 좁으면 A 와 같은 서랍으로 동작합니다.
- C 비교: 요약 막대 아래에 세션의 모든 맵 PNG 가 가로 타일 한 줄로 나옵니다. 그림을 누르면 한 장을 확대합니다. 그림 아래 제목을 누르면 비교 대상으로 고르며 최대 2장입니다. 2장을 고르면 "나란히 비교 (2/2)"가 켜지고, 누르면 고른 순서대로 두 장을 한 창에 나란히 보입니다. 서로 다른 결과의 맵도 비교할 수 있습니다. PNG 가 없는 결과는 "매트릭스 열기: <제목>" 또는 "맵 열기: <제목>" 칩으로 나오고, 누르면 서랍에서 그 카드를 엽니다. 갤러리 전체는 A 와 같은 서랍으로 봅니다.
- 공통: 본문의 "갤러리에서 보기" 버튼은 세 방식 모두에서 해당 카드를 보이고 포커스를 줍니다. 맵 결과가 없는 세션에는 요약 막대와 패널이 없습니다. 다른 세션으로 가면 서랍을 닫고 고른 결과를 잊습니다.

바뀐 점(요지, 원본 기준):
- gallery-state.ts(새 파일): 방식($galleryMode), 서랍 열림($galleryOpen), 고른 결과($gallerySelected) 상태와, 주소·localStorage 를 읽고 쓰는 함수입니다. localStorage 를 쓸 수 없어도 그 화면에서는 전환됩니다. revealGalleryResult(result_id) 는 카드가 있으면 서랍을 열고 스크롤과 포커스를 옮긴 뒤 true 를, 없으면 false 를 돌려줍니다.
- session-gallery.tsx(새 파일): GalleryBar 는 요약 막대, 전환 버튼, 목록 조회 실패 안내를 그립니다. GalleryPanel 은 세 방식이 함께 쓰는 패널 하나이고 data-layout 만 drawer, split 으로 바뀝니다. 그래서 방식을 바꿔도 결과 목록을 다시 조회하거나 열린 매트릭스를 다시 불러오지 않습니다.
- wafer-compare.tsx(새 파일): C 비교의 타일 줄과 나란히 비교 창(CompareStrip)입니다.
- session-gallery.css(새 파일): 요약 막대, 서랍, 분할, 비교 스타일입니다. 650px 이하에서는 비교 창의 두 장을 위아래로 놓습니다.
- session-wafer-gallery.tsx: 결과 목록 조회와 맵 판정을 sessionResultsQuery, waferRefs, useWaferResults 로 나눠 막대와 패널이 같은 목록을 씁니다. 새 속성 selectedId 가 있으면 그 카드만 보이고 나머지는 숨깁니다. 보일 맵이 없는 결과는 건수에 넣지 않습니다.
- HermesWebApp.tsx: 대화 아래의 SessionWaferGallery 를 빼고, 입력창 위에 GalleryBar, 채팅 영역 끝에 GalleryPanel 을 넣습니다.
- artifact-presentation.tsx: 본문 버튼이 revealGalleryResult 를 부릅니다. 카드가 없으면 전처럼 새 탭을 엽니다.
- wafer-map-gallery.tsx: ZoomDialog 와 ZoomSelection 을 export 합니다. 동작은 그대로입니다.
- web.css: .web-session-maps 의 max-height:40vh 와 위 테두리를 뺍니다.

바뀐 파일(<클론 폴더>에서 git show --stat 7f662a4b25 -- yield_addons/yagent_frontend/harness_console/src 로 확인):
- 화면 수정 <HERMES 루트>/yield_addons/yagent_frontend/harness_console/src/web/: HermesWebApp.tsx, artifact-presentation.tsx, session-wafer-gallery.tsx, wafer-map-gallery.tsx, web.css
- 화면 신규 src/web/: gallery-state.ts, session-gallery.tsx, session-gallery.css, wafer-compare.tsx
- 화면 테스트 신규 src/web/: gallery-state.test.tsx, session-gallery.test.tsx, wafer-compare.test.tsx, gallery-test-utils.tsx(세 테스트가 함께 쓰는 도우미)
- 화면 dist: harness_console/dist (다시 빌드한 결과. assets 의 해시 파일 73개가 새 이름으로 바뀌고 index.html 이 수정됨)

할 일:
1. 읽기만: <클론 폴더>에서 git show 7f662a4b25 -- <위 src 파일> 로 차이를 보십시오(dist 차이는 보지 않습니다). <사내 저장소>의 수정 대상 5개가 원본 부모(4aa94bfc5d)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. 신규 8개와 같은 이름의 파일이 사내에 이미 있으면 덮어쓰지 말고 질문(WKQ)으로 올리고 멈추십시오.
2. 적용: 신규 8개는 <클론 폴더>의 7f662a4b25 버전을 그대로 복사하십시오. 수정 5개 가운데 같은 파일은 7f662a4b25 버전 내용으로 바꾸고, 다른 파일은 차이(diff)만 손으로 옮겨 사내 수정은 살리십시오. 위 목록 밖 파일과 <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다. 충돌이 판단되지 않으면 파일:줄을 질문(WKQ)으로 올리고 멈추십시오.
3. 남은 참조 확인: harness_console/src/web 의 두 파일을 Select-String -SimpleMatch 로 확인하십시오. HermesWebApp.tsx 에 "SessionWaferGallery" 가 없어야 합니다(이제 session-gallery.tsx 가 부릅니다). web.css 의 .web-session-maps 규칙에 "40vh" 가 없어야 합니다.
4. 화면 테스트와 빌드(harness_console 에서). FRONTEND_DECISIONS.md 의 WD-1(사내 npm 미러) 답을 따릅니다. 원본의 검증 명령은 npm run test:protocol && npm run build 입니다. Windows PowerShell 5.1 은 && 를 지원하지 않으므로 아래처럼 나눠 돌립니다.
   - 미러가 있으면: node_modules 가 없을 때만 npm.cmd ci 를 하고 다음을 차례로 돌리십시오. 앞 명령이 실패하면 다음으로 가지 않습니다.
     .\node_modules\.bin\vitest.cmd run src/web/gallery-state.test.tsx src/web/session-gallery.test.tsx src/web/wafer-compare.test.tsx   (원본 기준 36 passed)
     npm.cmd run test:protocol   (원본 기준 6014 passed, 98 skipped. 사내에서는 WK-S18 뒤 대비 새 실패 0)
     npm.cmd run build   (tsc 검사 뒤 dist 를 다시 만듭니다. 이 단계에 한해 허락)
   - 미러가 없으면: WK-S6 2번의 "미러가 없으면" 방법대로 하되, 반입본은 원본 커밋 7f662a4b25 시점의 harness_console/dist 입니다. 백업 폴더는 docs/porting/week/dist-backup-s19 로 합니다. 화면 소스에 사내 수정이 있으면 반입본에는 그 수정이 없으므로 바꾸지 말고 질문(WKQ)으로 올리고 멈추십시오. vitest 는 "미실시(npm 미러 없음)"로 적습니다.
5. dist 확인: 새 dist/index.html 이 가리키는 /assets/ 파일이 모두 있는지 확인하십시오. assets 안 JS 에 "yagent_gallery_mode", CSS 에 "web-gallery-panel" 과 "wafer-compare-pair" 가 있어야 합니다. 해시 파일 이름은 원본과 비교하지 않습니다. 옛 해시 파일과 새 해시 파일이 섞이지 않게 dist 는 폴더 전체를 한 번에 바꿉니다.
6. 화면 확인(가능하면 로컬 라우터로. 브라우저를 새로 고친 뒤 합니다). LOT 3개 이상의 맵 결과와 행×열 누적 맵 결과가 함께 있는 세션을 씁니다.
   - 기본값: localStorage 의 yagent_gallery_mode 를 지우고 gallery 없는 주소로 열면 "A 서랍"이 선택되어 있고, 서랍은 닫혀 있고, 입력창 위에 "웨이퍼 맵 N건"이 보이는지.
   - A: "갤러리 열기"로 서랍이 열리고 "닫기", 배경 클릭, ESC 로 각각 닫히는지. LOT 타일이 3열이고 매트릭스가 바로 열려 있는지. 타일을 확대한 상태의 ESC 는 확대 창만 닫는지.
   - B: 창 폭 1180px 이상에서 채팅과 갤러리가 겹치지 않고 나란히 보이는지. 아래쪽 칩을 누르면 결과가 바뀌는지. 창을 1180px 보다 좁히면 "갤러리 열기" 버튼이 나오고 서랍으로 동작하는지.
   - C: 타일 줄이 가로로 스크롤되는지. 두 장을 고르면 다른 타일의 제목 버튼이 꺼지고, "나란히 비교 (2/2)"로 두 장이 한 창에 보이는지.
   - 전환: /?gallery=b 로 열면 B 인지. 그 상태에서 "C 비교"를 누르면 주소에서 gallery 가 없어지고, 새로 고쳐도 C 인지.
   - 본문 버튼: A, B, C 각각에서 "갤러리에서 보기"를 누르면 해당 카드가 보이는지.
   - 규칙 유지: 표, 산점도, WADS 리포트, CSV 만 있는 세션에는 요약 막대가 없는지.
7. WEEK_PROGRESS.md 에 결과(1번 같음/다름, 고친 파일, 3번 참조, 테스트 passed/failed/skipped 수, dist 를 만든 방법, 6번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

주의:
- 방식은 브라우저마다 저장됩니다. 사번 홈이나 서버에는 저장하지 않으므로, 다른 PC 나 다른 브라우저에서는 A 서랍으로 시작합니다.
- ESC 는 포커스가 서랍 안에 있을 때 서랍을 닫습니다. 매트릭스 틀(iframe) 안을 누른 뒤에는 ESC 가 틀로 가므로 "닫기"나 배경을 누릅니다.
- 화면만 바뀌므로 백엔드 재시작은 필요 없습니다. 새 dist 가 배포된 뒤 브라우저를 새로 고치면 반영됩니다.
하지 말 것: 백엔드 수정, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 갤러리 필터 규칙 바꾸기, 기본값을 A 서랍이 아닌 것으로 바꾸기, 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S20. execute_code 이미지 자동 수거와 plt.show() 자동 저장 (원본 a9ad5f6ff9, 2026-12-29 추가)

```text
WK-S20 을 하십시오. 모델이 execute_code 로 만든 PNG·JPEG 그림을 답변에 보이게 하는 백엔드 변경입니다. 원본 커밋은 a9ad5f6ff9(부모 98833e4200) 하나입니다. WK-S19 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. <클론 폴더>에 이 커밋이 없으면 멈추고 주인에게 <클론 폴더> 갱신을 요청하십시오.
화면 소스는 테스트 파일 1개만 바뀌고 dist 는 바뀌지 않습니다. dist 를 다시 빌드하지 마십시오. WK-S19 를 "웹 화면 폴더 없음"으로 끝냈으면 화면 테스트 파일만 빼고 나머지를 합니다.

배경:
- 채팅 화면은 yield 아티팩트 주소(/api/plugins/yield/artifacts/)의 그림만 그립니다. 모델이 execute_code 로 아무 폴더에나 저장한 그림은 답변에 나오지 않았습니다.
- 서버에는 화면이 없어서 plt.show() 를 불러도 그림이 남지 않았습니다.
- 이제 execute_code 실행 중 사번 작업 폴더에 저장된 그림을 플러그인이 찾아 아티팩트로 공개합니다. 모델이 최종 답변에 그 링크를 넣지 않았으면 답변 끝에 그림을 붙입니다. plt.show() 는 그림을 PNG 로 저장하고, 그 파일도 같은 방법으로 보입니다.
- 바뀌지 않는 것: 웨이퍼 맵 갤러리(이 그림은 kind 가 file 이라 갤러리에 들어가지 않습니다), 맵 집계와 수치, 도구 목록과 인자, 지침 파일(instructions), 원본 Hermes 엔진, dist.

수거 규칙:
- 대상: 실행이 시작된 뒤 사번 작업 폴더 안에 새로 저장되거나 다시 저장된 .png, .jpg, .jpeg 파일. 하위 폴더도 봅니다.
- 제외: 점(.)으로 시작하는 폴더, yield_results 폴더, 링크, 0바이트 파일, 20MB 를 넘는 파일, 작업 폴더 밖 파일. SVG 도 제외합니다(스크립트를 담을 수 있음).
- 실행 한 번에 최신 12장까지입니다. 넘으면 모델에게 몇 장 중 몇 장만 보이는지 알립니다. 폴더 검색은 최대 5초입니다.
- 같은 파일을 한 답변 안에서 다시 그리면 마지막 것만 답변 끝에 붙입니다.
- 같은 사번의 다른 대화에서 execute_code 가 동시에 돌면, 자기 코드나 출력에 파일 이름이 나온 그림만 가져갑니다.

바뀐 점(요지, 원본 기준):
- plugins/yield/code_images.py(새 파일): 훅 네 개입니다. pre_tool_call 은 실행 시작 시각을 적고, transform_tool_result 는 새 그림을 yield_results 의 결과 하나로 복사해 공개하고 도구 결과에 artifact_refs 와 artifact_note 를 넣습니다. transform_llm_output 은 최종 답변에 없는 그림의 markdown 을 끝에 붙이고, on_session_end 는 그 답변의 상태를 지웁니다.
- plugins/yield/__init__.py, plugin.yaml: 위 훅을 등록하고 provides_hooks 에 적습니다.
- plugins/yield/results.py artifact_ref: image/png 만이 아니라 image/* 모두 그림 markdown(![제목](주소))으로 만듭니다.
- plugins/yield/dashboard/plugin_api.py: INLINE_MIMES 에 image/jpeg 를 더해 JPEG 도 내려받기가 아니라 화면에 바로 보입니다.
- mpl/yield_mpl_backend.py(새 폴더, 새 파일): matplotlib 백엔드입니다. plt.show() 를 부르면 열린 figure 를 모두 <현재 폴더>/outputs/figure_<시각>_<번호>.png 로 저장하고 닫은 뒤 "Figure saved: <경로>" 를 출력합니다.
- router.py _environment: 사번 dashboard 환경에 MPLBACKEND=module://yield_mpl_backend 를 넣고, PYTHONPATH 맨 앞에 yield_addons/mpl 을 더합니다.
- config.yaml.template: terminal.env_passthrough: [MPLBACKEND] 를 더합니다. execute_code 는 모르는 환경변수를 버리므로 이 설정이 없으면 MPLBACKEND 가 전달되지 않습니다.
- router.py _prepare_home: 기존 사번 홈의 config.yaml 에 MPLBACKEND 가 없으면 한 번 더합니다. 직원이 넣어 둔 다른 env_passthrough 값과 나머지 설정은 그대로 둡니다.
- start_dashboard.sh: 라우터와 같은 MPLBACKEND, PYTHONPATH 를 export 합니다. config.yaml 은 고치지 않습니다.

바뀐 파일(<클론 폴더>에서 git show --stat a9ad5f6ff9 로 확인. README.md 를 포함해 14개):
- 백엔드 수정 <HERMES 루트>/yield_addons/: config.yaml.template, router.py, start_dashboard.sh, plugins/yield/__init__.py, plugins/yield/plugin.yaml, plugins/yield/results.py, plugins/yield/dashboard/plugin_api.py
- 백엔드 신규 <HERMES 루트>/yield_addons/: plugins/yield/code_images.py, mpl/yield_mpl_backend.py
- 백엔드 테스트 <HERMES 루트>/yield_addons/tests/: test_code_images.py(새 파일), test_memory_delegation_on.py, test_yield_plugin.py
- 화면 테스트 <HERMES 루트>/yield_addons/yagent_frontend/harness_console/src/web/: session-html-artifacts.test.tsx
- README.md 는 문서라 옮기지 않아도 됩니다.

할 일:
1. 읽기만: <클론 폴더>에서 git show a9ad5f6ff9 -- <위 파일> 로 차이를 보고, <사내 저장소>의 수정 대상 10개(백엔드 7, 백엔드 테스트 2, 화면 테스트 1)가 원본 부모(98833e4200)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. 신규 3개와 같은 이름의 파일이 사내에 이미 있으면 덮어쓰지 말고 질문(WKQ)으로 올리고 멈추십시오.
   사번 dashboard 를 누가 띄우는지 WK-S13 1번 기록에서 찾아 적으십시오(router.py, 게이트웨이, start_dashboard.sh).
2. 적용: 신규 3개는 <클론 폴더>의 a9ad5f6ff9 버전을 그대로 복사하십시오. 수정 10개 가운데 같은 파일은 a9ad5f6ff9 버전 내용으로 바꾸고, 다른 파일은 차이(diff)만 손으로 옮겨 사내 수정은 살리십시오. start_dashboard.sh 는 줄 끝을 LF 로 둡니다. 위 목록 밖 파일과 <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다. 충돌이 판단되지 않으면 파일:줄을 질문(WKQ)으로 올리고 멈추십시오.
   게이트웨이가 router.py 대신 사번 dashboard 를 띄우거나 사번 config.yaml 을 만들면, router.py 변경은 적용하되 게이트웨이는 고치지 마십시오. 대신 환경변수를 넣는 곳(MPLBACKEND, PYTHONPATH)과 config.yaml 을 만드는 곳(terminal.env_passthrough)의 파일:줄을 질문(WKQ)으로 올리십시오. 이 답이 반영되기 전에는 저장한 그림은 보이지만 plt.show() 의 그림은 보이지 않습니다.
3. 남은 참조 확인: <HERMES 루트>/yield_addons 에서 Select-String -SimpleMatch 로 확인하십시오.
   - results.py 에 file.mime == "image/png" 가 없고 file.mime.startswith("image/") 가 있어야 합니다.
   - plugin.yaml 의 provides_hooks 가 pre_llm_call, pre_tool_call, transform_tool_result, transform_llm_output, on_session_end 다섯 개여야 합니다.
   - "yield_mpl_backend" 가 router.py 와 start_dashboard.sh 에, "MPLBACKEND" 가 config.yaml.template 에 있어야 합니다.
   - <사내 저장소>에서 git check-ignore 로 신규 3개가 무시되지 않는지 보십시오.
4. 백엔드 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_code_images.py yield_addons/tests/test_memory_delegation_on.py yield_addons/tests/test_yield_plugin.py -q -p no:cacheprovider -rs   (원본 기준 32 passed. 이 가운데 test_code_images.py 가 15)
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 292 passed, 2 skipped. 사내에서는 WK-S19 뒤 대비 새 실패 0)
   test_code_images.py 에는 심볼릭 링크를 만드는 테스트가 1건 있습니다. Windows 에서 링크 권한이 없어 실패하면 테스트를 고치지 말고 오류 분류를 적은 뒤 질문(WKQ)으로 올리십시오.
5. 화면 테스트(필요할 때만, harness_console 에서). 사내 npm 미러가 있고 node_modules 가 이미 있으면 다음을 돌리십시오. 아니면 "미실시"와 이유를 적습니다. 빌드는 하지 않습니다.
   .\node_modules\.bin\vitest.cmd run src/web/session-html-artifacts.test.tsx   (원본 기준 8 passed)
6. 설정 확인(router.py 를 쓸 때): 라우터를 다시 시작하고, 이미 홈이 있는 시험 사번(TEST0001 또는 TEST0002)으로 화면을 한 번 엽니다. 그 사번 홈의 config.yaml 에 MPLBACKEND 가 들어갔는지 아래 명령으로 참/거짓만 적으십시오. 설정 전체는 출력하지 않습니다.
   & $PY -c "import sys,yaml,pathlib; c=yaml.safe_load(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')); print('MPLBACKEND' in c['terminal']['env_passthrough'])" "<시험 사번 작업 폴더>/.hermes/config.yaml"
   start_dashboard.sh 로 직접 띄우는 기존 홈에는 이 값이 저절로 들어가지 않습니다. 그런 홈이 있으면 config.yaml 의 terminal 아래에 env_passthrough: [MPLBACKEND] 를 직접 넣어야 합니다. 사번 홈을 직접 고치지 말고 주인에게 알리십시오.
7. 동작 확인(가능하면 로컬 라우터로. 시험 사번의 새 대화에서 합니다):
   - 저장: "execute_code 로 간단한 꺾은선 그래프를 그려 charts/test 폴더에 PNG 로 저장해줘" 라고 묻습니다. 답변 안이나 끝에 그림이 한 번 보이는지.
   - JPEG: 같은 요청을 JPEG 로 합니다. 그림이 답변에 바로 보이는지.
   - plt.show(): "execute_code 로 그래프를 그리고 저장하지 말고 plt.show() 만 불러줘" 라고 묻습니다. 그림이 보이고, 작업 폴더의 outputs 에 figure_*.png 가 생겼는지.
   - 갤러리: 위 세 그림이 웨이퍼 맵 갤러리에 들어가지 않는지. 맵이 없는 대화면 입력창 위 요약 막대가 없어야 합니다.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 6번과 함께 확인합니다.
8. WEEK_PROGRESS.md 에 결과(1번 같음/다름과 dashboard 를 띄우는 곳, 고친 파일, 3번 참조, 테스트 passed/failed/skipped 수, 6번 참/거짓, 7번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

주의:
- 다음 그림은 보이지 않습니다. 고장이 아니라 알려진 한계입니다.
  - matplotlib.use("Agg") 를 부른 뒤의 plt.show()
  - 저장도 plt.show() 도 하지 않은 figure
  - 사용자가 중지한 답변의 그림, Hermes 가 도구 제한 시간(기본 420초)을 넘겨 포기한 실행의 그림
  - terminal 도구로 만든 그림
- execute_code 자체 제한 시간(기본 300초)에 걸려 끝난 실행은 다릅니다. 도구 결과가 돌아오므로 그 전에 저장한 그림은 수거합니다.
- 이미 끝난 대화에는 소급되지 않습니다. 반영하려면 라우터와 사번 dashboard 를 다시 시작해야 합니다. 재시작은 배포(WK-S8)에서 합니다.
- mpl 은 새 폴더입니다. 백엔드 이미지에 yield_addons/mpl 이 들어가는지 WK-S8 에서 확인합니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, dist 다시 빌드, 사번 홈 config.yaml 직접 수정, 수거 대상에 SVG 넣기나 상한(20MB, 12장) 바꾸기, execute_code 그림에 wafer-map kind 넣기, 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S21. 불량 웨이퍼 메뉴 (원본 65a648364e, 2026-12-30 추가)

```text
WK-S21 을 하십시오. 채팅에서 등록한 불량 웨이퍼를 왼쪽 메뉴 "불량 웨이퍼"에서 불량 이름별로 모아 보는 백엔드+화면 변경입니다. 원본 커밋은 65a648364e(부모 d61bed93ae) 하나입니다. WK-S20 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. <클론 폴더>에 이 커밋이 없으면 멈추고 주인에게 <클론 폴더> 갱신을 요청하십시오.
화면 폴더(harness_console)는 WK-S19 와 같은 예외로, 이 단계에 한해 아래 목록의 src 파일 12개와 dist 만 바꿉니다. WK-S19 를 "웹 화면 폴더 없음"이나 다른 dist 사용으로 끝냈으면 백엔드만 하고 화면 쪽은 "해당 없음"으로 적으십시오.

배경:
- WK-S3 에서 불량 웨이퍼를 이름 붙은 아이템으로 저장하게 했지만, 저장한 것을 보려면 채팅으로 물어야 했습니다. 이제 메뉴에서 바로 봅니다.
- 등록은 전처럼 채팅에서만 합니다. 메뉴에서는 보기, 이름 변경, 항목 삭제, 웨이퍼 등록 해제, 채팅으로 분석을 합니다.
- 사번마다 자기 dashboard 와 자기 홈의 저장소(<사번 홈>/yield/wafer_items.db)를 쓰므로 다른 사번의 항목은 보이지 않습니다.
- 바뀌지 않는 것: 모델 도구 목록과 인자(kanban_create, kanban_comment, kanban_list, load_wafer_maps), 웨이퍼 맵 갤러리, 지침 파일(instructions), 설정 템플릿, router.py, 원본 Hermes 엔진.

화면 동작:
- 메뉴: 왼쪽 "MCP 서버" 아래(워크플로 메뉴가 켜져 있으면 그 아래)에 "불량 웨이퍼"와 불량 이름 수가 나옵니다. 주소에는 view=defects 가 붙습니다. 답변이 끝날 때마다 목록을 다시 읽습니다.
- 목록: 가장 최근에 웨이퍼가 등록된 항목이 맨 위입니다. 불량 이름이나 LOT 로 찾고 공정으로 거릅니다. 카드마다 최근 웨이퍼 3장의 작은 맵을 보입니다.
- 상세: 등록 웨이퍼 수, LOT 수, 공정, 최근 등록일과 웨이퍼 타일(맵, 수율, 불량 수)을 최근 등록순으로 보입니다. 24장씩 보이고 "웨이퍼 더 보기"로 늘립니다.
- 확대: 타일의 맵을 누르면 큰 맵, 통과·불량 수, 불량 BIN 상위 5개가 나옵니다. ← → 키, 버튼, 아래쪽 목록으로 웨이퍼를 옮기고 ESC 로 닫습니다.
- 채팅으로 분석: 새 대화를 열고 입력창에 분석 요청을 채웁니다. 자동으로 보내지는 않습니다.
- 삭제는 먼저 확인합니다. 등록 해제는 바로 됩니다. 단, 마지막 웨이퍼를 해제하면 항목도 함께 삭제되므로 이때는 확인합니다.
- 수율은 맵에 있는 die 가운데 통과 die 의 비율입니다.

맵 조회 규칙:
- DF_BIN_JSON 에서 웨이퍼마다 가장 최근 측정 한 건을 씁니다. 항목에 공정이 있으면 그 공정만 봅니다. 불량 BIN 이름은 DF_BIN_SYMBOL_CD_REGEXP 에 있으면 그 이름을, 없으면 원래 코드를 씁니다.
- 결과를 <사번 홈>/yield/wafer_item_maps/ 에 웨이퍼별 JSON 으로 저장합니다. 맵은 24시간, "맵 없음"은 10분 동안 다시 조회하지 않습니다.
- Oracle 호출 제한은 15초, 요청 제한은 20초입니다. 늦거나 끊겨도 HTTP 200 으로 답하고, 저장해 둔 맵을 보입니다. 기간이 지난 맵에는 "이전 조회 기준"을 붙입니다. 저장해 둔 맵이 없으면 "맵을 볼 수 없음"과 "다시 시도"를 보입니다.
- 목록, 이름 변경, 삭제, 등록 해제는 Oracle 없이도 됩니다.

바뀐 점(요지, 원본 기준):
- plugins/yield/wafer_items.py: members 표에 created_at 열을 더해 등록 시각을 저장합니다. 기존 저장소는 처음 열 때 열만 더하고 기존 행은 비워 둡니다(화면에는 "—"). 메뉴용 함수 list_items, saved_item, rename_item, delete_item, remove_member 를 더합니다. 이 함수들은 모델 도구가 아닙니다.
- plugins/yield/wafer_item_maps.py(새 파일): 웨이퍼별 최근 맵을 조회하고 요약해 저장합니다. 연결과 조회 조건은 tools/load_wafer_maps.py 의 함수를 그대로 씁니다.
- plugins/yield/dashboard/plugin_api.py: 아래 API 를 더합니다. 앞부분은 모두 /api/plugins/yield 입니다.
  - GET /wafer-items: 항목 목록
  - PATCH /wafer-items/{item_id}: 이름 변경. 같은 이름이 있으면 409, 1~100자가 아니면 422
  - DELETE /wafer-items/{item_id}: 항목 삭제
  - DELETE /wafer-items/{item_id}/wafers/{seq}: 웨이퍼 등록 해제
  - GET /wafer-items/{item_id}/maps?limit=&offset=: 맵 요약. limit 은 기본 24, 최대 60
- DefectWafers.tsx, DefectWafers.css(새 파일): 메뉴 화면입니다.
- defect-wafer-map.tsx, defect-wafer-zoom.tsx(새 파일): 맵을 canvas 로 그리는 칸과 확대 창입니다. 확대 창은 WK-S19 에서 export 한 ZoomDialog 를 씁니다.
- defect-wafers-api.ts, defect-wafers-model.ts(새 파일): API 호출과, 검색·날짜·분석 요청 문장 함수입니다. 맵 요청은 동시에 3개까지만 보냅니다.
- HermesWebApp.tsx: 메뉴 버튼과 화면을 넣습니다. 설정 화면 제목을 settingsTitles 한 곳에 모으고, 새 대화에 문장을 채우는 startChatWith 를 스킬 만들기와 함께 씁니다.

바뀐 파일(<클론 폴더>에서 git show --stat 65a648364e -- yield_addons/plugins yield_addons/tests yield_addons/yagent_frontend/harness_console/src 로 확인. dist 를 빼고 18개):
- 백엔드 수정 <HERMES 루트>/yield_addons/plugins/yield/: wafer_items.py, dashboard/plugin_api.py
- 백엔드 신규 <HERMES 루트>/yield_addons/plugins/yield/: wafer_item_maps.py
- 백엔드 테스트 <HERMES 루트>/yield_addons/tests/: test_wafer_items.py(수정), test_wafer_item_maps.py(새 파일), test_wafer_items_api.py(새 파일)
- 화면 수정 <HERMES 루트>/yield_addons/yagent_frontend/harness_console/src/web/: HermesWebApp.tsx, HermesWebApp.test.tsx
- 화면 신규 src/web/: DefectWafers.tsx, DefectWafers.css, defect-wafer-map.tsx, defect-wafer-zoom.tsx, defect-wafers-api.ts, defect-wafers-model.ts
- 화면 테스트 신규 src/web/: DefectWafers.test.tsx, defect-wafer-zoom.test.tsx, defect-wafers-model.test.ts, defect-wafers-test-utils.tsx(테스트가 함께 쓰는 도우미)
- 화면 dist: harness_console/dist (다시 빌드한 결과. assets 의 해시 파일 74개가 새 이름으로 바뀌고 index.html 이 수정됨)

할 일:
1. 읽기만: <클론 폴더>에서 git show 65a648364e -- <위 파일> 로 차이를 보십시오(dist 차이는 보지 않습니다). <사내 저장소>의 수정 대상 5개(백엔드 2, 백엔드 테스트 1, 화면 2)가 원본 부모(d61bed93ae)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. 신규 13개와 같은 이름의 파일이 사내에 이미 있으면 덮어쓰지 말고 질문(WKQ)으로 올리고 멈추십시오.
   브라우저 요청이 사번 dashboard 까지 가는 길(프론트 프록시, Ingress, <사내 저장소>/src/ 게이트웨이, router.py)도 읽고 다음을 파일:줄과 함께 적으십시오.
   - /api/plugins/yield/ 아래의 PATCH, DELETE 를 막지 않고 넘기는지. 원본에서는 지금까지 이 주소에 GET 만 있었습니다.
   - 쓰기 요청의 Origin 을 검사하는지. 원본에서는 router.py 가 검사하고 plugin_api.py 는 검사하지 않습니다.
   - 응답 대기 제한이 20초보다 긴지.
   하나라도 아니면 그 설정이나 게이트웨이를 고치지 말고 질문(WKQ)으로 올리십시오. 2번부터는 계속하되, 답이 반영되기 전에는 배포하지 않습니다.
2. 적용: 신규 13개는 <클론 폴더>의 65a648364e 버전을 그대로 복사하십시오. 수정 5개 가운데 같은 파일은 65a648364e 버전 내용으로 바꾸고, 다른 파일은 차이(diff)만 손으로 옮겨 사내 수정은 살리십시오. 위 목록 밖 파일과 <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다. 충돌이 판단되지 않으면 파일:줄을 질문(WKQ)으로 올리고 멈추십시오.
3. 남은 참조 확인: Select-String -SimpleMatch 로 확인하십시오.
   - plugin_api.py 에 "/wafer-items" 로 시작하는 라우트가 5개, wafer_items.py 에 "ALTER TABLE members ADD COLUMN created_at TEXT" 가 있어야 합니다.
   - wafer_item_maps.py 가 tools/load_wafer_maps.py 에서 가져오는 이름(OPER, LoadWaferMapsInput, _configure_cursor, _connection, _filters, _load_fail_colors, _parse_payload, _text, _time, fail_class)이 사내 파일에 모두 있어야 합니다.
   - HermesWebApp.tsx 에 "DefectWafersPage" 가, wafer-map-gallery.tsx 에 "export function ZoomDialog" 가 있어야 합니다.
   - <사내 저장소>에서 git check-ignore 로 신규 13개가 무시되지 않는지 보십시오.
4. 백엔드 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_wafer_items.py yield_addons/tests/test_wafer_item_maps.py yield_addons/tests/test_wafer_items_api.py -q -p no:cacheprovider -rs   (원본 기준 41건)
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 325 passed, 2 skipped. 사내에서는 WK-S20 뒤 대비 새 실패 0)
5. 화면 테스트와 빌드(harness_console 에서). FRONTEND_DECISIONS.md 의 WD-1(사내 npm 미러) 답을 따릅니다.
   - 미러가 있으면: node_modules 가 없을 때만 npm.cmd ci 를 하고 다음을 차례로 돌리십시오. 앞 명령이 실패하면 다음으로 가지 않습니다.
     .\node_modules\.bin\vitest.cmd run src/web/DefectWafers.test.tsx src/web/defect-wafer-zoom.test.tsx src/web/defect-wafers-model.test.ts   (원본 기준 28건)
     npm.cmd run test:protocol   (원본 기준 6044 passed, 98 skipped. 사내에서는 WK-S20 뒤 대비 새 실패 0)
     npm.cmd run build   (tsc 검사 뒤 dist 를 다시 만듭니다. 이 단계에 한해 허락)
   - 미러가 없으면: WK-S6 2번의 "미러가 없으면" 방법대로 하되, 반입본은 원본 커밋 65a648364e 시점의 harness_console/dist 입니다. 백업 폴더는 docs/porting/week/dist-backup-s21 로 합니다. 화면 소스에 사내 수정이 있으면 반입본에는 그 수정이 없으므로 바꾸지 말고 질문(WKQ)으로 올리고 멈추십시오. vitest 는 "미실시(npm 미러 없음)"로 적습니다.
6. dist 확인: 새 dist/index.html 이 가리키는 /assets/ 파일이 모두 있는지 확인하십시오. assets 안 JS 에 "yield-defect-items", CSS 에 "defects-split" 과 "defect-zoom-stage" 가 있어야 합니다. 해시 파일 이름은 원본과 비교하지 않습니다. 옛 해시 파일과 새 해시 파일이 섞이지 않게 dist 는 폴더 전체를 한 번에 바꿉니다.
7. 동작 확인(가능하면 로컬 라우터로. 라우터와 시험 사번 dashboard 를 새로 띄우고 브라우저를 새로 고친 뒤 합니다). 시험 사번(TEST0001 또는 TEST0002)이 시험용으로 등록한 항목만 바꾸거나 지웁니다.
   - 빈 상태: 등록이 없는 시험 사번이면 등록 방법 안내가 보이는지.
   - 등록: 채팅에서 LOT 2개의 웨이퍼 3장을 한 이름으로 등록하게 합니다. 답변이 끝나면 메뉴 숫자가 늘고, 목록과 상세에 3장이 보이는지.
   - 실제 Oracle: 맵, 수율, 불량 수가 나오는지. 원본에서는 실제 Oracle 연결로 확인하지 못했으므로 꼭 봅니다. 한 장을 골라 같은 웨이퍼의 load_wafer_maps 결과와 통과·불량 die 수가 같은지 비교합니다. 측정이 여러 번이면 END_TM 이 가장 늦은 것과 비교합니다. 처음 열 때 걸린 시간도 적습니다.
   - 확대: 맵을 누르면 열리고 ← → 로 옮겨지고 ESC 로 닫히는지. 불량 BIN 상위 5개가 보이는지.
   - 변경: 이름 변경이 되는지. 다른 항목과 같은 이름은 거절되는지. 웨이퍼 한 장의 등록 해제와 항목 삭제가 되는지. 403, 404, 405 가 나오면 1번의 프록시 설정을 다시 봅니다.
   - 채팅으로 분석: 항목과 확대 창에서 각각 누르면 새 대화 입력창에 요청이 채워지는지. 항목에서 채운 요청을 보내면 load_wafer_maps(wafer_item_id=...) 로 맵을 부르는지.
   - 기존 등록분: WK-S3 때 등록한 항목이 있으면 그대로 보이고 등록일만 "—" 인지.
   - 격리: 다른 시험 사번의 메뉴에는 이 항목이 보이지 않는지.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 함께 확인합니다.
8. WEEK_PROGRESS.md 에 결과(1번 같음/다름과 프록시 확인, 고친 파일, 3번 참조, 테스트 passed/failed/skipped 수, dist 를 만든 방법, 7번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

주의:
- 백엔드와 dist 를 함께 배포해야 합니다. 화면만 새것이면 메뉴에 "불량 웨이퍼를 불러오지 못했습니다."가 나옵니다.
- 이미 등록된 웨이퍼의 등록 시각은 알 수 없습니다. 다른 값으로 채우지 마십시오.
- 재측정한 웨이퍼의 새 맵은 최대 24시간 뒤에 보입니다. 고장이 아니라 저장 규칙입니다.
- 삭제와 등록 해제는 되돌릴 수 없습니다. 저장소에서 행을 지웁니다. Oracle 데이터는 바꾸지 않습니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 메뉴용 함수를 모델 도구로 등록하기, 사번 홈의 wafer_items.db 직접 수정, 실제 직원의 항목으로 삭제·이름 변경 시험하기, 캐시 기간과 제한 시간 바꾸기, 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S22. 메인 채팅 폭 확장 (원본 8c7e870b3b, 2026-12-30 추가)

```text
WK-S22 를 하십시오. 메인 채팅의 글과 입력창을 860px 로, 표·리포트·본문 이미지를 최대 1200px 로 넓히는 화면 변경입니다. 원본 커밋은 8c7e870b3b(부모 a1cf30fe43) 하나이고 백엔드 변경은 없습니다. WK-S21 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. <클론 폴더>에 이 커밋이 없으면 멈추고 주인에게 <클론 폴더> 갱신을 요청하십시오.
화면 폴더(harness_console)는 WK-S21 과 같은 예외로, 이 단계에 한해 아래 목록의 src 파일 2개와 dist 만 바꿉니다. WK-S21 의 화면 쪽을 "해당 없음"으로 끝냈으면(웹 화면 폴더 없음, 다른 dist 사용) 이 단계도 하지 말고 그렇게 적은 뒤 멈추십시오.

배경:
- web.css 는 글 폭 변수 --web-reading-width 를 1440px 로 정했지만, yuri.css 의 .hermes-web.yuri-glass 가 740px 로 덮어썼습니다. 그래서 넓은 화면에서도 글, 표, 리포트가 모두 740px 안에 보였습니다.
- 이제 글 폭은 web.css 한 곳에서 860px 로 정합니다. 표, 리포트, 이미지는 글보다 넓게 보입니다.
- 바뀌지 않는 것: 백엔드, 표와 리포트의 내용, 도구 인자, 설정 템플릿, tsx 소스, 테스트 파일, 원본 Hermes 엔진.

화면 동작:
- 글과 입력창: 최대 860px 입니다. 같은 변수를 쓰는 입력창 위 갤러리 요약 막대와 새 대화 화면도 860px 이 됩니다.
- 표, 리포트 섹션(.web-report-section), 채팅 본문 이미지 칸: 폭이 min(1200px, 100cqw - 2 * gutter) 이고 글 가운데에 맞춥니다. 100cqw 는 스크롤바를 뺀 채팅 영역의 폭입니다. 브라우저 창의 폭이 아니므로 왼쪽 메뉴나 B 분할 갤러리가 열려 있으면 그만큼 줄어듭니다.
- gutter(채팅 좌우 여백, --web-thread-gutter)는 전과 같습니다. 기본 32px, 창 폭 1000px 이하 24px, 700px 이하 16px 입니다.
- 이미지: 원본 크기까지만 보이고 가운데에 놓입니다. 작은 이미지를 늘리지 않습니다. 넓은 이미지는 위 폭에 맞춰 비율대로 줄어듭니다.
- 목록이나 인용문 안에 든 표와 이미지는 넓히지 않습니다.
- 갤러리의 맵 PNG 와 본문의 "갤러리에서 보기" 버튼은 WK-S18, WK-S19 그대로입니다.

바뀐 점(요지, 원본 기준):
- web.css .hermes-web: --web-reading-width 를 1440px 에서 860px 로 바꾸고, --web-wide-width:min(1200px,calc(100cqw - 2 * var(--web-thread-gutter))) 를 더합니다.
- web.css .yield-table-artifact-frame 규칙 다음에 규칙 묶음을 더합니다.
  - [data-slot="aui_thread-viewport"] 에 container-type:inline-size 를 줍니다. 이것이 없으면 100cqw 가 채팅 영역을 가리키지 않습니다.
  - 표, 리포트, 이미지가 든 답변의 바깥 칸에 overflow:visible 을 줍니다. 이것이 없으면 글 폭 밖으로 나간 부분이 잘립니다.
  - 본문 바로 아래의 표, 리포트, 이미지 칸에 --web-wide-width 폭과 가운데 정렬 여백을 줍니다.
  - 이미지 칸에 미리 잡아 둔 폭과 비율을 풀고, 이미지는 max-width:100% 와 자동 높이로 둡니다. 여기 쓴 !important 는 이미지 칸의 인라인 스타일을 이기려고 넣은 것이니 빼지 마십시오.
- yuri.css .hermes-web.yuri-glass: --web-reading-width: 740px 한 줄을 지웁니다.

바뀐 파일(<클론 폴더>에서 git show --stat 8c7e870b3b -- yield_addons/yagent_frontend/harness_console/src 로 확인):
- 화면 수정 <HERMES 루트>/yield_addons/yagent_frontend/harness_console/src/web/: web.css, yuri.css
- 화면 dist: harness_console/dist (다시 빌드한 결과. assets 의 해시 파일 73개가 새 이름으로 바뀌고 index.html 이 수정됨)

할 일:
1. 읽기만: <클론 폴더>에서 git show 8c7e870b3b -- <위 src 파일> 로 차이를 보십시오(dist 차이는 보지 않습니다). <사내 저장소>의 두 파일이 원본 부모(a1cf30fe43)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. harness_console/src 에서 --web-reading-width 를 정하는 곳을 모두 찾아 파일:줄로 적으십시오. 원본 부모에는 web.css 와 yuri.css 한 곳씩, 모두 두 곳입니다. 사내에서 더한 곳이 있거나 값이 1440px, 740px 이 아니면 사내 고유 수정이므로 바꾸지 말고 질문(WKQ)으로 올리고 멈추십시오.
2. 적용: 같은 파일은 <클론 폴더>의 8c7e870b3b 버전 내용으로 바꾸고, 다른 파일은 차이(diff)만 손으로 옮겨 사내 수정은 살리십시오. 위 목록 밖 파일과 <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다. 충돌이 판단되지 않으면 파일:줄을 질문(WKQ)으로 올리고 멈추십시오.
3. 남은 참조 확인: harness_console/src/web 의 두 파일을 Select-String -SimpleMatch 로 확인하십시오.
   - yuri.css 에 "--web-reading-width" 가 없어야 합니다.
   - web.css 에 "--web-reading-width:860px", "--web-wide-width:min(1200px", "container-type:inline-size" 가 있어야 하고 "--web-reading-width:1440px" 는 없어야 합니다.
4. 화면 테스트와 빌드(harness_console 에서). FRONTEND_DECISIONS.md 의 WD-1(사내 npm 미러) 답을 따릅니다. 이 커밋에는 새 테스트가 없습니다. vitest 는 실제 폭을 재지 않으므로 폭은 6번에서 눈으로 확인합니다.
   - 미러가 있으면: node_modules 가 없을 때만 npm.cmd ci 를 하고 다음을 차례로 돌리십시오. 앞 명령이 실패하면 다음으로 가지 않습니다.
     npm.cmd run test:protocol   (원본 기준 6044 passed, 98 skipped. 사내에서는 WK-S21 뒤 대비 새 실패 0)
     npm.cmd run build   (tsc 검사 뒤 dist 를 다시 만듭니다. 이 단계에 한해 허락)
   - 미러가 없으면: WK-S6 2번의 "미러가 없으면" 방법대로 하되, 반입본은 원본 커밋 8c7e870b3b 시점의 harness_console/dist 입니다. 백업 폴더는 docs/porting/week/dist-backup-s22 로 합니다. 화면 소스에 사내 수정이 있으면 반입본에는 그 수정이 없으므로 바꾸지 말고 질문(WKQ)으로 올리고 멈추십시오. vitest 는 "미실시(npm 미러 없음)"로 적습니다.
5. dist 확인: 새 dist/index.html 이 가리키는 /assets/ 파일이 모두 있는지 확인하십시오. assets 안 CSS 전체에서 "web-reading-width:860px" 와 "web-wide-width:min(1200px" 가 있어야 하고, "web-reading-width: 740px" 와 "web-reading-width:740px" 는 없어야 합니다. 원본 빌드에서는 yuri.css 내용이 index-*.css 가 아니라 mermaid-*.css 에 들어가므로 CSS 파일을 모두 찾으십시오. 해시 파일 이름은 원본과 비교하지 않습니다. 옛 해시 파일과 새 해시 파일이 섞이지 않게 dist 는 폴더 전체를 한 번에 바꿉니다.
6. 화면 확인(가능하면 로컬 라우터로. 브라우저를 새로 고친 뒤 합니다). 긴 글, 열이 많은 표, 리포트 섹션이 함께 있는 세션을 쓰고, 폭은 개발자 도구로 잽니다. 브라우저 확대는 100% 로 둡니다.
   - 창 폭 1440px: 글과 입력창은 860px, 표와 리포트는 1106px 안팎인지. 왼쪽 메뉴나 스크롤바의 폭이 원본과 다르면 "채팅 영역 폭 - 64px" 과 비교합니다.
   - 창 폭 1920px: 글과 입력창은 860px, 표와 리포트는 1200px 인지.
   - 정렬: 표와 리포트의 가운데가 글의 가운데와 맞고, 왼쪽이나 오른쪽이 잘리지 않는지.
   - 모바일 390px: 글, 표, 리포트가 모두 358px 인지. 페이지 전체가 가로로 스크롤되지 않는지. 입력창과 보내기 버튼이 화면 안에 있는지.
   - 좁은 화면: 창 폭을 1000px, 700px 앞뒤로 바꿔도 표와 리포트가 채팅 영역 밖으로 나가지 않는지.
   - B 분할: 창 폭 1180px 이상에서 갤러리를 B 로 열면 표와 리포트가 줄어든 채팅 영역에 맞고 갤러리와 겹치지 않는지.
   - 이미지: execute_code 로 작은 PNG(예: 폭 300px)와 큰 PNG(예: 폭 2000px)를 만들게 합니다. 작은 것은 원본 크기로 가운데에 있고, 큰 것은 표와 같은 폭으로 줄고 비율이 맞는지. 누르면 전처럼 확대되는지. 원본에서는 실제 execute_code 로 만든 첨부 이미지로 확인하지 못했으므로 꼭 봅니다.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 함께 확인합니다.
7. WEEK_PROGRESS.md 에 결과(1번 같음/다름, 고친 파일, 3번 참조, 테스트 passed/failed/skipped 수, dist 를 만든 방법, 6번에서 잰 폭과 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

주의:
- 데스크톱 앱에서는 원본도 확인하지 않았습니다. 사내에서 데스크톱 앱을 쓰면 "미검증"으로 적고 주인에게 알리십시오.
- 화면만 바뀌므로 백엔드 재시작은 필요 없습니다. 새 dist 가 배포된 뒤 브라우저를 새로 고치면 반영됩니다.
하지 말 것: 백엔드 수정, 원본 Hermes 엔진 수정, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 폭 값(860px, 1200px)과 gutter 바꾸기, 폭을 맞추려고 tsx 고치기, 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S23. 웨이퍼별 맵 보기와 설정 메뉴 (원본 3810859a2e, 2026-12-31 추가)

```text
WK-S23 을 하십시오. 웨이퍼 맵을 웨이퍼마다 한 장씩 보이게 하고, 왼쪽 메뉴에 "설정"을 더하는 백엔드+화면 변경입니다. 원본 커밋은 3810859a2e(부모 bdde9817a7) 하나입니다. 두 기능이 파일과 dist 를 함께 쓰므로 나누지 말고 한 번에 옮깁니다. WK-S22 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. <클론 폴더>에 이 커밋이 없으면 멈추고 주인에게 <클론 폴더> 갱신을 요청하십시오.
화면 폴더(harness_console)는 WK-S22 와 같은 예외로, 이 단계에 한해 아래 목록의 src 파일 40개와 dist 만 바꿉니다. WK-S22 의 화면 쪽을 하지 않았으면(웹 화면 폴더 없음, 다른 dist 사용) 백엔드만 하고 화면 쪽은 "해당 없음"으로 적으십시오.

대체되는 앞 단계:
- WK-S4: LOT마다 PNG 한 장, 파일 이름의 LOT, 제목의 "(PNG 12/14 lots)" 가 없어집니다. MAX_LOT_WAFERS, MAX_LOT_PNGS 도 없어집니다.
- WK-S18: 맵 결과의 "LOT별 PNG 3열 타일"은 웨이퍼 타일로 바뀝니다. 갤러리에 넣는 기준(kind 가 wafer-map, matrix)은 그대로입니다. 누적 맵, 매트릭스, 리포트 BIN 맵처럼 웨이퍼별 die 표가 없는 결과도 전처럼 보입니다.
- WK-S19: B 분할, C 비교와 요약 막대의 전환 버튼이 없어집니다. wafer-compare.tsx 와 그 테스트를 지웁니다.

화면 동작, 웨이퍼 맵:
- 웨이퍼 측정 한 건이 타일 하나입니다. 같은 웨이퍼를 두 번 쟀으면 타일도 두 개입니다. 순서는 LOT, 웨이퍼 번호, 측정 종료 시각, 측정 시작 시각, measurement_id 이고 LOT 이 바뀌어도 줄을 바꾸지 않습니다.
- 처음에는 두 줄만 보입니다. "더 보기"를 누르면 24장씩 쪽을 넘기고, 6쪽 이상이면 쪽 번호로 바로 갑니다. 한 줄은 폭에 따라 2~8장입니다.
- 타일을 누르면 크게 보이고 수율, 통과 다이, 측정 시각, 검사, 제품, 범례가 나옵니다. ← → 키, 버튼, 아래쪽 목록으로 옮기고 ESC 로 닫습니다.
- "맵 열기", "매트릭스 열기"로 전의 HTML 을 보고, "다운로드"에서 PNG 와 HTML 을 받습니다.
- 서랍으로 보기(기본값): WK-S19 의 A 와 같습니다. 답변에는 "<제목> · 갤러리에서 보기" 버튼만 있습니다.
- 답변 안에서 보기: 맵 링크 자리에 타일을 바로 그립니다. 한 답변에서 같은 결과는 한 번만 그립니다. 링크가 없는 맵 결과는 답변이 끝난 뒤 그 아래에 그립니다. 요약 막대와 서랍은 없습니다.
- 방식은 전과 같이 브라우저 localStorage 의 yagent_gallery_mode 에 저장합니다. 전에 저장한 split, compare 와 주소의 /?gallery=a, b, c 는 모두 서랍으로 열립니다. /?gallery=inline 은 답변 안에서 보기입니다.

화면 동작, 설정(왼쪽 메뉴 맨 아래 "설정"):
- 화면: 웨이퍼 맵 보기, 생각 과정 보기. 즉시 적용.
- 모델: 기본 모델, 예비 모델(최대 2개). 새 대화부터 적용.
- 말투와 지침: 말투 5가지, 개인 지침(2,000자까지). 새 대화부터 적용.
- 기억: 기억 사용, 내 정보 기억, 저장된 기억 보기·수정·삭제. 새 대화부터 적용.
- 대화: 긴 대화 요약, 작업 위임(동시 보조 에이전트 1~5개). 새 대화부터 적용.
- 안전: 명령 실행 승인의 "매번 확인"(manual)과 "자동 판단"(smart). 즉시 적용으로 표시합니다.
- 저장 위치는 웨이퍼 맵 보기만 브라우저이고, 나머지는 그 사번 홈입니다. 개인 지침은 SOUL.md 끝의 <!-- yagent:personal:start --> 와 end 표시 사이에만 쓰고, 기억은 memories/ 에, 그 밖은 config.yaml 에 바꾼 값만 씁니다. 라우터를 다시 시작해도 남습니다.

운영자가 할 일, yield_addons/model_choices.yaml 채우기:
- 직원이 "설정 > 모델"에서 고를 수 있는 모델 목록입니다. 원본은 빈 목록([])으로 넣어 둡니다.
- 모델을 더하려면 [] 줄을 지우고 한 줄에 하나씩 적습니다. provider 와 model 은 필수이고 config.yaml 의 model.provider, model.default 에 쓰는 철자 그대로 적습니다. label 은 화면에 보일 이름이고 없으면 model 이 보입니다.
    - {provider: <provider>, model: <지금 쓰는 모델>, label: <화면 이름>}
    - {provider: <provider>, model: <추가할 모델>, label: <화면 이름>}
- 빈 목록이면 모델이 하나인 것으로 동작합니다. "현재 모델 · <모델> <provider>" 한 줄만 읽기 전용으로 보이고, 고르는 칸과 예비 모델 칸은 나오지 않습니다. 사내 모델이 하나면 [] 그대로 두면 됩니다.
- 직원의 현재 모델은 목록에 없어도 항상 함께 보입니다. 그러나 목록에 없는 모델에서 다른 모델로 바꾸면 그 모델은 선택지에서 사라집니다. 그래서 둘 이상 열어 줄 때는 지금 쓰는 기본 모델도 꼭 적습니다.
- [] 를 남긴 채 줄을 더하거나, 한 줄이라도 provider 나 model 칸이 빠지거나, YAML 문법이 틀리면 파일 전체를 무시합니다. 화면은 빈 목록과 같고 라우터 로그에 "ignoring ...model_choices.yaml" 경고가 남습니다.
- 이 파일에는 주소(base_url)나 키 칸이 없습니다. 비밀값을 적지 마십시오. 사번 dashboard 에서 이미 쓸 수 있게 설정된 provider 의 모델만 적습니다. 주소가 다른 모델이면 그 provider 설정이 먼저 있어야 합니다.
- 목록에 없는 모델을 저장하려는 요청은 서버(yagent_ui.py)가 400 으로 거절합니다. 이미 저장된 예비 모델은 목록에 없어도 유지합니다. 이 검사는 이 주소에만 있습니다. 직원이 자기 config.yaml 을 직접 바꾸는 것까지 막지는 않습니다.

재시작:
- 이 단계의 변경은 라우터를 다시 시작해야 반영됩니다. 라우터와 함께 사번 dashboard 도 새로 떠야 새 API 와 도구가 들어갑니다. 재시작 없이 dist 만 바꾸면 "모델"은 불러오지 못하고 맵은 전의 PNG 로 보입니다. 재시작 뒤 브라우저를 새로 고칩니다.
- model_choices.yaml 도 배포한 뒤 라우터를 다시 시작해 반영하고 확인합니다. 코드는 이 파일을 요청마다 다시 읽지만, 파일이 이미지 안에 있으면 이미지를 다시 만들어 배포해야 라우터가 새 파일을 봅니다.

명령 실행 승인의 한계:
- 화면에서 off 와 yolo 를 숨긴 것은 화면 제한일 뿐이고 서버의 보안 경계가 아닙니다. 채팅의 /yolo, PUT /api/config 직접 호출, 자기 config.yaml 수정은 막지 않습니다. 이 메뉴를 보안 통제로 보고하지 마십시오. 막아야 하면 별도 작업으로 질문(WKQ)에 올리십시오.
- 저장된 값이 off 이면 경고를 보이고, 직원이 하나를 고르면 다시 켜집니다. 값을 정한 적이 없는 사번은 Hermes 기본값 smart 라서 "자동 판단"으로 보입니다.

바뀐 점(요지, 원본 기준):
- plugins/yield/wafer_tiles.py(새 파일): 측정마다 작은 타일을 만들어 결과 폴더에 wafer_tiles.jsonl 과 wafer_tiles.json 으로 저장합니다. PNG 와 화면이 같은 타일을 씁니다.
- plugins/yield/results.py: 결과를 낼 때 타일을 만들고, PNG 는 LOT 구분 없이 25장씩 최대 12장(wafer_binmaps_NN.png) 그립니다. 25장을 넘으면 제목에 "(1-25 of 35 wafers)" 처럼 적습니다.
- plugins/yield/dashboard/plugin_api.py: GET /api/plugins/yield/results/{result_id}/wafers?session_id=&offset=&limit= 를 더합니다. limit 은 기본 24, 최대 60 입니다. 타일이 없는 옛 결과는 첫 요청 때 결과 폴더에 만듭니다. 소유 확인은 다른 결과 API 와 같습니다.
- plugins/yield/tools/load_wafer_maps.py, map_bin_plot.py: LOT별 자동 묶음을 없앱니다. 묶음은 wafer_groups 나 등록 아이템을 줄 때만 생깁니다. grouped_binmaps 의 이름이 binmaps 로 바뀝니다. 도구 인자는 그대로이고 설명 문장만 바뀝니다.
- plugins/yield/instructions/behavior.md: 맵 안내 문장을 바꿉니다. Hermes 의 지침 한 묶음 상한이 4,000자인데 원본은 이미 이 한도까지 찼습니다. 사내에서 더한 문장이 있으면 합친 뒤 글자 수를 확인하십시오.
- yagent_ui.py: GET, PUT /harness/settings/models 와 model_choices.yaml 읽기를 더합니다.
- config.yaml.template: 새 사번 홈은 delegation.max_concurrent_children 이 3 입니다. 기존 사번 홈은 바꾸지 않으므로 "현재 값 10" 이 보일 수 있습니다.
- 화면: Settings.tsx 와 settings-*.ts(x) 가 설정 창, wafer-tile*.ts(x)·wafer-result-block.tsx 가 타일과 확대, inline-*.ts(x) 가 답변 안에서 보기입니다.
- 바뀌지 않는 것: router.py, 원본 Hermes 엔진, Oracle 조회 조건, 누적 맵 집계, 불량 웨이퍼 메뉴.

바뀐 파일(<클론 폴더>에서 git show --name-status --no-renames 3810859a2e -- yield_addons 로 확인. dist 를 빼고 60개: 수정 33, 신규 24, 삭제 3):
- 백엔드 수정 7 <HERMES 루트>/yield_addons/: yagent_ui.py, config.yaml.template, plugins/yield/results.py, plugins/yield/dashboard/plugin_api.py, plugins/yield/instructions/behavior.md, plugins/yield/tools/load_wafer_maps.py, plugins/yield/tools/map_bin_plot.py
- 백엔드 신규 2: model_choices.yaml, plugins/yield/wafer_tiles.py
- 백엔드 테스트 수정 8 tests/: test_map_selection_scope.py, test_plugin_api.py, test_router.py, test_run_tool.py, test_wafer_items.py, test_wafer_png_titles.py, test_yagent_ui.py, test_yield_plugin.py
- 백엔드 테스트 신규 2: test_wafer_png_pages.py, test_wafer_tiles.py. 삭제 1: test_wafer_png_per_lot.py
- 화면 수정 18 <HERMES 루트>/yield_addons/yagent_frontend/harness_console/src/web/: HermesWebApp.test.tsx, HermesWebApp.tsx, artifact-presentation.test.tsx, artifact-presentation.tsx, defect-wafer-zoom.test.tsx, execution-trace.tsx, gallery-state.test.tsx, gallery-state.ts, gallery-test-utils.tsx, session-gallery.css, session-gallery.test.tsx, session-gallery.tsx, session-html-artifacts.test.tsx, session-wafer-gallery.test.tsx, session-wafer-gallery.tsx, sidebar.css, wafer-map-gallery.tsx, yield-api.ts
- 화면 신규 20 src/web/: Settings.css, Settings.test.tsx, Settings.tsx, inline-map-anchor.ts, inline-wafer-maps.test.tsx, inline-wafer-maps.tsx, settings-api.ts, settings-controls.tsx, settings-model.test.ts, settings-model.ts, wafer-result-block.css, wafer-result-block.test.tsx, wafer-result-block.tsx, wafer-tile-canvas.tsx, wafer-tile-grid.test.tsx, wafer-tile-grid.tsx, wafer-tile-zoom.test.tsx, wafer-tile-zoom.tsx, wafer-tiles.test.ts, wafer-tiles.ts
- 화면 삭제 2 src/web/: wafer-compare.test.tsx, wafer-compare.tsx
- 화면 dist: harness_console/dist (다시 빌드한 결과. assets 의 해시 파일 74개가 새 이름으로 바뀌고 index.html 이 수정됨)

할 일:
1. 읽기만: <클론 폴더>에서 git show 3810859a2e -- <위 파일> 로 차이를 보십시오(dist 차이는 보지 않습니다). <사내 저장소>의 수정 33개와 삭제 3개가 원본 부모(bdde9817a7)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. 신규 24개와 같은 이름의 파일이 사내에 이미 있으면 덮어쓰지 말고 질문(WKQ)으로 올리고 멈추십시오.
   브라우저 요청이 사번 dashboard 까지 가는 길(프론트 프록시, Ingress, <사내 저장소>/src/ 게이트웨이, router.py)도 읽고 다음을 파일:줄과 함께 적으십시오.
   - /harness/settings/models 의 GET, PUT 을 누가 처리하는지. 원본에서는 router.py 가 yagent_ui.py 로 넘깁니다. 사내 게이트웨이에 yagent_ui.py 의 브리지를 옮겨 두었으면(프론트 설명서 2.2절) 게이트웨이에도 이 경로와 model_choices.yaml 읽기가 있어야 하고, 그 게이트웨이가 읽을 파일 위치도 정해야 합니다.
   - /api/config, /api/profiles/default/soul 의 GET, PUT 과 /api/learning/graph 의 GET, /api/learning/node 의 GET, PUT, DELETE 를 막지 않고 넘기는지.
   - 쓰기 요청의 Origin 을 검사하는지.
   하나라도 아니면 게이트웨이나 설정을 고치지 말고 질문(WKQ)으로 올리십시오. 2번부터는 계속하되, 답이 반영되기 전에는 배포하지 않습니다.
2. 적용: 신규 24개는 <클론 폴더>의 3810859a2e 버전을 그대로 복사하십시오. 수정 33개 가운데 같은 파일은 3810859a2e 버전 내용으로 바꾸고, 다른 파일은 차이(diff)만 손으로 옮겨 사내 수정은 살리십시오. 삭제 3개는 원본 부모와 같을 때만 지우고, 다르면 질문(WKQ)으로 올리십시오. test_wafer_png_per_lot.py 는 test_wafer_png_pages.py 가 대신하고 비교 기능은 없어지므로, 이 삭제는 WK-1 규칙 9 의 예외입니다. 위 목록 밖 파일과 <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다. 충돌이 판단되지 않으면 파일:줄을 질문(WKQ)으로 올리고 멈추십시오.
3. model_choices.yaml: 처음에는 [] 그대로 둡니다. 열어 줄 모델이 있는지 주인에게 질문(WKQ)으로 묻고, 답이 있을 때만 위 "운영자가 할 일"대로 채우십시오. 모델 이름을 추측하지 않습니다.
4. 남은 참조 확인: Select-String -SimpleMatch 로 확인하십시오.
   - yield_addons/plugins 와 yield_addons/tests 의 .py 에 "grouped_binmaps", "MAX_LOT_PNGS", "MAX_LOT_WAFERS" 가 없어야 합니다.
   - plugin_api.py 에 "/results/{result_id}/wafers", yagent_ui.py 에 "/harness/settings/models" 와 "MODEL_CHOICES" 가 있어야 합니다.
   - harness_console/src/web 에 "wafer-compare" 가 없고, HermesWebApp.tsx 에 "SettingsMenu" 와 "SessionWaferListing" 이 있어야 합니다.
   - behavior.md 는 앞뒤 공백을 빼고 4,000자 이하여야 합니다.
   - <사내 저장소>에서 git check-ignore 로 신규 24개가 무시되지 않는지 보십시오.
5. 백엔드 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_wafer_tiles.py yield_addons/tests/test_wafer_png_pages.py yield_addons/tests/test_wafer_png_titles.py yield_addons/tests/test_plugin_api.py yield_addons/tests/test_yagent_ui.py yield_addons/tests/test_router.py -q -p no:cacheprovider -rs
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 345 passed, 2 skipped. 사내에서는 WK-S22 뒤 대비 새 실패 0)
   model_choices.yaml 을 채웠으면 test_models_without_an_allowlist_offer_only_the_current_one 은 원본의 빈 목록을 전제로 하므로 실패합니다. 테스트는 [] 인 상태에서 돌리고 그 뒤에 채우십시오.
6. 화면 테스트와 빌드(harness_console 에서). FRONTEND_DECISIONS.md 의 WD-1(사내 npm 미러) 답을 따릅니다.
   - 미러가 있으면: node_modules 가 없을 때만 npm.cmd ci 를 하고 다음을 차례로 돌리십시오. 앞 명령이 실패하면 다음으로 가지 않습니다.
     npm.cmd run test:protocol   (원본 기준 6109 passed, 98 skipped. 사내에서는 WK-S22 뒤 대비 새 실패 0)
     npm.cmd run build   (tsc 검사 뒤 dist 를 다시 만듭니다. 이 단계에 한해 허락)
   - 미러가 없으면: WK-S6 2번의 "미러가 없으면" 방법대로 하되, 반입본은 원본 커밋 3810859a2e 시점의 harness_console/dist 입니다. 백업 폴더는 docs/porting/week/dist-backup-s23 으로 합니다. 화면 소스에 사내 수정이 있으면 반입본에는 그 수정이 없으므로 바꾸지 말고 질문(WKQ)으로 올리고 멈추십시오. vitest 는 "미실시(npm 미러 없음)"로 적습니다.
7. dist 확인: 새 dist/index.html 이 가리키는 /assets/ 파일이 모두 있는지 확인하십시오. assets 안 JS 에 "/harness/settings/models" 와 "yagent:personal", CSS 에 "settings-dialog" 와 "web-wafer-grid" 가 있어야 하고, "wafer-compare-pair" 는 없어야 합니다. JS 와 CSS 파일을 모두 찾으십시오. 해시 파일 이름은 원본과 비교하지 않습니다. 옛 해시 파일과 새 해시 파일이 섞이지 않게 dist 는 폴더 전체를 한 번에 바꿉니다.
8. 동작 확인(가능하면 로컬 라우터로. 라우터와 시험 사번 dashboard 를 새로 띄우고 브라우저를 새로 고친 뒤 합니다). 설정은 시험 사번(TEST0001, TEST0002)으로만 바꿉니다.
   - 맵: LOT 2개 이상, 웨이퍼 25장 이상을 물어봅니다. LOT 사이에 줄이 끊기지 않고 웨이퍼마다 타일이 나오는지. 장수가 결과의 wafer_count 와 맞는지(재측정이 있으면 타일이 더 많음). "더 보기", 쪽 넘기기, 확대, ← →, ESC 가 되는지.
   - 값: 웨이퍼 한 장의 통과 다이 수가 load_wafer_maps 결과와 같은지.
   - 답변 안에서 보기: 설정에서 바꾸면 바로 답변 안에 타일이 나오고, 같은 결과가 두 번 나오지 않고, 새로 고쳐도 유지되는지.
   - 옛 결과: 이 변경 전에 만든 맵 세션도 타일로 보이는지. 다운로드에는 전의 LOT별 PNG 가 그대로 있습니다.
   - 웨이퍼별 die 표가 없는 결과: 누적 맵, 매트릭스, 리포트 BIN 맵이 전처럼 보이는지. 원본에서는 브라우저로 확인하지 못했으므로 꼭 봅니다.
   - 모델: [] 이면 읽기 전용 한 줄인지. 목록을 채웠으면 모델마다 고른 뒤 새 대화에서 답이 오는지.
   - 개인 지침: 저장 전후의 SOUL.md 를 비교해 표시 사이만 바뀌었는지.
   - 격리와 재시작: TEST0001 의 설정을 바꿔도 TEST0002 의 config.yaml 과 SOUL.md 가 그대로인지. 라우터를 다시 시작해도 TEST0001 의 값이 남는지.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 함께 확인합니다.
9. 원본에서 확인하지 못한 항목: 아래는 실제 모델 대화가 필요해 원본에서 확인하지 않았습니다. 확인한 것만 통과로 적고 나머지는 "미검증"으로 적으십시오.
   - 답변 중에 생각 과정 보기를 끄면 그 대화에서 바로 멈추는지.
   - 명령 실행 승인을 바꾸면 열려 있는 대화에도 바로 적용되는지.
   - 작업 위임 수가 새 대화에서 실제 상한으로 지켜지는지.
   - 기억 사용을 끄면 새 대화의 프롬프트에 기억이 들어가지 않는지.
10. WEEK_PROGRESS.md 에 결과(1번 같음/다름과 요청 경로 확인, 고친 파일, 3번 답, 4번 참조, 테스트 passed/failed/skipped 수, dist 를 만든 방법, 8번과 9번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

주의:
- 백엔드와 dist 를 함께 배포해야 합니다.
- 결과 폴더에 쓸 수 없으면 옛 결과는 타일을 만들지 못해 전의 그림으로 보입니다.
- PNG 는 300장까지만 그립니다. 나머지 웨이퍼는 화면 타일과 die CSV 에 있습니다. 누락이 아닙니다.
- 기억 삭제는 되돌릴 수 없습니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, model_choices.yaml 에 비밀값이나 추측한 모델 적기, 실제 직원의 설정·기억으로 시험하기, 기존 사번 홈의 config.yaml·SOUL.md 직접 수정, 목록에 없는 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S24. 도메인 용어집: 팹아웃 자재와 웨이퍼 테스트 기준 오늘 (원본 a66c407f8d, 2026-12-31 추가)

```text
WK-S24 를 하십시오. 도메인 지식 문서 domain-notes.md 에 용어집("팹아웃 자재", 웨이퍼 테스트 기준 "오늘")을 더하는 지침 변경입니다. 원본 커밋은 a66c407f8d(부모 5df6635cae) 하나이고, 코드·테스트·화면·dist 변경은 없습니다. WK-S23 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. 차이 전체가 아래에 있으므로 <클론 폴더>에 이 커밋이 없어도 진행할 수 있습니다.

뜻(사용자 확인, 2026-12-31):
- 팹아웃 자재(fabout, fab out, 팹아웃): 웨이퍼 테스트가 찍힌 웨이퍼입니다. 검사는 PT1H TEST, PT1C TEST 등이고 이 둘로 한정하지 않습니다.
- 찾는 법: DF_WF_ALL_PRB_V2 에서 MEASURETIME_START 가 해당 기간인 웨이퍼입니다. PROCESS(검사)를 제한하지 않고, 어느 검사인지 사용자에게 되묻지 않습니다. 그 기간에 기록이 있는 검사를 찾아 검사별로 각각 조회합니다. 사용자가 검사를 말하면 그 검사만 따릅니다.
- 자재·맵을 고를 때는 PT1H 기본값을 쓰지 않습니다. 검사를 말하지 않은 "수율" 질문의 수율 값은 전과 같이 PT1H 기준입니다.
- 오늘: 웨이퍼 테스트 질문의 "오늘"은 모두 전날 07:00부터 오늘 07:00 전까지(KST, 끝 시각 미포함)입니다. 매 요청에 붙는 Current turn time 노트의 Today 는 자정 기준이지만, 웨이퍼 테스트 질문에서는 07시 기준이 우선합니다.
- 바뀌지 않는 것: WADS 리포트 등 웨이퍼 테스트가 아닌 데이터의 "오늘", Current turn time 노트를 만드는 코드(turn_time_note), 도구, 원본 Hermes 엔진.

글자 수 상한:
- 플러그인은 매 요청에 domain-notes.md 전체와 Current turn time 노트를 이어 붙여 넣습니다. 합친 글이 10,000자를 넘으면 엔진(tools/hook_output_spill.py)이 전문을 파일로 빼고 모델에는 앞뒤 일부만 보냅니다. 그러면 용어집이나 다른 정의가 모델에 가지 않을 수 있습니다.
- yield_addons/tests/test_yield_plugin.py 의 test_turn_context_stays_under_hook_spill_limit 가 합친 글이 10,000자 미만인지 검사합니다.
- 원본 domain-notes.md 는 이 커밋에서 9,394자가 9,369자가 되었습니다(파일 끝 줄바꿈 포함, 바이트가 아니라 글자 수).
- 그래서 원본은 용어집을 넣으면서 다음 글을 뺐습니다.
  - WADS 리포트: "HTML 원문은 query_db로 읽지 않는다." (behavior.md 에 같은 지침이 있음)
  - WADS good/bad wafer: 리포트와 조인하는 열을 적은 문장 (behavior.md 에 같은 지침이 있음)
  - "오늘 팹아웃 자재"를 설명하던 항목 (용어집이 대신함)
  - 미확인 사항의 "실제 FABOUT 시각의 정의는 미확인이다."
  - 기존 구현 참고 절의 첫 문장 "다음은 기존 문서에 있던 구현 설명이다."
  - DF_ALL_PARA_PRB: PARAM_NM 이 DF_WF_ALL_PRB_V2 의 PARAM_NM 과 같은 이름이라는 문장 (DF_WF_ALL_PRB_V2 절에 같은 설명이 있음)
  - DF_WF_ALL_PRB_V2: wafer 수율과 파라미터 조회에 이 테이블을 쓴다는 문장 (데이터 단위 항목에 같은 설명이 있음)
  - DF_GMS_YIELD_WEEKLY: 한 행의 뜻을 적은 항목
  - DF_WF_LEGEND: "DF_LEGEND_LONG을 대체로 쓰지 않는다" (같은 줄의 앞 내용과 겹침)
  - 맨 끝의 "계속 지식을 추가하는 방법과 사내 이식" 절 (모델이 아니라 편집하는 사람을 위한 글)
- 시간대 항목은 빼지 않고, 웨이퍼 테스트의 "오늘"은 용어집을 따른다고 고쳤습니다.

바뀐 파일(<클론 폴더>에서 git show --stat a66c407f8d 로 확인. 1개):
- 지침 <HERMES 루트>/yield_addons/plugins/yield/instructions/domain-notes.md

원본 차이(git show a66c407f8d --format= -- yield_addons 의 출력 그대로. "차이 시작"과 "차이 끝" 줄은 차이가 아님):
----- 차이 시작 -----
diff --git a/yield_addons/plugins/yield/instructions/domain-notes.md b/yield_addons/plugins/yield/instructions/domain-notes.md
index defa717f4a..eae311ed85 100644
--- a/yield_addons/plugins/yield/instructions/domain-notes.md
+++ b/yield_addons/plugins/yield/instructions/domain-notes.md
@@ -4,18 +4,34 @@
 
 아래 사내 업무 정의는 사용자가 직접 설명한 내용(2026-11-06)이다. 공개된 반도체 일반 설명과 구분하며, 다른 회사·공정에도 같은 의미라고 일반화하지 않는다. 사용자 최신 정정과 실제 데이터의 명시적 정의를 우선한다. 이 문서는 업무 배경이지 DB 조회 결과나 저수율 판정 정책 자체가 아니다.
 
+## 용어집 (사용자 확인, 2026-12-31)
+
+### 팹아웃 자재
+
+- 별칭: fabout, fab out, 팹아웃
+- 뜻: 팹아웃은 웨이퍼가 공정을 모두 마친 것이다. “팹아웃 자재”는 웨이퍼 테스트(PT1H TEST, PT1C TEST 등, 이 둘로 한정하지 않음)가 찍힌 웨이퍼와 같은 말이다.
+- 찾는 법: DF_WF_ALL_PRB_V2에서 MEASURETIME_START가 해당 기간인 웨이퍼다. PROCESS(검사)를 제한하거나 검사를 다시 묻지 않고, 그 기간에 기록이 있는 검사를 찾아 검사별로 각각 조회한다. 사용자가 검사를 말하면 그 검사만 따른다.
+- 자재·맵을 고를 때는 PT1H 기본값을 쓰지 않는다. 검사를 말하지 않은 “수율” 질문의 수율 값은 PT1H 기준이다.
+- 예: “오늘 fabout 자재 맵 보여줘” = 오늘 웨이퍼 테스트가 찍힌 웨이퍼의 맵을 검사별로.
+
+### 오늘 (웨이퍼 테스트 기준)
+
+- 별칭: 웨이퍼 테스트 질문의 “오늘” 전부(“오늘 fabout 자재”, “오늘 나온 맵”, 오늘 테스트가 찍힌 자재)
+- 뜻: 전날 07:00부터 오늘 07:00 전까지(KST)다.
+- 찾는 법: Current turn time 노트의 “Today: start_time=...T00:00:00, end_time=...T00:00:00”은 자정 기준이다. 웨이퍼 테스트 질문에서는 이 07시 기준이 우선한다. WADS 리포트 등 웨이퍼 테스트가 아닌 데이터에는 적용하지 않는다.
+- 예: 12월 31일의 “오늘” = 2026-12-30 07:00 ~ 2026-12-31 07:00(끝 시각 미포함)
+
 ## 사용자가 확인한 사내 업무 정의
 
 - 데이터 단위(사용자 확인, 2026-11-06): DF_BIN_JSON은 die level data이고, DF_WF_ALL_PRB_V2는 wafer level data다. wafer 수율·파라미터 조회(일별 포함)에는 DF_WF_ALL_PRB_V2만, die 위치·심볼·map 분석에는 DF_BIN_JSON을 사용한다. DF_BIN_JSON 행 수를 wafer 수로 세거나 wafer 수율 조회를 die 데이터 조회로 대체하지 않는다. DF_DIE_TO_WF_YLD는 더 이상 사용하지 않으므로 조회하지 않는다.
 - 시각 대응(사용자 확인, 2026-11-06): 동일한 대응 테스트의 DF_BIN_JSON.END_TM과 DF_WF_ALL_PRB_V2.MEASURETIME_START는 같은 값이다. DF_BIN_JSON의 날짜를 사용했다는 이유만으로 날짜가 틀렸다고 판단하지 않는다. 두 테이블의 데이터 단위 차이와 시각 값의 동일성은 구분한다. 대응 키나 재검사 간 매칭 규칙은 이 설명만으로 추정하지 않는다.
-- WADS 리포트(사용자 정의, 2026-12-16): DF_WADS_REPORT는 LOTCD(제품 코드), CATEGORY('PT1H_TEST'), PARAMETER(fail 파라미터 이름, 예 'IGATE(P)'), END_TM(KST), HTML(리포트 원문 CLOB: 트렌드 scatterplot, wafer list, 유사 parameter list, bad map)이다. HTML 원문은 query_db로 읽지 않는다.
-- WADS good/bad wafer(사용자 정의, 2026-12-16): DF_GOOD_BAD_WF는 리포트 1건당 1행이며 OPER_PARA(리포트 CATEGORY||'_'||PARAMETER, 예 'PT1H_TEST_IGATE(P)'), END_TM(리포트 END_TM과 같은 값, KST), LOT_CD(리포트 LOTCD), GOOD_WF·BAD_WF('LOT_ID.두 자리 wafer 번호'를 ', '로 이은 목록, 예 'TSSK226.15, TSSK545.03')다. 리포트와는 LOTCD=LOT_CD, CATEGORY||'_'||PARAMETER=OPER_PARA, END_TM=END_TM으로 조인한다. LOT_ID가 SYN으로 시작해도 같은 제품의 lot이다. DF_WADS_GOOD_BAD_LOT·DF_WADS_WF_LIST·DF_WADS_MAIN_OPER·WADS_TABLE은 쓰지 않는다.
+- WADS 리포트(사용자 정의, 2026-12-16): DF_WADS_REPORT는 LOTCD(제품 코드), CATEGORY('PT1H_TEST'), PARAMETER(fail 파라미터 이름, 예 'IGATE(P)'), END_TM(KST), HTML(리포트 원문 CLOB: 트렌드 scatterplot, wafer list, 유사 parameter list, bad map)이다.
+- WADS good/bad wafer(사용자 정의, 2026-12-16): DF_GOOD_BAD_WF는 리포트 1건당 1행이며 OPER_PARA(리포트 CATEGORY||'_'||PARAMETER, 예 'PT1H_TEST_IGATE(P)'), END_TM(리포트 END_TM과 같은 값, KST), LOT_CD(리포트 LOTCD), GOOD_WF·BAD_WF('LOT_ID.두 자리 wafer 번호'를 ', '로 이은 목록, 예 'TSSK226.15, TSSK545.03')다. LOT_ID가 SYN으로 시작해도 같은 제품의 lot이다. DF_WADS_GOOD_BAD_LOT·DF_WADS_WF_LIST·DF_WADS_MAIN_OPER·WADS_TABLE은 쓰지 않는다.
 - 데이터 단위만으로 테이블의 한 행이 고유 wafer 하나 또는 고유 die 하나라고 단정하지 않는다. 상세 컬럼, 식별 키, 집계·재검사 규칙은 실제 schema와 확인된 업무 정의를 따른다.
 - 검사 단계가 명시되지 않은 “수율”은 PT1H를 뜻한다. 다른 test가 명시되면 해당 test를 따른다. 이 기본값은 검사를 명시한 질문의 자재(lot/wafer) 선정에 쓰지 않는다.
 - 자재 선정은 검사(공정)별로 독립이다. 여러 검사를 함께 요청하면 검사마다 그 검사의 측정 기록으로 따로 고르며 검사별 lot/wafer 목록이 달라도 된다. 한 검사로 고른 목록을 다른 검사에 쓰지 않는다.
 - 검사 순서와 pass die(사용자 확인, 2026-12-27): FABOUT 이후 PT1H TEST → PT1C TEST → PT2H TEST 순이다. 모든 자재의 필수 검사 여부는 확정하지 않는다. PT1H TEST에서 bin category(PARAM_NM)가 PT1H인 die가 pass die이며 “수율”은 보통 이 비율이다(PT1C, PT2H 동일).
 - 공정명 표기(사용자 확인, 2026-12-27): 공정명(PROCESS, OPER_DET_DESC 등)은 테이블·행에 따라 'PT1H TEST' 또는 'PT1H'이며 같은 검사다(PT1C, PT2H 동일). PARAM_NM은 항상 'PT1H'다. 도구는 두 표기를 함께 찾아 'PT1H TEST'로 보여 주나 query_db 결과·group_by에는 저장 표기가 그대로 나온다.
-- “오늘 팹아웃 자재”는 통상 오늘 테스트가 찍힌 자재를 언급하는 업무 표현이다. 실제 FABOUT 날짜와 테스트 날짜는 별개다. 요청 맥락에 맞는 테스트 시각 컬럼을 확인하고, 둘을 자동으로 동일시하지 않는다. 검사를 명시하면 그 검사의 테스트 시각으로 고른다.
 - 동일시점 팹아웃(사용자 확인, 2026-11-15): 동일한 PT 측정일 범위를 뜻하며 실제 FABOUT 날짜 범위와는 구분한다.
 - WFID는 LOT 안의 웨이퍼 번호다. 다른 LOT에 같은 번호가 있을 수 있다. 자재 목록의 전체 웨이퍼 수는 같은 조회 범위의 LOT별 고유 웨이퍼 수를 합산한 값이다.
 - test별 bin rate를 모두 합치면 1이 된다. die 검사 이후 left와 right SDA symbol을 부여하며, 예를 들어 `??`는 pass이고 각 심볼별 fail이 지정된다. 전체 심볼별 매핑은 아직 제공되지 않았다.
@@ -24,16 +40,15 @@
 ## 아직 확인되지 않은 사항
 
 - PT1H / PT1C / PT2H 명칭의 풀네임과 H/C 등의 의미를 추정해 확정하지 않는다.
-- 실제 FABOUT 시각의 정의는 미확인이다.
 - 재검사 선택 기준, 최초/최종 검사 우선순위, 중복 처리 기준은 미확인이다.
 - 수율과 bin rate의 정확한 분모, 제외 die, 결측·미측정 처리 기준은 미확인이다. 아래 cummap 구현의 좌표별 분모와 업무 수율 분모를 혼동하지 않는다.
 - `??` 이외의 전체 left/right SDA 심볼과 fail/bin 매핑, 매핑 테이블의 업무상 권위는 미확인이다.
 - 저수율 판정 임계값·기준 출처는 미확인이다. 85%를 기본 기준으로 사용하지 않는다.
-- 시간대: 오프셋 없는 시각은 KST(공장 현지 시각)다. 테스트 날짜 컬럼과 “오늘”의 마감 시각은 실제 데이터 정의를 확인한다. 미래 날짜나 최신 데이터 날짜로 요청 날짜를 임의 대체하지 않는다.
+- 시간대: 오프셋 없는 시각은 KST(공장 현지 시각)다. 웨이퍼 테스트의 “오늘”은 용어집을 따르고, 그 밖의 날짜 컬럼과 “오늘”의 마감 시각은 실제 데이터 정의를 확인한다. 미래 날짜나 최신 데이터 날짜로 요청 날짜를 임의 대체하지 않는다.
 
 ## 기존 구현 참고 — 사용자 확인 정의와 구분
 
-다음은 기존 문서에 있던 구현 설명이다. 사용자 확인 정의나 공개 표준으로 승격하지 않고 실제 schema·도구 계약과 대조하며, 위 미확인 사항을 해소한 것으로 취급하지 않는다.
+사용자 확인 정의나 공개 표준으로 승격하지 않고 실제 schema·도구 계약과 대조하며, 위 미확인 사항을 해소한 것으로 취급하지 않는다.
 
 - 웨이퍼 PT1H/PT1C 수율은 DF_WF_ALL_PRB_V2의 PARAM_NM='PT1H'/'PT1C'이고 PROCESS가 그 검사인 값이며 0–1 비율이다.
 - 오늘·일별 수율 조회는 DF_WF_ALL_PRB_V2에서 PROCESS와 `MEASURETIME_START >= :start_dt AND MEASURETIME_START < :end_dt`를 함께 필터링하고 PARAM_NM별로 집계한다(PT1H만 물으면 PARAM_NM='PT1H'). DF_BIN_JSON에서 고른 lot만으로 날짜 조건 없이 수율을 조회하면 요청한 테스트 범위를 보존했다고 보장할 수 없다.
@@ -54,14 +69,14 @@
 
 ### DF_ALL_PARA_PRB (제품·공정별 파라미터 목록)
 
-- 제품(LOT_CD)과 검사공정(PROC_GBN_CD: PT1H, PT1C)마다 어떤 파라미터(PARAM_NM)가 있는지 담은 목록이다. PARAM_NM은 DF_WF_ALL_PRB_V2의 PARAM_NM과 같은 이름이다.
+- 제품(LOT_CD)과 검사공정(PROC_GBN_CD: PT1H, PT1C)마다 어떤 파라미터(PARAM_NM)가 있는지 담은 목록이다.
 - PARAM_KIND_CD: I는 item(VTH, FMAX 같은 측정값), B는 bin(X(Y) 모양, pass bin PT1H·PT1C, CFTA)이다.
 - PARAM_SEQNO: 공정 안에서의 표시 순서다.
 - YIELD_TABLE: 렌더러가 DF_ALL_PARA_PRB에서 해당 LOT_CD의 TRIM(YIELD_TABLE)='o' 파라미터를 직접 조회한다. PT1H, PT1C, PT2H(해당 항목이 있는 제품만) 차례로 각각 PARAM_SEQNO 순서에 따라 정확한 PARAM_NM을 표시하며 x는 제외한다. 주차·그룹 보고서 파라미터는 x100 소수 1자리, % 없이 표시한다. GMS는 원값 소수 1자리, lot/wafer 수는 정수다. 답변에는 전체 파라미터가 아니라 YIELD_TABLE='o' 파라미터라고 설명한다.
 
 ### DF_WF_ALL_PRB_V2 (wafer별 수율·파라미터 값)
 
-- 한 행은 wafer 하나·검사공정(PROCESS) 하나·파라미터(PARAM_NM) 하나의 값(VALUE)이다. wafer 수율과 파라미터 조회는 이 테이블을 사용한다.
+- 한 행은 wafer 하나·검사공정(PROCESS) 하나·파라미터(PARAM_NM) 하나의 값(VALUE)이다.
 - LOT_CD(PRODUCT와 같은 값)는 제품 코드다.
 - ALIAS_LOT_ID는 원래 lot이다. LOT_ID는 ALIAS_LOT_ID와 같거나, 스플릿된 lot이면 다른 ID다(예: 4SS7T9A → 4SS7T9AA, 4SSOYR2 → 4SSZ11TA). 원래 lot은 ID 모양으로 짐작하지 말고 ALIAS_LOT_ID 컬럼으로 확인한다. lot은 LOT_ID를 뜻하고 lot 수는 distinct LOT_ID로 센다(스플릿 lot도 별도 lot).
 - WFID는 wafer 번호이며 한 자리 번호는 앞에 0 없이 적힌다(예: '7'). ALIAS_LOT_ID_N은 ALIAS_LOT_ID.두 자리 wafer 번호(예: 4SSTQXD.05)이고, GORUPKEY는 LOT_ID.두 자리 wafer 번호(예: 4SS7T9AA.10)다. wafer 수는 distinct GORUPKEY로 센다. 키를 직접 만들 때 WFID를 그대로 붙이지 말고 GORUPKEY·ALIAS_LOT_ID_N 컬럼을 사용한다.
@@ -75,7 +90,6 @@
 
 ### DF_GMS_YIELD_WEEKLY (제품별 주차 GMS)
 
-- 한 행은 제품(LOTCODE) 하나·주차(PERIOD_DATE) 하나의 FAB_YIELD, PRB_YIELD, CUM0_YIELD다.
 - PERIOD_DATE는 대시 없는 'YYYYWW' 문자열(예: '202646')이다. 문자열이라 '>= 2026-46' 같은 대시 형식 비교는 모든 주차에 맞아 버리므로, 필요한 주차를 'YYYYWW'로 바꿔 IN으로 조회한다.
 
 ### LOT 이벤트 이력
@@ -89,10 +103,4 @@
 - 식별 키는 LOT_ID, WF_ID, ALIAS_LOT_ID, LOT_CD, PROD_ID다. 수율 테이블 DF_WF_ALL_PRB_V2와는 LOT_ID와 WF_ID=WFID로 조인한다. WF_ID는 선행 0 없는 문자다(예: '7').
 - 레전드 열: EQP_ID(장비), EQP_CH(챔버), RECIPE_ID, RETICLE_ID·STEPPER_ID·STEPPER_RECIPE_ID·CHUCK_ID·START_CHUCK_ID(포토 공정에만 값), ZONE_ID, EQP_MODEL_CD, FLOW_ID, PORT_NO, BATCH_ID, WF_CNT, RWK_CNT(리워크 횟수), HOT_TYP, TRBL_LOT_YN, DELAY_TIME, END_TM(공정 종료 시각 'YYYY-MM-DD HH24:MI:SS').
 - 장비·챔버·레시피·레티클 등 레전드별 수율 비교는 이 테이블과 DF_WF_ALL_PRB_V2를 LOT_ID 및 WF_ID=WFID로 조인해 query_db와 Python으로 멤버십을 조회·구성한다. OPER_ID별 EQP_ID 그룹을 포함한 모든 공식 그룹 수율 표는 render_yield_table로 렌더링하며 직접 만들지 않는다. 같은 OPER_ID에서 한 wafer에 여러 EQP 행이 매칭되면 임의 중복 제거 없이 clarify로 분류 기준을 확인한다. 기간(최근 N주)은 기존 규칙대로 수율 측정일 기준이다. 사용자가 OPER_ID나 공정 설명을 주면 이 테이블에서 찾는다.
-- 장비 이력 조회에는 DF_WF_LEGEND를 사용한다. DF_LEGEND_LONG과 DF_FDC_ALARM은 장비 이력 용도로 쓰지 않으며, DF_LEGEND_LONG을 대체로 쓰지 않는다.
-
-## 계속 지식을 추가하는 방법과 사내 이식
-
-이 파일을 UTF-8 Markdown으로 편집한다. 새 지식에는 정의, 적용 제품/검사 범위, 출처·확인일을 함께 적고 미확인은 그대로 표시한다. 공개 일반 설명은 별도 절에 출처와 적용 한계를 적고 사내 정의를 덮어쓰지 않는다(현재 없음).
-
-Yield 플러그인이 매 요청 시작에 이 문서 전체와 기준 시각을 함께 넣으므로 수정은 다음 요청부터 반영된다. 사내 이식 시 플러그인과 같은 상대 경로로 이 파일을 배포하며 별도 NAS/MongoDB 지식 저장소나 profile 스킬 복사본은 필요 없다. 읽기 전용 이미지라면 재배포하거나 이 파일을 마운트한다. 이 문서는 격리·인증·도구 권한을 변경하지 않는다.
+- 장비 이력 조회에는 DF_WF_LEGEND를 사용한다. DF_LEGEND_LONG과 DF_FDC_ALARM은 장비 이력 용도로 쓰지 않는다.
----- 차이 끝 -----

할 일:
1. 읽기만: <사내 저장소>의 domain-notes.md 가 원본 부모(5df6635cae)와 같은지 비교해 "같음/다름(어디)"을 적으십시오. 사내에서 더하거나 고친 줄이 있으면 그 줄을 적습니다. <클론 폴더>에 커밋이 없으면 위 차이의 '-' 줄과 앞뒤 줄이 사내 파일에 그대로 있는지로 비교합니다. behavior.md 에 "HTML 컬럼 제외"와 DF_GOOD_BAD_WF 조인 지침이 있는지도 보십시오. 없으면 domain-notes.md 의 해당 두 문장은 빼지 말고 그렇게 적으십시오.
2. 적용: 위 차이와 같은 변경을 사내 파일에 하십시오. 부모와 같으면 <클론 폴더>의 a66c407f8d 버전 내용으로 바꾸고, <클론 폴더>에 커밋이 없으면 위 차이를 손으로 옮깁니다. 부모와 다르면 차이만 손으로 옮기고 사내 수정은 살리십시오. 사내 수정이 "팹아웃"이나 "오늘"을 용어집과 다르게 정의하면 고르지 말고 두 문장을 질문(WKQ)으로 올리고 멈추십시오. UTF-8(BOM 없음)로 저장하고 위 목록 밖 파일은 고치지 않습니다.
3. 글자 수 확인: 다음 명령의 결과를 적으십시오. 사내 파일이 원본과 다르면 꼭 보고합니다.
   & $PY -c "import pathlib,sys; print(len(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')))" "<HERMES 루트>/yield_addons/plugins/yield/instructions/domain-notes.md"   (원본 9369)
   Current turn time 노트까지 합친 길이는 4번 테스트가 확인합니다. 상한을 넘으면 사내에서 더한 글을 마음대로 줄이지 말고, 글자 수와 줄일 후보 문장을 질문(WKQ)으로 올리고 멈추십시오. 상한이나 테스트 값을 바꾸지 마십시오.
4. 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_yield_plugin.py -q -p no:cacheprovider -rs -k test_turn_context_stays_under_hook_spill_limit
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 345 passed, 2 skipped. 사내에서는 WK-S23 뒤 대비 새 실패 0)
5. 동작 확인(가능하면 로컬 라우터로. 아래 "재시작"대로 라우터와 시험 사번 dashboard 를 새로 띄운 뒤, 07:00 이후에 합니다): 시험 사번의 새 대화에서 "오늘 fabout 자재 맵 보여줘" 라고 묻고 다음을 보십시오.
   - 어느 검사인지 되묻지 않는지.
   - DF_WF_ALL_PRB_V2 를 조회한 query_db 호출의 조건이 MEASURETIME_START >= <전날>T07:00:00, MEASURETIME_START < <오늘>T07:00:00 이고, PROCESS 제한이 없는지.
   - 답변이 07:00 ~ 07:00 기간을 밝히는지.
   - 그 기간에 데이터가 있으면 맵이 검사별로 나오는지. 0건이면 0건이라고 답하는 것이 맞고, 다른 날짜로 바꿔 답하면 실패입니다.
   원본 확인 결과(2026-12-31): 도구 인자는 MEASURETIME_START ge 2026-12-30T07:00:00, lt 2026-12-31T07:00:00 이었고 검사를 되묻지 않았습니다. 로컬 DB 의 최신 MEASURETIME_START 가 2026-12-27 18:24:26 이라 그 기간은 0건이었고 맵은 그려지지 않았습니다. 그래서 검사별로 맵이 나오는 것은 원본에서 확인하지 못했습니다. 사내에서 데이터가 있는 날에 꼭 봅니다.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 함께 확인합니다.
6. WEEK_PROGRESS.md 에 결과(1번 같음/다름, 고친 파일, 3번 글자 수, 테스트 passed/failed/skipped 수, 5번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

재시작:
- domain-notes.md 는 Yield 플러그인이 초기화될 때(plugins/yield/__init__.py) 한 번만 읽습니다. 파일만 바꾸면 떠 있는 dashboard 는 옛 내용을 계속 씁니다. 라우터와 사번 dashboard 를 모두 다시 시작해야 반영됩니다. 이번에 지운 절의 "수정은 다음 요청부터 반영된다"는 설명은 따르지 마십시오.
- 라우터는 정상 종료(Ctrl+C 또는 SIGTERM)하십시오. SIGKILL 로 끄면 사번 dashboard 가 옛 세션 토큰을 가진 채 자기 포트에 남을 수 있습니다. 그러면 새 라우터에서 websocket 이 403 이 되고 dashboard 를 다시 띄우지 못합니다.
- 라우터를 끈 뒤 옛 dashboard 프로세스가 남아 있지 않은지 확인하고 새로 띄우십시오. 운영 재시작은 배포(WK-S8)에서 합니다.

정해지지 않은 것(추측해서 지침에 더하지 말고, 필요하면 질문(WKQ)으로 올리십시오):
- "어제", "이번 주" 등 다른 날짜 표현도 07시 기준인지는 사용자가 정하지 않았습니다.
- 07:00 전에 물은 "오늘"이 어느 기간인지도 사용자가 정하지 않았습니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, turn_time_note 등 코드로 07시 기준 넣기, 글자 수 상한 바꾸기, 사내에서 더한 지식을 묻지 않고 지우기, 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S25. 도메인 용어집: 웨이퍼 테스트의 모든 날짜에 07시 기준 (원본 a007e74b1c, 2026-12-31 추가)

```text
WK-S25 를 하십시오. 도메인 지식 문서 domain-notes.md 에서 웨이퍼 테스트 기준 "오늘"을 모든 날짜로 넓히고, WK-S24 에서 빠진 DF_GMS_YIELD_WEEKLY 행 정의를 되살리는 지침 변경입니다. 원본 커밋은 a007e74b1c(부모 3b79e29921) 하나이고, 코드·테스트·화면·dist 변경은 없습니다. WK-S24 까지 끝나 있어야 합니다. WK-S24 를 아직 안 했으면 WK-S24 를 먼저 하고, 두 단계를 하나로 합치지 마십시오.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. 차이 전체가 아래에 있으므로 <클론 폴더>에 이 커밋이 없어도 진행할 수 있습니다.

뜻(사용자 확인, 2026-12-31):
- 웨이퍼 테스트 질문의 모든 날짜(오늘, 어제, 특정일, 기간)에 07시 기준을 씁니다. 날짜 D 는 D-1 일 07:00부터 D 일 07:00 전까지(KST, 끝 시각 미포함)입니다.
- 특정일: 12/27 = 12/26 07:00 ~ 12/27 07:00.
- 오늘이 31일이면 오늘 = 30일 07:00 ~ 31일 07:00, 어제 = 29일 07:00 ~ 30일 07:00.
- 기간은 첫날의 시작부터 마지막 날의 끝까지입니다. 12/1~12/7 = 11/30 07:00 ~ 12/7 07:00.
- WK-S24 의 "정해지지 않은 것"에 있던 "어제" 등 다른 날짜 표현은 이 정의로 정해졌습니다. WK-S24 와 다르면 이 단계를 따릅니다.
- 시간대 항목도 웨이퍼 테스트의 "오늘" 대신 "모든 날짜"가 용어집을 따른다고 고쳤습니다.
- DF_GMS_YIELD_WEEKLY: WK-S24 에서 글자 수 때문에 뺐던 한 행의 뜻(제품 하나·주차 하나의 FAB_YIELD, PRB_YIELD, CUM0_YIELD)을 되살렸습니다.
- 바뀌지 않는 것: WADS 리포트 등 웨이퍼 테스트가 아닌 데이터의 날짜, 팹아웃 자재의 뜻과 찾는 법, Current turn time 노트를 만드는 코드(turn_time_note), 도구, 원본 Hermes 엔진.

글자 수 상한:
- 상한은 WK-S24 와 같습니다. domain-notes.md 전체와 Current turn time 노트를 합친 글이 10,000자 미만이어야 합니다.
- 원본에서 합친 글은 9,993자라 여유가 거의 없습니다. domain-notes.md 만 세면 9,369자가 9,392자가 되었습니다(파일 끝 줄바꿈 포함, 바이트가 아니라 글자 수).
- 늘어난 글의 자리는 용어집 문장을 짧게 고쳐서만 만들었습니다. 용어집 밖에서 뺀 정의는 없습니다.

바뀐 파일(<클론 폴더>에서 git show --stat a007e74b1c 로 확인. 1개):
- 지침 <HERMES 루트>/yield_addons/plugins/yield/instructions/domain-notes.md

원본 차이(git show a007e74b1c --format= -- yield_addons 의 출력 그대로. "차이 시작"과 "차이 끝" 줄은 차이가 아님):
----- 차이 시작 -----
diff --git a/yield_addons/plugins/yield/instructions/domain-notes.md b/yield_addons/plugins/yield/instructions/domain-notes.md
index eae311ed85..198a798266 100644
--- a/yield_addons/plugins/yield/instructions/domain-notes.md
+++ b/yield_addons/plugins/yield/instructions/domain-notes.md
@@ -9,17 +9,17 @@
 ### 팹아웃 자재
 
 - 별칭: fabout, fab out, 팹아웃
-- 뜻: 팹아웃은 웨이퍼가 공정을 모두 마친 것이다. “팹아웃 자재”는 웨이퍼 테스트(PT1H TEST, PT1C TEST 등, 이 둘로 한정하지 않음)가 찍힌 웨이퍼와 같은 말이다.
-- 찾는 법: DF_WF_ALL_PRB_V2에서 MEASURETIME_START가 해당 기간인 웨이퍼다. PROCESS(검사)를 제한하거나 검사를 다시 묻지 않고, 그 기간에 기록이 있는 검사를 찾아 검사별로 각각 조회한다. 사용자가 검사를 말하면 그 검사만 따른다.
-- 자재·맵을 고를 때는 PT1H 기본값을 쓰지 않는다. 검사를 말하지 않은 “수율” 질문의 수율 값은 PT1H 기준이다.
-- 예: “오늘 fabout 자재 맵 보여줘” = 오늘 웨이퍼 테스트가 찍힌 웨이퍼의 맵을 검사별로.
+- 뜻: 웨이퍼가 공정을 모두 마친 것. “팹아웃 자재”는 웨이퍼 테스트(PT1H TEST, PT1C TEST 등 모든 검사)가 찍힌 웨이퍼다.
+- 찾는 법: DF_WF_ALL_PRB_V2에서 MEASURETIME_START가 해당 기간인 웨이퍼. 검사(PROCESS)를 제한하거나 되묻지 않고, 그 기간에 기록이 있는 검사마다 조회한다. 사용자가 검사를 말하면 그 검사만.
+- 자재·맵 선정에는 PT1H 기본값을 쓰지 않는다. 검사를 말하지 않은 “수율” 값은 PT1H 기준이다.
+- 예: “오늘 fabout 자재 맵 보여줘” = 오늘 테스트가 찍힌 웨이퍼의 맵을 검사별로.
 
-### 오늘 (웨이퍼 테스트 기준)
+### 날짜 (웨이퍼 테스트 기준)
 
-- 별칭: 웨이퍼 테스트 질문의 “오늘” 전부(“오늘 fabout 자재”, “오늘 나온 맵”, 오늘 테스트가 찍힌 자재)
-- 뜻: 전날 07:00부터 오늘 07:00 전까지(KST)다.
-- 찾는 법: Current turn time 노트의 “Today: start_time=...T00:00:00, end_time=...T00:00:00”은 자정 기준이다. 웨이퍼 테스트 질문에서는 이 07시 기준이 우선한다. WADS 리포트 등 웨이퍼 테스트가 아닌 데이터에는 적용하지 않는다.
-- 예: 12월 31일의 “오늘” = 2026-12-30 07:00 ~ 2026-12-31 07:00(끝 시각 미포함)
+- 별칭: 웨이퍼 테스트 질문의 모든 날짜(오늘·어제·특정일·기간, “오늘 fabout 자재”, “오늘 나온 맵”)
+- 뜻: 날짜 D = [D-1 07:00, D 07:00) KST. 기간은 첫날 시작~마지막 날 끝.
+- 찾는 법: Current turn time 노트의 Today(자정 기준)보다 우선한다. 웨이퍼 테스트가 아닌 데이터(WADS 리포트 등)는 제외.
+- 예: 12/27 = 12/26 07:00~12/27 07:00. 31일의 오늘 = 30일 07:00~31일 07:00, 어제 = 29일 07:00~30일 07:00. 12/1~12/7 = 11/30 07:00~12/7 07:00.
 
 ## 사용자가 확인한 사내 업무 정의
 
@@ -44,7 +44,7 @@
 - 수율과 bin rate의 정확한 분모, 제외 die, 결측·미측정 처리 기준은 미확인이다. 아래 cummap 구현의 좌표별 분모와 업무 수율 분모를 혼동하지 않는다.
 - `??` 이외의 전체 left/right SDA 심볼과 fail/bin 매핑, 매핑 테이블의 업무상 권위는 미확인이다.
 - 저수율 판정 임계값·기준 출처는 미확인이다. 85%를 기본 기준으로 사용하지 않는다.
-- 시간대: 오프셋 없는 시각은 KST(공장 현지 시각)다. 웨이퍼 테스트의 “오늘”은 용어집을 따르고, 그 밖의 날짜 컬럼과 “오늘”의 마감 시각은 실제 데이터 정의를 확인한다. 미래 날짜나 최신 데이터 날짜로 요청 날짜를 임의 대체하지 않는다.
+- 시간대: 오프셋 없는 시각은 KST(공장 현지 시각)다. 웨이퍼 테스트의 모든 날짜는 용어집을 따르고, 그 밖의 날짜 컬럼과 “오늘”의 마감 시각은 실제 데이터 정의를 확인한다. 미래 날짜나 최신 데이터 날짜로 요청 날짜를 임의 대체하지 않는다.
 
 ## 기존 구현 참고 — 사용자 확인 정의와 구분
 
@@ -90,6 +90,7 @@
 
 ### DF_GMS_YIELD_WEEKLY (제품별 주차 GMS)
 
+- 한 행은 제품(LOTCODE) 하나·주차(PERIOD_DATE) 하나의 FAB_YIELD, PRB_YIELD, CUM0_YIELD다.
 - PERIOD_DATE는 대시 없는 'YYYYWW' 문자열(예: '202646')이다. 문자열이라 '>= 2026-46' 같은 대시 형식 비교는 모든 주차에 맞아 버리므로, 필요한 주차를 'YYYYWW'로 바꿔 IN으로 조회한다.
 
 ### LOT 이벤트 이력
----- 차이 끝 -----

할 일:
1. 읽기만: <사내 저장소>의 domain-notes.md 가 원본 부모(3b79e29921, WK-S24 를 마친 내용)와 같은지 비교해 "같음/다름(어디)"을 적으십시오. 사내에서 더하거나 고친 줄이 있으면 그 줄을 적습니다. <클론 폴더>에 커밋이 없으면 위 차이의 '-' 줄과 앞뒤 줄이 사내 파일에 그대로 있는지로 비교합니다.
2. 적용: 위 차이와 같은 변경을 사내 파일에 하십시오. 부모와 같으면 <클론 폴더>의 a007e74b1c 버전 내용으로 바꾸고, <클론 폴더>에 커밋이 없으면 위 차이를 손으로 옮깁니다. 부모와 다르면 차이만 손으로 옮기고 사내 수정은 살리십시오. DF_GMS_YIELD_WEEKLY 행 정의가 이미 있으면 두 번 넣지 않습니다. 사내 수정이 날짜 기준을 용어집과 다르게 정의하면 고르지 말고 두 문장을 질문(WKQ)으로 올리고 멈추십시오. UTF-8(BOM 없음)로 저장하고 위 목록 밖 파일은 고치지 않습니다.
3. 글자 수 확인: 다음 명령의 결과를 적으십시오. 사내 파일이 원본과 다르면 꼭 보고합니다.
   & $PY -c "import pathlib,sys; print(len(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')))" "<HERMES 루트>/yield_addons/plugins/yield/instructions/domain-notes.md"   (원본 9392)
   Current turn time 노트까지 합친 길이는 4번 테스트가 확인합니다. 상한을 넘으면 사내에서 더한 글을 마음대로 줄이지 말고, 글자 수와 줄일 후보 문장을 질문(WKQ)으로 올리고 멈추십시오. 상한이나 테스트 값을 바꾸지 마십시오.
4. 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_yield_plugin.py -q -p no:cacheprovider -rs -k test_turn_context_stays_under_hook_spill_limit
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 345 passed, 2 skipped. 사내에서는 WK-S24 뒤 대비 새 실패 0)
5. 동작 확인(가능하면 로컬 라우터로. 아래 "재시작"대로 라우터와 시험 사번 dashboard 를 새로 띄운 뒤에 합니다): 시험 사번의 새 대화에서 "12월 27일 fabout 자재 맵 보여줘" 라고 묻고 다음을 보십시오. 사내에 그날 데이터가 없으면 데이터가 있는 날짜 D 로 바꿔 묻고, 시각도 D-1 일 07:00 ~ D 일 07:00 으로 바꿔 봅니다.
   - 어느 검사인지 되묻지 않는지.
   - DF_WF_ALL_PRB_V2 를 조회한 query_db 호출의 조건이 MEASURETIME_START >= 2026-12-26T07:00:00, MEASURETIME_START < 2026-12-27T07:00:00 이고, PROCESS 제한이 없는지.
   - load_wafer_maps 를 검사별로 따로 부르고, 호출마다 start_time 2026-12-26T07:00:00, end_time 2026-12-27T07:00:00 이 같은지.
   - 화면에 나온 맵의 검사와 기간이 질문과 맞는지. 도구 인자만 보고 통과로 적지 않습니다.
   원본 확인 결과(2026-12-31):
   - 도구 인자는 위와 같았습니다. query_db 결과는 192행이었고, PT1H TEST 와 PT1C TEST 가 각각 10 lot, 96 wafer 였습니다.
   - PT1C TEST 는 84 wafer 의 맵을 그렸습니다. 나머지 12 wafer 는 맵이 없었습니다.
   - PT1H TEST 의 첫 백그라운드 실행은 인자 파일을 상대 경로 이름으로 받아, 관계없는 옛 요청(지난주, 12/21~12/28)의 맵을 그렸습니다. 모델이 이를 알아채 그 결과를 버리고, 맞는 인자 파일의 절대 경로로 다시 실행해 84 wafer 의 맵을 그렸습니다.
   - 12 wafer 차이와 옛 인자 파일 문제는 이번 용어집 변경과 관계없습니다. 이 단계에서 고치지 않습니다. 사내에서도 나오면 검사, wafer 수, 실행한 인자 파일 경로(사번은 가림)를 질문(WKQ)으로 올리십시오.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 함께 확인합니다.
6. WEEK_PROGRESS.md 에 결과(1번 같음/다름, 고친 파일, 3번 글자 수, 테스트 passed/failed/skipped 수, 5번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

재시작:
- domain-notes.md 는 Yield 플러그인이 초기화될 때 한 번만 읽습니다. 라우터와 사번 dashboard 를 모두 다시 시작해야 반영됩니다. 끄는 방법과 옛 프로세스 확인은 WK-S24 의 "재시작"과 같습니다. 운영 재시작은 배포(WK-S8)에서 합니다.

아직 자정 기준인 곳(이번에 고치지 않음. 줄 번호는 원본 a007e74b1c 기준, 경로는 <HERMES 루트>/yield_addons/plugins/yield 아래):
- tools/yield_report_data.py:6, 303-308: 일·월 묶음은 YEAR/MONTH/DAY, 주 묶음은 WEEK_HYNIX 열을 그대로 씁니다. DAY 는 TRUNC(MEASURETIME_START)와 같은 달력 날짜입니다.
- tools/yield_report_data.py:319, 326-327: 최근 N주/월/일의 기준일은 최신 측정 시각의 달력 날짜이고, 조회 기간은 첫날 00:00부터 마지막 날 다음 날 00:00 전까지입니다.
- instructions/domain-notes.md:84: DAY·WEEK_HYNIX 와 최근 N주/월/일을 측정 시각의 달력 날짜로 설명합니다.
- tools/latest_measurement.py:21: measurement_date 는 최신 측정 시각의 달력 날짜입니다.
- tools/load_wafer_maps.py:172-173, 397: recent_weeks 는 TRUNC(MAX(END_TM))을 기준으로 달력 주를 셉니다.
- tools/load_wafer_maps.py:179: end_time 설명이 마지막 날을 포함하려면 다음 자정을 쓰라고 안내합니다.
그래서 같은 날짜를 물어도 기간 리포트·표와 query_db·맵 조회의 자재나 수율이 다를 수 있습니다. 어느 쪽에 맞출지는 사용자가 정하지 않았습니다. 규칙을 만들거나 도구를 고치지 말고, 충돌을 보면 질문 문장, 쓴 도구, 두 기간, 달라진 값을 질문(WKQ)으로 올리십시오.

정해지지 않은 것(추측해서 지침에 더하지 말고, 필요하면 질문(WKQ)으로 올리십시오):
- 07:00 전에 물은 "오늘"이 어느 날짜를 가리키는지는 사용자가 따로 정하지 않았습니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, turn_time_note 나 리포트·맵 도구에 07시 기준 넣기, 글자 수 상한 바꾸기, 사내에서 더한 지식을 묻지 않고 지우기, 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S26. 학습 승인: 스킬은 승인 뒤에만 저장 (원본 797d198ea0, 2026-12-31 추가)

```text
WK-S26 을 하십시오. 끄고 있던 자동 학습을 다시 켜되, 스킬은 직원이 "설정 > 학습 승인"에서 승인해야만 저장되게 하는 백엔드+화면 변경입니다. 원본 커밋은 797d198ea0(부모 bf3196b282) 하나입니다. WK-S25 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. dist 를 뺀 차이 전체가 아래에 있으므로 <클론 폴더>에 이 커밋이 없어도 진행할 수 있습니다.
화면 폴더(harness_console)는 WK-S23 과 같은 예외로, 이 단계에 한해 아래 목록의 src 파일 6개와 dist 만 바꿉니다. WK-S23 의 화면 쪽을 하지 않았으면(웹 화면 폴더 없음, 다른 dist 사용) 화면 쪽을 "해당 없음"으로 적고 배포 전에 주인에게 질문(WKQ)으로 올리십시오. 승인할 화면이 없으면 제안이 쌓이기만 하고 저장할 방법이 없습니다.

백엔드 설명서와 다른 점(이 단계가 우선):
- INTERNAL_BACKEND_PORTING_GUIDE.md 는 자동 학습(auxiliary.background_review, curator)을 다시 켜지 말라고 하고, test_auto_learning_off.py 를 돌리라고 합니다. 이 단계 뒤에는 background_review 는 켜고 curator 는 계속 끕니다. test_auto_learning_off.py 는 지웁니다. 새 정책의 테스트는 test_learning_approval.py 가 대신합니다. 이 삭제는 WK-1 규칙 9 의 예외입니다.

동작:
- 답변이 끝난 뒤 Hermes 의 학습 검토(background_review)가 다음에 쓸 만한 분석 절차를 찾아 스킬로 제안합니다. 모델 호출이 더 생기므로 사용량이 늘 수 있습니다.
- 모든 스킬 쓰기(자동 제안, 대화 중 요청, 생성·수정·삭제)는 바로 저장되지 않고 <사번 홈>/.hermes/pending/skills 에 대기합니다. 직원이 승인하면 저장되고 새 대화부터 쓰입니다. 거절하면 제안을 버리며 되돌릴 수 없습니다.
- 개인 선호(memory)는 승인 없이 바로 저장합니다. 자동 검토가 memory 를 쓰지 않게 memory.nudge_interval 은 0 입니다.
- curator 는 승인 단계 밖에서 스킬을 보관함으로 옮기므로 계속 꺼 둡니다.
- 화면: 왼쪽 메뉴 "설정" 버튼과 설정 창의 "학습 승인"에 대기 건수 배지가 나옵니다. 대기가 있으면 설정 창이 "학습 승인"으로 열립니다. 목록은 30초마다 다시 읽습니다. 항목마다 내용 보기, 승인, 거절이 있습니다. 거절과 스킬 삭제 승인은 한 번 더 묻습니다. "자동 학습 제안" 스위치로 직원이 제안을 끌 수 있습니다.
- 스킬 승인이 꺼져 있으면(채팅의 /skills approval off 등) 경고와 "다시 켜기"가 나옵니다. 다시 켜지 않아도 다음 사번 dashboard 시작 때 라우터가 다시 켭니다.

기존 사번 홈(router.py _prepare_home):
- skills.write_approval 이 true 가 아닌 홈은 옛 정책의 홈으로 봅니다. dashboard 를 시작할 때 한 번 background_review.enabled: true, skills.write_approval: true, memory.nudge_interval: 0 을 쓰고, memory.write_approval 은 값이 없을 때만 false 를 씁니다. 나머지 설정은 그대로 둡니다.
- 그 뒤 직원이 자동 학습 제안을 끄면 그 값은 유지됩니다. curator.enabled 는 시작할 때마다 false 로 맞춥니다.

바뀐 점(요지, 원본 기준):
- plugins/yield/learning_guard.py(새 파일): 훅 두 개입니다. pre_tool_call 은 write_file 과 patch 가 스킬 폴더에 직접 쓰는 것을 막습니다(여러 파일을 고치는 패치는 파일마다, 링크와 대소문자가 다른 경로도 봅니다). transform_tool_result 는 대기로 들어간 결과의 문구를 "아직 저장되지 않았다. 설정 > 학습 승인에서 승인해야 저장된다"로 바꿉니다.
- plugins/yield/__init__.py: register_learning_guard 를 register_code_images 보다 먼저 부릅니다. 순서를 바꾸지 마십시오.
- plugins/yield/dashboard/plugin_api.py: GET /api/plugins/yield/learning/pending, POST /api/plugins/yield/learning/pending/{skills|memory}/{id}/approve 와 /reject 를 더합니다. 대기 기록은 그 사번 dashboard 의 홈에서만 읽습니다. id 는 16진수 8자리만 받고 아니면 404 입니다. 승인 적용이 실패하면 409 를 주고 제안은 남깁니다.
- plugins/yield/instructions/behavior.md: 5번째 줄 하나를 바꿉니다. 파일은 정확히 4,000자로 상한에 닿아 있습니다. 한 글자라도 늘리면 Hermes 가 이 지침 전체를 건너뜁니다.
- config.yaml.template, router.py: 위 정책입니다.
- 화면: Settings.tsx 의 LearningPane, settings-api.ts 와 settings-model.ts 의 대기 목록·결정, Settings.css.
- 바뀌지 않는 것: 원본 Hermes 엔진, 라우터의 주소와 라우팅, Oracle 조회, 맵.

막지 못하는 것(알려진 한계, 보안 통제로 보고하지 마십시오):
- 모델이 terminal 이나 execute_code 로 SKILL.md 를 직접 쓰는 것은 막지 않습니다.
- 직원이 자기 config.yaml 을 직접 바꾸는 것도 막지 않습니다. 다음 dashboard 시작 때 정책이 다시 들어갑니다.

바뀐 파일(git show --name-status --no-renames 797d198ea0 -- yield_addons 로 확인. dist 를 빼고 19개: 수정 14, 신규 4, 삭제 1):
- 백엔드 수정 5 <HERMES 루트>/yield_addons/: config.yaml.template, router.py, plugins/yield/__init__.py, plugins/yield/dashboard/plugin_api.py, plugins/yield/instructions/behavior.md
- 백엔드 신규 1: plugins/yield/learning_guard.py
- 백엔드 테스트 수정 3 tests/: test_memory_delegation_on.py, test_router.py, test_yield_plugin.py
- 백엔드 테스트 신규 3: test_learning_api.py, test_learning_approval.py, test_learning_guard.py. 삭제 1: test_auto_learning_off.py
- 화면 수정 6 <HERMES 루트>/yield_addons/yagent_frontend/harness_console/src/web/: Settings.css, Settings.test.tsx, Settings.tsx, settings-api.ts, settings-model.test.ts, settings-model.ts
- 화면 dist: harness_console/dist (다시 빌드한 결과. assets 의 해시 파일 72개가 새 이름으로 바뀌고 index.html 이 수정됨)

원본 차이(git show --no-renames 797d198ea0 --format= -- yield_addons ':(exclude)yield_addons/yagent_frontend/harness_console/dist' 의 출력 그대로. "차이 시작"과 "차이 끝" 줄은 차이가 아님. dist 는 뺌):
----- 차이 시작 -----
diff --git a/yield_addons/config.yaml.template b/yield_addons/config.yaml.template
index 29903242ff..b255b280bb 100644
--- a/yield_addons/config.yaml.template
+++ b/yield_addons/config.yaml.template
@@ -34,11 +34,19 @@ tools:
 terminal:
   env_passthrough: [MPLBACKEND]
 
-# No automatic learning: the post-turn review fork wrote a wrong lesson into a user skill once.
-# Hermes' own switches; /refine and an asked-for skill_manage save still work.
+# Learning with approval. The post-turn review fork wrote a wrong lesson into a user skill once
+# (2026-12-06), so every skill write is staged under $HERMES_HOME/pending/skills until the employee
+# approves it in 설정 > 학습 승인. Memory holds personal preferences only and saves without approval;
+# nudge_interval 0 keeps the unattended fork away from the memory tool. The curator archives skills
+# outside the approval gate, so it stays off.
 auxiliary:
   background_review:
-    enabled: false
+    enabled: true
+skills:
+  write_approval: true
+memory:
+  write_approval: false
+  nudge_interval: 0
 curator:
   enabled: false
 
diff --git a/yield_addons/plugins/yield/__init__.py b/yield_addons/plugins/yield/__init__.py
index 2bfbfcf0a3..37d1a17841 100644
--- a/yield_addons/plugins/yield/__init__.py
+++ b/yield_addons/plugins/yield/__init__.py
@@ -236,7 +236,9 @@ def register(ctx):
             "yield: saved wafer items are off; set plugins.entries.yield.allow_tool_override: true in config.yaml")
     ctx.register_hook("pre_llm_call", plugin.pre_llm_call)
     from .code_images import register as register_code_images
+    from .learning_guard import register as register_learning_guard
 
+    register_learning_guard(ctx)
     register_code_images(ctx)
     ctx.register_system_prompt_section("yield.behavior", _note("behavior.md"))
     ctx.register_system_prompt_section("yield.files", FILES_NOTE)
diff --git a/yield_addons/plugins/yield/dashboard/plugin_api.py b/yield_addons/plugins/yield/dashboard/plugin_api.py
index 2457fc705a..1e87a02ce2 100644
--- a/yield_addons/plugins/yield/dashboard/plugin_api.py
+++ b/yield_addons/plugins/yield/dashboard/plugin_api.py
@@ -2,8 +2,9 @@
 
 Read-only views of the results the yield tools published (``results.publish``): product codes, the
 results of a stored session, table pages, artifact files and packed matrix-panel byte ranges.
-``/wafer-items`` lists the wafers this employee registered in chat (``wafer_items.py``) with their maps, and
-is the only part that changes user data: rename, delete, unregister. The router checks Origin on those methods.
+Two parts change user data, and the router checks Origin on those methods. ``/wafer-items`` lists the wafers
+this employee registered in chat (``wafer_items.py``) with their maps: rename, delete, unregister.
+``/learning/pending`` lists the skill and memory writes Hermes staged for approval: approve, reject.
 ``/results/{id}/wafers`` writes one derived cache, ``wafer_tiles.*``, inside the result's own directory when the
 result was published without it.
 
@@ -49,6 +50,9 @@ HTML_CSP_BY_KIND = {"wads-report": SCRIPT_FREE_HTML_CSP}
 PRIVATE = {"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"}
 MAP_WORKERS = ThreadPoolExecutor(max_workers=2, thread_name_prefix="yield-item-maps")  # slow maps starve nothing else
 TILES_LOCK = threading.Lock()  # sidecar builds are rare: one at a time is enough
+PENDING_ID = re.compile(r"[0-9a-f]{8}")
+MAX_PREVIEW_CHARS = 20_000
+LEARNING_LOCK = threading.Lock()  # one decision at a time: a double click must not apply a record twice
 
 
 @functools.cache
@@ -389,3 +393,99 @@ async def wafer_item_maps(item_id: str, limit: int = Query(24, ge=1, le=60), off
         wafers, source = await asyncio.to_thread(maps.cached_maps, *query), maps.SOURCE_TIMEOUT
     return JSONResponse({"item_id": item["id"], "total": len(item["wafers"]), "offset": offset, "source": source,
                          "wafers": wafers}, headers=PRIVATE)
+
+
+def _as_replayed(op: dict) -> dict:
+    """``patch`` with ``content`` replays as a full rewrite; Hermes' diff would call it a failing patch."""
+    return {**op, "action": "edit"} if op.get("action") == "patch" and op.get("content") else op
+
+
+def _memory_preview(op: dict) -> str:
+    """One memory op as diff lines. ``matched_entry`` is the whole entry approval is pinned to."""
+    action, entry = op.get("action"), op.get("matched_entry")
+    old, new = op.get("old_text") or "", op.get("content") or op.get("new_text") or ""
+    if action == "patch":
+        lines = [f"  {entry}"] if entry else []
+        return "\n".join([*lines, f"- {old}", f"+ {new}"])
+    lines = [f"- {entry or old}"] if action in ("remove", "replace") else []
+    return "\n".join(lines if action == "remove" else [*lines, f"+ {new}"])
+
+
+def _pending_item(record: dict) -> dict:
+    from tools import write_approval as wa
+
+    payload = record["payload"]
+    batch = payload.get("action") == "batch"
+    if record["subsystem"] == wa.SKILLS:
+        payload = {**payload, "operations": [_as_replayed(op) for op in payload["operations"]]} if batch \
+            else _as_replayed(payload)
+        names = [op.get("name") or "" for op in payload["operations"]] if batch else [payload["name"]]
+        target = ", ".join(dict.fromkeys(names))
+        preview = wa.skill_pending_diff({"payload": payload})
+    else:
+        target = payload["target"]
+        preview = "\n".join(map(_memory_preview, payload["operations"] if batch else [payload]))
+    return {**{key: record[key] for key in ("id", "subsystem", "origin", "created_at", "summary")},
+            "action": payload["action"], "target": target, "preview": preview[:MAX_PREVIEW_CHARS],
+            "preview_truncated": len(preview) > MAX_PREVIEW_CHARS}
+
+
+def pending_learning() -> dict:
+    from tools import write_approval as wa
+
+    subsystems = (wa.SKILLS, wa.MEMORY)
+    records = [record for subsystem in subsystems for record in wa.list_pending(subsystem)]
+    return {"gates": {subsystem: wa.write_approval_enabled(subsystem) for subsystem in subsystems},
+            "items": [_pending_item(record) for record in sorted(records, key=lambda r: r["created_at"])]}
+
+
+def _check_pending_id(subsystem: str, pending_id: str) -> None:
+    """Both parts name a file under ``pending/``, so nothing but a known store and a Hermes id gets there."""
+    if subsystem not in ("skills", "memory") or not PENDING_ID.fullmatch(pending_id):
+        raise _not_found()
+
+
+def approve_pending(subsystem: str, pending_id: str) -> None:
+    """Replay the staged write, then drop its record. A replay that fails keeps the record (409)."""
+    from tools import write_approval as wa
+
+    _check_pending_id(subsystem, pending_id)
+    with LEARNING_LOCK:
+        record = wa.get_pending(subsystem, pending_id)
+        if record is None:
+            raise _not_found()
+        if subsystem == wa.SKILLS:
+            from tools.skill_manager_tool import apply_skill_pending
+            result = json.loads(apply_skill_pending(record["payload"]))
+        else:
+            from tools.memory_tool import apply_memory_pending, load_on_disk_store
+            result = apply_memory_pending(record["payload"], load_on_disk_store())
+        if not result.get("success"):
+            raise HTTPException(status_code=409, detail=str(result.get("error") or "apply failed"))
+        wa.discard_pending(subsystem, pending_id)
+
+
+def reject_pending(subsystem: str, pending_id: str) -> None:
+    from tools import write_approval as wa
+
+    _check_pending_id(subsystem, pending_id)
+    with LEARNING_LOCK:
+        if not wa.discard_pending(subsystem, pending_id):
+            raise _not_found()
+
+
+@router.get("/learning/pending")
+async def learning_pending():
+    return JSONResponse(await asyncio.to_thread(pending_learning), headers=PRIVATE)
+
+
+@router.post("/learning/pending/{subsystem}/{pending_id}/approve")
+async def approve_learning(subsystem: str, pending_id: str):
+    await asyncio.to_thread(approve_pending, subsystem, pending_id)
+    return JSONResponse({"approved": True}, headers=PRIVATE)
+
+
+@router.post("/learning/pending/{subsystem}/{pending_id}/reject")
+async def reject_learning(subsystem: str, pending_id: str):
+    await asyncio.to_thread(reject_pending, subsystem, pending_id)
+    return JSONResponse({"rejected": True}, headers=PRIVATE)
diff --git a/yield_addons/plugins/yield/instructions/behavior.md b/yield_addons/plugins/yield/instructions/behavior.md
index 18c2d78874..ceff3e77b2 100644
--- a/yield_addons/plugins/yield/instructions/behavior.md
+++ b/yield_addons/plugins/yield/instructions/behavior.md
@@ -2,7 +2,7 @@
 
 - 사용자의 원래 요청과 최신 정정을 우선한다. 현재 대화에서 사용자가 확인한 제품, 기간, 테스트/공정, operation/step, 그룹 기준은 후속 턴에 그대로 이어받고 다시 묻지 않는다. 답변 첫 줄에 `이번 대화 기준: …`로 이어받은 조건과 출처(현재 사용자 요청 또는 확인한 대화)를 밝힌다. 확인된 조건이 없으면 없다고 밝힌다. 이전 assistant의 추측이나 미확인 검색 결과는 사용자 확인이 아니다.
 - 요청된 스킬을 먼저 읽고 현재 요청, 현재 대화, 스킬, 도구 계약을 함께 확인한다. 누락된 필수 조건만 한 번의 `clarify` 호출로 하나의 카드에 모아 묻는다. 과거 기록이 없어도 조건을 만들지 않는다. 제품/operation 선택지는 실제 DB의 distinct 값에서 가져온다. 선택지를 위한 메타데이터/옵션 조회는 허용하지만, 조건 확인 전 대상 분석이나 맵을 실행하지 않는다.
-- 사용자가 저장하라고 하지 않으면 skill_manage나 memory로 스킬·메모리를 만들거나 고치지 않는다.
+- 개인 선호만 memory에 저장한다. 분석 절차는 memory가 아니라 skill_manage로만 제안한다.
 
 ## 맵 선정과 답변 계약 (스킬·메모리보다 우선)
 
diff --git a/yield_addons/plugins/yield/learning_guard.py b/yield_addons/plugins/yield/learning_guard.py
new file mode 100644
index 0000000000..3d6e4ae98b
--- /dev/null
+++ b/yield_addons/plugins/yield/learning_guard.py
@@ -0,0 +1,72 @@
+"""Keeps skill writes on the approval path.
+
+Hermes stages every ``skill_manage`` write while ``skills.write_approval`` is on, but its file tools may write into
+the skills directory directly. ``pre_tool_call`` refuses those, and ``transform_tool_result`` makes a staged result
+name the screen where Y-Agent users approve it instead of Hermes' ``/skills pending`` command.
+"""
+from __future__ import annotations
+
+import json
+from pathlib import Path
+
+BLOCKED = "스킬 파일은 직접 쓸 수 없다. skill_manage로 제안하면 사용자가 설정 > 학습 승인에서 승인한다."
+STAGED = ("아직 저장되지 않았다. 사용자가 설정 > 학습 승인에서 승인해야 저장된다. "
+          "저장됐다고 답하지 말고 이 위치를 안내한다.")
+
+
+def _targets(args: dict) -> list[str]:
+    """Every path a ``write_file`` or ``patch`` call names: ``path``, and the file headers of a V4A ``patch``
+    (read by the parser that applies them; a patch it cannot parse is refused by the tool itself)."""
+    from tools.patch_parser import parse_v4a_patch
+
+    paths = [args.get("path")]
+    if isinstance(args.get("patch"), str):
+        operations, _ = parse_v4a_patch(args["patch"])
+        paths += [path for op in operations for path in (op.file_path, op.new_path)]
+    return [path for path in paths if isinstance(path, str) and path]
+
+
+def _skill_roots() -> list[Path]:
+    from agent.skill_utils import get_skill_create_dir
+    from hermes_constants import get_hermes_home
+
+    return [root.resolve() for root in (get_hermes_home() / "skills", get_skill_create_dir()) if root]
+
+
+def _inside(path: Path, root: Path) -> bool:
+    if path.is_relative_to(root):
+        return True
+    # Another spelling of the same directory, e.g. ``Skills`` on a case-insensitive disk.
+    return root.exists() and any(parent.exists() and parent.samefile(root) for parent in (path, *path.parents))
+
+
+def pre_tool_call(tool_name="", args=None, task_id="", **_):
+    if tool_name not in ("write_file", "patch"):
+        return None
+    from tools.file_tools_paths import _resolve_entry_for_task, _resolve_path_for_task
+
+    roots = _skill_roots()
+    for target in _targets(args or {}):
+        # As the file tools resolve it. Delete and Move act on a symlink itself, the others on what it points to.
+        for resolve in (_resolve_path_for_task, _resolve_entry_for_task):
+            path = Path(resolve(target, task_id or "default"))
+            if any(_inside(path, root) for root in roots):
+                return {"action": "block", "message": BLOCKED}
+    return None
+
+
+def transform_tool_result(tool_name="", result=None, **_):
+    if tool_name not in ("skill_manage", "memory") or not isinstance(result, str):
+        return None
+    try:
+        payload = json.loads(result)
+    except ValueError:
+        return None
+    if not isinstance(payload, dict) or payload.get("staged") is not True:
+        return None
+    return json.dumps({**payload, "message": STAGED}, ensure_ascii=False)
+
+
+def register(ctx) -> None:
+    ctx.register_hook("pre_tool_call", pre_tool_call)
+    ctx.register_hook("transform_tool_result", transform_tool_result)
diff --git a/yield_addons/router.py b/yield_addons/router.py
index c31b899194..841c9d56c9 100644
--- a/yield_addons/router.py
+++ b/yield_addons/router.py
@@ -276,8 +276,12 @@ class Router:
                 parent[key] = {}
             return parent[key]
 
-        # Homes made before automatic learning was switched off get the same switches.
-        learning = (section(section(settings, "auxiliary"), "background_review"), section(settings, "curator"))
+        # Learning needs approval: every skill write is staged, and the curator, which archives skills outside
+        # that gate, stays off. A home whose gate is not on predates this policy (its review was forced off) or had
+        # the gate switched off; both get the whole policy. After that an employee's own review switch stays.
+        review = section(section(settings, "auxiliary"), "background_review")
+        curator, skills, memory = (section(settings, key) for key in ("curator", "skills", "memory"))
+        adopting = skills.get("write_approval") is not True
         onboarding = section(settings, "onboarding")  # and no Hermes intro/profile offer on a first message
         terminal = section(settings, "terminal")  # and plt.show() in execute_code saves a PNG
         passthrough = terminal.get("env_passthrough")
@@ -286,12 +290,16 @@ class Router:
         toolsets = settings.get("platform_toolsets")
         outdated = [platform for platform in template["platform_toolsets"]
                     if isinstance(toolsets, dict) and toolsets.get(platform) == PREVIOUS_TOOLSETS]
-        if (fresh or outdated or added or any(block.get("enabled") is not False for block in learning)
+        if (fresh or outdated or added or adopting or curator.get("enabled") is not False
                 or onboarding.get("first_contact") != "off"):
             for platform in outdated:
                 toolsets[platform] = template["platform_toolsets"][platform]
-            for block in learning:
-                block["enabled"] = False
+            if adopting:
+                review["enabled"] = True
+                skills["write_approval"] = True
+                memory.setdefault("write_approval", False)
+                memory["nudge_interval"] = 0
+            curator["enabled"] = False
             onboarding["first_contact"] = "off"
             terminal["env_passthrough"] = passthrough + added
             temp = home / "config.yaml.tmp"
diff --git a/yield_addons/tests/test_auto_learning_off.py b/yield_addons/tests/test_auto_learning_off.py
deleted file mode 100644
index 51b8f15f58..0000000000
--- a/yield_addons/tests/test_auto_learning_off.py
+++ /dev/null
@@ -1,35 +0,0 @@
-"""Hermes' post-turn review fork and curator stay off in every employee home the router prepares."""
-import os
-import subprocess
-import sys
-
-import yaml
-
-from conftest import REPO
-
-PROBE = ("from agent.background_review import load_background_review_settings\n"
-         "from agent import curator\n"
-         "print(load_background_review_settings()[0], curator.is_enabled())")
-
-
-def _hermes_reads(home):
-    env = {key: value for key, value in os.environ.items() if not key.startswith(("ORACLE_", "HERMES_"))}
-    env["HERMES_HOME"] = str(home)
-    done = subprocess.run([sys.executable, "-c", PROBE], cwd=REPO, env=env,
-                          capture_output=True, text=True, timeout=120, check=True)
-    return done.stdout.split()[-2:]
-
-
-def test_existing_and_new_homes_get_automatic_learning_switched_off(tmp_path):
-    from test_router import _router
-
-    proxy = _router(tmp_path, "none")
-    old = proxy.workspace("T9000001") / ".hermes"
-    old.mkdir(parents=True)
-    (old / "config.yaml").write_text("model:\n  default: kept/model\nauxiliary:\ncurator:\n", encoding="utf-8")
-    assert _hermes_reads(old) == ["True", "True"]
-
-    for employee in ("T9000001", "T9000002"):
-        _, home = proxy._prepare_home(employee)
-        assert _hermes_reads(home) == ["False", "False"]
-    assert yaml.safe_load((old / "config.yaml").read_text(encoding="utf-8"))["model"]["default"] == "kept/model"
diff --git a/yield_addons/tests/test_learning_api.py b/yield_addons/tests/test_learning_api.py
new file mode 100644
index 0000000000..26b5d1c1fc
--- /dev/null
+++ b/yield_addons/tests/test_learning_api.py
@@ -0,0 +1,181 @@
+"""``/learning/pending``: an employee reads, approves and rejects the writes the real Hermes gate staged."""
+import json
+
+import pytest
+import yaml
+
+from test_plugin_api import A, B, client, employees, get
+
+PENDING = "/learning/pending"
+
+
+def skill_text(body="Steps."):
+    return f"---\nname: test-skill\ndescription: A test skill.\n---\n\n# Test\n\n{body}\n"
+
+
+@pytest.fixture
+def gated(employees):
+    """Both employees with both gates on, acting as A."""
+    for employee in (B, A):
+        (employees.home(employee) / "config.yaml").write_text(
+            yaml.safe_dump({"skills": {"write_approval": True}, "memory": {"write_approval": True}}), encoding="utf-8")
+        employees.act_as(employee)
+    return employees
+
+
+def stage(**kwargs):
+    from tools.skill_manager_tool import skill_manage
+
+    out = json.loads(skill_manage(**{"action": "create", "name": "test-skill", **kwargs}))
+    assert out["staged"] is True, out
+    return out["pending_id"]
+
+
+def items(client):
+    response = get(client, PENDING)
+    assert response.status_code == 200 and "no-store" in response.headers["cache-control"]
+    return response.json()["items"]
+
+
+def decide(client, pending_id, decision, subsystem="skills"):
+    return get(client, f"{PENDING}/{subsystem}/{pending_id}/{decision}", "POST")
+
+
+def saved_skill(employees, employee=A):
+    found = list(employees.home(employee).glob("skills/**/SKILL.md"))
+    return found[0].read_text(encoding="utf-8") if found else None
+
+
+def save_skill(client, employees, body):
+    assert decide(client, stage(content=skill_text(body)), "approve").status_code == 200
+    assert saved_skill(employees) == skill_text(body)
+
+
+def test_a_staged_skill_is_listed_and_saved_only_by_approval(client, gated):
+    pending_id = stage(content=skill_text())
+    item, = items(client)
+    assert item.pop("created_at") > 0 and "A test skill." in item.pop("summary")
+    assert item == {"id": pending_id, "subsystem": "skills", "action": "create", "target": "test-skill",
+                    "origin": "foreground", "preview": skill_text(), "preview_truncated": False}
+    assert saved_skill(gated) is None
+
+    assert decide(client, pending_id, "approve").json() == {"approved": True}
+    assert saved_skill(gated) == skill_text()
+    assert items(client) == [] and decide(client, pending_id, "approve").status_code == 404
+
+
+def test_rejecting_drops_the_proposal(client, gated):
+    pending_id = stage(content=skill_text())
+    assert decide(client, pending_id, "reject").json() == {"rejected": True}
+    assert items(client) == [] and saved_skill(gated) is None
+    assert decide(client, pending_id, "reject").status_code == 404
+
+
+def test_a_patch_is_a_diff_and_stays_pending_when_the_skill_moved_on(client, gated):
+    save_skill(client, gated, "Old step.")
+    pending_id = stage(action="patch", old_string="Old step.", new_string="New step.")
+    preview = items(client)[0]["preview"].splitlines()
+    assert "-Old step." in preview and "+New step." in preview
+
+    other = stage(action="patch", content=skill_text("Another step."))
+    assert decide(client, other, "approve").status_code == 200
+    refused = decide(client, pending_id, "approve")
+    assert refused.status_code == 409 and refused.json()["detail"]
+    assert [item["id"] for item in items(client)] == [pending_id]
+    assert saved_skill(gated) == skill_text("Another step.")
+
+
+@pytest.mark.parametrize("batch", [False, True])
+def test_a_full_rewrite_is_previewed_as_what_approval_saves(client, gated, batch):
+    """``patch`` with ``content`` replaces the whole file; Hermes' own diff calls it a patch that would fail."""
+    save_skill(client, gated, "Old step.")
+    op = {"action": "patch", "name": "test-skill", "content": skill_text("New step.")}
+    pending_id = stage(**({"action": "", "operations": [op]} if batch else op))
+    item, = items(client)
+    assert item["action"] == ("batch" if batch else "edit") and item["target"] == "test-skill"
+    assert "-Old step." in item["preview"].splitlines() and "+New step." in item["preview"].splitlines()
+    assert decide(client, pending_id, "approve").status_code == 200
+    assert saved_skill(gated) == skill_text("New step.")
+
+
+def test_a_long_preview_is_cut(client, gated):
+    stage(content=skill_text("x" * 30_000))
+    item, = items(client)
+    assert len(item["preview"]) == 20_000 and item["preview_truncated"] is True
+
+
+def test_an_employee_neither_sees_nor_decides_another_ones_proposals(client, gated):
+    pending_id = stage(content=skill_text())
+    gated.act_as(B)
+    assert items(client) == []
+    assert {decide(client, pending_id, decision).status_code for decision in ("approve", "reject")} == {404}
+    assert saved_skill(gated, B) is None
+    gated.act_as(A)
+    assert [item["id"] for item in items(client)] == [pending_id]
+
+
+@pytest.mark.parametrize("decision", ["approve", "reject"])
+def test_only_a_hermes_id_in_a_known_store_reaches_a_file(client, gated, decision):
+    pending_id = stage(content=skill_text())
+    pending = gated.home(A) / "pending"
+    record = (pending / "skills" / f"{pending_id}.json").read_text(encoding="utf-8")
+    planted = [pending / "skills" / "ABCDEF12.json", pending / "skills" / "abcdef1.json", pending / "other" / "abcdef12.json"]
+    for path in planted:
+        path.parent.mkdir(exist_ok=True)
+        path.write_text(record, encoding="utf-8")
+    outside = gated.home(A) / "abcdef12.json"
+    outside.write_text(record, encoding="utf-8")
+    for subsystem, bad_id in [("skills", "ABCDEF12"), ("skills", "abcdef1"), ("other", "abcdef12"),
+                              ("skills", "..%2F..%2Fabcdef12"), ("..", "abcdef12"), ("%2E%2E", "abcdef12")]:
+        assert decide(client, bad_id, decision, subsystem).status_code == 404
+    assert all(path.exists() for path in [*planted, outside]) and saved_skill(gated) is None
+
+
+def test_memory_proposals_show_the_whole_entry_and_apply(client, gated):
+    from tools.memory_tool import load_on_disk_store, memory_tool
+
+    def propose(**kwargs):
+        out = json.loads(memory_tool(store=load_on_disk_store(), **kwargs))
+        assert out["staged"] is True, out
+        return out["pending_id"]
+
+    added = propose(action="add", target="user", content="Prefers tables first.")
+    item, = items(client)
+    assert (item["subsystem"], item["action"], item["target"]) == ("memory", "add", "user")
+    assert item["preview"] == "+ Prefers tables first."
+    assert decide(client, added, "approve", "memory").status_code == 200
+    user_file = gated.home(A) / "memories" / "USER.md"
+    assert "Prefers tables first." in user_file.read_text(encoding="utf-8")
+
+    changed = propose(action="patch", target="user", old_text="tables", content="charts")
+    assert items(client)[0]["preview"].splitlines() == ["  Prefers tables first.", "- tables", "+ charts"]
+    assert decide(client, changed, "approve", "memory").status_code == 200
+    propose(action="remove", target="user", old_text="charts")
+    assert items(client)[0]["preview"] == "- Prefers charts first."
+
+
+def test_the_gates_follow_the_config(client, employees):
+    for skills, memory in ((True, False), (False, True)):
+        employees.act_as(A)
+        (employees.home(A) / "config.yaml").write_text(
+            yaml.safe_dump({"skills": {"write_approval": skills}, "memory": {"write_approval": memory}}) + "#" * skills,
+            encoding="utf-8")
+        assert get(client, PENDING).json()["gates"] == {"skills": skills, "memory": memory}
+
+
+def test_the_settings_switch_reads_and_saves_through_the_original_config_api(gated):
+    from fastapi import FastAPI
+    from fastapi.testclient import TestClient
+    from hermes_cli.web_routers import config_env
+
+    app = FastAPI()
+    app.include_router(config_env.config_router)
+    app.include_router(config_env.router)
+    api = TestClient(app)
+    review = lambda: api.get("/api/config").json()["auxiliary"]["background_review"]["enabled"]
+    assert review() is True
+    patch = {"auxiliary": {"background_review": {"enabled": False}}}
+    assert api.put("/api/config", json={"config": patch}).status_code == 200
+    assert review() is False
+    from tools import write_approval
+    assert write_approval.write_approval_enabled("skills") is True
diff --git a/yield_addons/tests/test_learning_approval.py b/yield_addons/tests/test_learning_approval.py
new file mode 100644
index 0000000000..95dcc4a631
--- /dev/null
+++ b/yield_addons/tests/test_learning_approval.py
@@ -0,0 +1,98 @@
+"""Hermes proposes skills after a turn, but no skill is saved in a prepared employee home before it is approved."""
+import json
+import os
+import subprocess
+import sys
+
+import pytest
+import yaml
+
+from conftest import REPO
+
+SETTINGS = """
+import json
+from agent import curator
+from agent.background_review import load_background_review_settings
+from hermes_cli.config import load_config
+from tools import write_approval as wa
+print(json.dumps([load_background_review_settings()[0], curator.is_enabled(), wa.write_approval_enabled("skills"),
+                  wa.write_approval_enabled("memory"), load_config()["memory"]["nudge_interval"]]))
+"""
+SAVE_SKILL = """
+import sys
+from tools.skill_manager_tool import skill_manage
+from tools.skill_provenance import set_current_write_origin
+set_current_write_origin(sys.argv[1])
+print(skill_manage(action="create", name="test-skill",
+                   content="---\\nname: test-skill\\ndescription: A test skill.\\n---\\n\\n# Test\\n\\nSteps.\\n"))
+"""
+POLICY = [True, False, True, False, 0]  # review on, curator off, skill gate on, memory gate off, no memory review
+
+
+def _hermes(home, probe, *args):
+    env = {key: value for key, value in os.environ.items() if not key.startswith(("ORACLE_", "HERMES_"))}
+    env["HERMES_HOME"] = str(home)
+    done = subprocess.run([sys.executable, "-c", probe, *args], cwd=REPO, env=env,
+                          capture_output=True, text=True, timeout=120, check=True)
+    return json.loads(done.stdout.strip().splitlines()[-1])
+
+
+def _config(home):
+    return yaml.safe_load((home / "config.yaml").read_text(encoding="utf-8"))
+
+
+@pytest.fixture
+def proxy(tmp_path):
+    from test_router import _router
+
+    return _router(tmp_path, "none")
+
+
+def _home(proxy, **settings):
+    home = proxy.workspace("T9000001") / ".hermes"
+    home.mkdir(parents=True)
+    (home / "config.yaml").write_text(yaml.safe_dump(settings), encoding="utf-8")
+    return home
+
+
+def test_new_homes_and_homes_with_learning_forced_off_get_the_policy(proxy):
+    old = _home(proxy, model={"default": "kept/model"}, auxiliary={"background_review": {"enabled": False}},
+                curator={"enabled": False})
+    for employee in ("T9000001", "T9000002"):
+        _, home = proxy._prepare_home(employee)
+        assert _hermes(home, SETTINGS) == POLICY
+    assert _config(old)["model"]["default"] == "kept/model"
+
+
+def test_an_employee_who_turned_proposals_off_keeps_that(proxy):
+    _, home = proxy._prepare_home("T9000001")
+    settings = _config(home)
+    settings["auxiliary"]["background_review"]["enabled"] = False
+    (home / "config.yaml").write_text(yaml.safe_dump(settings), encoding="utf-8")
+    before = (home / "config.yaml").read_bytes()
+
+    proxy._prepare_home("T9000001")
+    assert (home / "config.yaml").read_bytes() == before
+
+
+def test_a_gate_switched_off_comes_back_and_a_memory_gate_stays_on(proxy):
+    _home(proxy, skills={"write_approval": False}, memory={"write_approval": True})
+    _, home = proxy._prepare_home("T9000001")
+    assert _hermes(home, SETTINGS) == [True, False, True, True, 0]
+
+
+@pytest.mark.parametrize("origin", ["foreground", "background_review"])
+def test_a_skill_write_waits_for_approval(proxy, origin):
+    _, home = proxy._prepare_home("T9000001")
+    out = _hermes(home, SAVE_SKILL, origin)
+    assert out["staged"] is True
+    record = json.loads((home / "pending" / "skills" / f"{out['pending_id']}.json").read_text(encoding="utf-8"))
+    assert record["origin"] == origin and record["payload"]["name"] == "test-skill"
+    assert not list(home.glob("skills/**/SKILL.md"))
+
+
+def test_without_the_gate_the_same_write_is_saved(proxy):
+    """The control for the test above: the gate is what stops the write."""
+    home = _home(proxy, skills={"write_approval": False})
+    assert "staged" not in _hermes(home, SAVE_SKILL, "background_review")
+    assert list(home.glob("skills/**/SKILL.md"))
diff --git a/yield_addons/tests/test_learning_guard.py b/yield_addons/tests/test_learning_guard.py
new file mode 100644
index 0000000000..dd3169e16e
--- /dev/null
+++ b/yield_addons/tests/test_learning_guard.py
@@ -0,0 +1,107 @@
+"""The file tools cannot write a skill past the approval gate, and a staged write names the approval screen."""
+import json
+import sys
+
+import pytest
+
+from conftest import plugin_module
+
+
+@pytest.fixture
+def home(tmp_path, monkeypatch):
+    """HERMES_HOME inside the workspace the file tools resolve relative paths against, as the router lays it out."""
+    home = tmp_path / "work" / ".hermes"
+    (home / "skills").mkdir(parents=True)
+    monkeypatch.setenv("HERMES_HOME", str(home))
+    monkeypatch.setenv("TERMINAL_CWD", str(home.parent))
+    return home
+
+
+def decision(tool, **args):
+    return plugin_module("learning_guard").pre_tool_call(tool_name=tool, args=args, task_id="t1")
+
+
+def v4a(*headers):
+    return "\n".join(["*** Begin Patch", *headers, "*** End Patch"])
+
+
+def blocked(out):
+    return out is not None and out["action"] == "block" and "학습 승인" in out["message"]
+
+
+def test_direct_writes_into_the_skills_directory_are_blocked(home):
+    (home.parent / "link").symlink_to(home / "skills")
+    for path in (str(home / "skills" / "x" / "SKILL.md"), ".hermes/skills/x/SKILL.md", "link/x/SKILL.md",
+                 str(home / "logs" / ".." / "skills" / "x" / "SKILL.md")):
+        assert blocked(decision("write_file", path=path, content="x")), path
+        assert blocked(decision("patch", path=path, old_string="a", new_string="b")), path
+
+
+@pytest.mark.skipif(sys.platform == "linux", reason="needs a case-insensitive disk")
+def test_another_case_of_the_directory_is_blocked(home):
+    assert blocked(decision("write_file", path=".hermes/Skills/x/SKILL.md", content="x"))
+
+
+@pytest.mark.parametrize("headers", [
+    ["*** Update File: .hermes/skills/x/SKILL.md", "-a", "+b"],
+    ["*** Add File: .hermes/skills/x/SKILL.md", "+b"],
+    ["***Add File: .hermes/skills/x/SKILL.md", "+b"],
+    ["*** Delete File: .hermes/skills/x/SKILL.md"],
+    ["*** Move File: draft.md -> .hermes/skills/x/SKILL.md"],
+    ["*** Move File: .hermes/skills/x/SKILL.md -> draft.md"],
+    ["*** Add File: notes.md", "+b", "*** Add File: .hermes/skills/x/SKILL.md", "+b"],
+], ids=["update", "add", "add-without-space", "delete", "move-in", "move-out", "second-file"])
+def test_every_file_of_a_multi_file_patch_is_checked(home, headers):
+    assert blocked(decision("patch", mode="patch", patch=v4a(*headers)))
+
+
+def test_deleting_a_link_inside_the_skills_directory_is_blocked(home):
+    (home.parent / "notes.md").write_text("x", encoding="utf-8")
+    (home / "skills" / "link.md").symlink_to(home.parent / "notes.md")
+    assert blocked(decision("patch", mode="patch", patch=v4a("*** Delete File: .hermes/skills/link.md")))
+
+
+def test_a_configured_skill_directory_is_blocked_too(home):
+    (home / "config.yaml").write_text(f"skills:\n  create_dir: {home.parent / 'shared-skills'}\n", encoding="utf-8")
+    assert blocked(decision("write_file", path="shared-skills/x/SKILL.md", content="x"))
+
+
+def test_other_paths_and_tools_are_left_alone(home):
+    skill = str(home / "skills" / "x" / "SKILL.md")
+    assert decision("write_file", path="report.md", content=skill) is None
+    assert decision("write_file", path="skills/report.md", content="x") is None
+    assert decision("patch", mode="patch", patch=v4a("*** Add File: notes.md", f"+*** Add File: {skill}")) is None
+    assert decision("read_file", path=skill) is None
+    assert decision("write_file") is None
+
+
+def test_hermes_refuses_the_write_and_reports_the_reason(home, fake_db, monkeypatch):
+    """Through Hermes' own dispatcher, with the plugin's hooks registered on its plugin manager."""
+    import model_tools
+    from hermes_cli import plugins
+
+    guard, hooks = plugin_module("learning_guard"), plugins.get_plugin_manager()._hooks
+    monkeypatch.setitem(hooks, "pre_tool_call", [guard.pre_tool_call])
+    monkeypatch.setitem(hooks, "transform_tool_result", [guard.transform_tool_result])
+    target = home / "skills" / "x" / "SKILL.md"
+    out = model_tools.handle_function_call("write_file", {"path": str(target), "content": "x"}, task_id="t1")
+    assert guard.BLOCKED in json.loads(out)["error"] and not target.exists()
+
+    (home / "config.yaml").write_text("skills:\n  write_approval: true\n", encoding="utf-8")
+    content = "---\nname: x\ndescription: A test skill.\n---\n\nSteps.\n"
+    out = json.loads(model_tools.handle_function_call(
+        "skill_manage", {"action": "create", "name": "x", "content": content}, task_id="t1"))
+    assert out["staged"] is True and out["message"] == guard.STAGED and not target.exists()
+
+
+def test_only_staged_results_are_reworded():
+    def reword(tool, result):
+        return plugin_module("learning_guard").transform_tool_result(tool_name=tool, result=result)
+
+    staged = json.dumps({"success": True, "staged": True, "pending_id": "0a1b2c3d", "message": "/skills pending"})
+    for tool in ("skill_manage", "memory"):
+        out = json.loads(reword(tool, staged))
+        assert out["pending_id"] == "0a1b2c3d" and "학습 승인" in out["message"] and "/skills" not in out["message"]
+    assert reword("terminal", staged) is None
+    for result in (json.dumps({"success": True, "message": "saved"}), "not json", "[]"):
+        assert reword("skill_manage", result) is None
diff --git a/yield_addons/tests/test_memory_delegation_on.py b/yield_addons/tests/test_memory_delegation_on.py
index e4da5d27df..bf570a4825 100644
--- a/yield_addons/tests/test_memory_delegation_on.py
+++ b/yield_addons/tests/test_memory_delegation_on.py
@@ -35,7 +35,7 @@ def _existing_home(proxy, toolsets):
     home.mkdir(parents=True)
     # The other switches are already set, so only the toolset lists can cause a rewrite.
     settings = {"model": {"default": "kept/model"}, "platform_toolsets": toolsets,
-                "auxiliary": {"background_review": {"enabled": False}}, "curator": {"enabled": False},
+                "skills": {"write_approval": True}, "curator": {"enabled": False},
                 "onboarding": {"first_contact": "off"}, "terminal": {"env_passthrough": ["MPLBACKEND"]}}
     (home / "config.yaml").write_text(yaml.safe_dump(settings, sort_keys=False), encoding="utf-8")
     return home
diff --git a/yield_addons/tests/test_router.py b/yield_addons/tests/test_router.py
index 9f33bb9315..790b536524 100644
--- a/yield_addons/tests/test_router.py
+++ b/yield_addons/tests/test_router.py
@@ -455,7 +455,10 @@ def test_restart_keeps_what_an_employee_chose_in_settings(tmp_path):
     for _ in range(2):
         proxy._prepare_home("T9000001")
         settings = yaml.safe_load(config.read_text(encoding="utf-8"))
-        assert {key: settings[key] for key in chosen} == chosen
+        kept = {key: settings[key] for key in chosen}
+        # Adopting the learning policy adds its own keys beside the employee's memory switches.
+        kept["memory"] = {key: settings["memory"][key] for key in chosen["memory"]}
+        assert kept == chosen
         assert all(path.read_text(encoding="utf-8") == text for path, text in texts.items())
     assert config.read_bytes() != before
 
diff --git a/yield_addons/tests/test_yield_plugin.py b/yield_addons/tests/test_yield_plugin.py
index b35db72d39..721fab6f45 100644
--- a/yield_addons/tests/test_yield_plugin.py
+++ b/yield_addons/tests/test_yield_plugin.py
@@ -56,6 +56,7 @@ def test_register_uses_original_plugin_surface(registered):
     # Hermes caps each system-prompt section at 4,000 chars and all sections at 8,000.
     assert all(len(text) <= 4000 for text in registered.sections.values())
     assert sum(map(len, registered.sections.values())) <= 8000
+    assert "skill_manage로만 제안한다" in registered.sections["yield.behavior"]
 
 
 def test_turn_context_stays_under_hook_spill_limit(registered):
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/Settings.css b/yield_addons/yagent_frontend/harness_console/src/web/Settings.css
index f6249ab02f..19e5025d52 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/Settings.css
+++ b/yield_addons/yagent_frontend/harness_console/src/web/Settings.css
@@ -14,7 +14,7 @@
 .settings-dialog > footer { display:flex; flex:none; justify-content:flex-end; padding:14px 28px; border-top:1px solid #e6e6e6; }
 .settings-body { display:flex; flex:1; min-height:0; }
 .settings-body > nav { display:flex; flex:none; flex-direction:column; gap:2px; width:168px; padding:16px 12px; overflow:auto; border-right:1px solid #e6e6e6; }
-.settings-body > nav button { flex:none; padding:7px 12px; border-radius:8px; text-align:left; color:#52525b; }
+.settings-body > nav button { display:flex; flex:none; align-items:center; gap:8px; padding:7px 12px; border-radius:8px; text-align:left; color:#52525b; }
 .settings-body > nav button:hover { background:#f4f4f5; }
 .settings-body > nav button[aria-current] { background:#ececee; color:#18181b; font-weight:620; }
 .settings-pane { flex:1; min-width:0; padding:8px 28px 24px; overflow:auto; }
@@ -78,6 +78,17 @@
 .settings-memory-editor { padding:0 14px 12px; }
 .settings-memory-editor textarea { margin-top:0; }
 .settings-memories li > .settings-hint, .settings-memories li > .settings-error { margin:0; padding:0 14px 10px; }
+.settings-count { min-width:18px; margin-left:auto; padding:0 6px; border-radius:999px; background:#18181b; color:#fff; font-size:11px; font-weight:600; line-height:18px; text-align:center; }
+.settings-pending { margin:12px 0 0; padding:0; border:1px solid #e6e6e6; border-radius:10px; list-style:none; }
+.settings-pending li { padding:12px 14px; }
+.settings-pending li + li { border-top:1px solid #ededee; }
+.settings-pending-head { display:flex; flex-wrap:wrap; align-items:center; gap:4px 8px; }
+.settings-pending-head strong { font-weight:620; overflow-wrap:anywhere; }
+.settings-pending-head time { margin-left:auto; color:#71717a; font-size:var(--yagent-font-caption); }
+.settings-chip { padding:1px 8px; border:1px solid #d4d4d8; border-radius:999px; color:#3f3f46; font-size:11px; white-space:nowrap; }
+.settings-pending .settings-hint { overflow-wrap:anywhere; }
+.settings-pending-toggle { margin-top:4px; color:#3f3f46; font-size:var(--yagent-font-caption); text-decoration:underline; }
+.settings-pending-preview { max-height:220px; margin:8px 0 0; padding:10px 12px; overflow:auto; border:1px solid #e6e6e6; border-radius:8px; background:#fafafa; font-size:12px; line-height:1.5; white-space:pre-wrap; overflow-wrap:anywhere; }
 @media (max-width:620px) {
  .settings-body { flex-direction:column; }
  .settings-body > nav { flex-direction:row; width:auto; padding:8px 12px; border-right:0; border-bottom:1px solid #e6e6e6; }
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/Settings.test.tsx b/yield_addons/yagent_frontend/harness_console/src/web/Settings.test.tsx
index ab4103a4a8..dd902e8b1d 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/Settings.test.tsx
+++ b/yield_addons/yagent_frontend/harness_console/src/web/Settings.test.tsx
@@ -11,20 +11,30 @@ import { $galleryMode, setGalleryMode } from './gallery-state'
 import { mapResult, png, renderGallery, stubGalleryDom } from './gallery-test-utils'
 import { SettingsMenu } from './Settings'
 import { useReasoningVisibility } from './settings-api'
-import { mergeConfig, readPersonal, stripBlock, writePersonal } from './settings-model'
+import { mergeConfig, readPersonal, stripBlock, writePersonal, type LearningItem } from './settings-model'
 
 const GLM = { provider: 'openrouter', model: 'glm' }, KIMI = { provider: 'openrouter', model: 'kimi', label: 'Kimi' }
 const QWEN = { provider: 'openrouter', model: 'qwen' }, OUTSIDE = { provider: 'custom', model: 'local' }
 
+const PENDING = '/api/plugins/yield/learning/pending'
+const staged = (change: Partial<LearningItem> = {}): LearningItem => ({
+  id: 'aaaaaaaa', subsystem: 'skills', action: 'create', target: 'test-skill', origin: 'background_review',
+  created_at: 1_800_000_000, summary: 'test summary', preview: 'test preview', preview_truncated: false, ...change,
+})
+
 function fakeServer() {
   return {
     config: {
       display: { show_reasoning: true, personality: '' }, memory: { memory_enabled: true, user_profile_enabled: true },
       compression: { enabled: true }, approvals: { mode: 'smart' as unknown }, delegation: { max_concurrent_children: 3 },
+      skills: { write_approval: true }, auxiliary: { background_review: { enabled: true } },
     } as Record<string, Record<string, unknown>>,
     models: { current: GLM, fallbacks: [] as { provider: string; model: string }[], choices: [GLM] as { provider: string; model: string }[] },
     soul: { content: 'You are Hermes.\n', exists: true },
     memories: [['memory', 'LOT은 4SA로 시작'], ['profile', '수율 담당']] as [string, string][],
+    pending: [] as LearningItem[],
+    /** Status of the next learning list or decision, when it is not to succeed. */
+    learningFailure: null as number | null,
     /** Holds every write until it settles, then refuses it. */
     refusal: null as Promise<void> | null,
   }
@@ -58,6 +68,12 @@ function setup(change: (server: ReturnType<typeof fakeServer>) => void = () => {
       if (method === 'PUT') server.soul.content = body.content
       return Response.json(server.soul)
     }
+    if (path.startsWith(PENDING)) {
+      if (server.learningFailure) return Response.json({ detail: 'refused' }, { status: server.learningFailure })
+      const id = path.slice(PENDING.length).split('/')[2]
+      if (id) server.pending = server.pending.filter(item => item.id !== id)
+      return Response.json(id ? {} : { gates: { skills: server.config.skills.write_approval, memory: false }, items: server.pending })
+    }
     if (path === '/api/learning/graph') return Response.json({ nodes: [{ id: 'yield-maps', label: 'yield-maps', kind: 'skill' }, ...nodes()] })
     if (path === '/api/learning/node') {
       const index = nodes().findIndex(node => node.id === (body?.id ?? url.searchParams.get('id')))
@@ -82,7 +98,7 @@ function setup(change: (server: ReturnType<typeof fakeServer>) => void = () => {
   render(wrap(<App/>))
   return { server, writes, request, fetcher }
 }
-const trigger = () => screen.getByRole('button', { name: '설정', hidden: true })
+const trigger = () => screen.getByRole('button', { name: /^설정(\s*승인 대기 \d+건)?$/, hidden: true })
 async function open(category?: string) {
   fireEvent.click(trigger())
   const dialog = await screen.findByRole('dialog', { name: '설정' })
@@ -261,3 +277,106 @@ it('says how to add a memory when there is none', async () => {
   await open('기억')
   expect(await screen.findByText(/저장된 기억이 없어요/)).toBeTruthy()
 })
+
+it('counts what waits for approval on the sidebar button and opens there', async () => {
+  setup(server => { server.pending = [staged(), staged({ id: 'bbbbbbbb', target: 'other-skill' })] })
+  expect(await within(trigger()).findByLabelText('승인 대기 2건')).toBeTruthy()
+  await open()
+  expect(screen.getByRole('region', { name: '학습 승인' })).toBeTruthy()
+  expect(await screen.findAllByRole('listitem')).toHaveLength(2)
+  expect(within(screen.getByRole('navigation')).getByLabelText('승인 대기 2건').textContent).toBe('2')
+})
+it('shows no count and opens on 화면 when nothing waits', async () => {
+  const { fetcher } = setup()
+  await waitFor(() => expect(fetcher.mock.calls.some(([url]) => url === PENDING)).toBe(true))
+  await open()
+  expect(screen.getByRole('region', { name: '화면' })).toBeTruthy()
+  expect(screen.queryByLabelText(/승인 대기 \d+건/)).toBeNull()
+  fireEvent.click(button('학습 승인'))
+  expect(await screen.findByText('승인을 기다리는 학습 내용이 없어요.')).toBeTruthy()
+})
+const openPending = async (...items: LearningItem[]) => {
+  const page = setup(server => { server.pending = items })
+  await within(trigger()).findByLabelText(/승인 대기/)
+  await open()
+  await screen.findByRole('listitem')
+  return page
+}
+it('shows what a proposal is, and its content on request', async () => {
+  await openPending(staged({ subsystem: 'memory', action: 'add', target: 'user', origin: 'foreground', preview: '+ line', preview_truncated: true }))
+  const item = screen.getByRole('listitem')
+  for (const text of ['기억', '추가', '내 정보', '대화 중 요청', 'test summary']) expect(within(item).getByText(text)).toBeTruthy()
+  expect(item.querySelector('time')!.dateTime).toBe(new Date(1_800_000_000_000).toISOString())
+  expect(within(item).queryByText('+ line')).toBeNull()
+  fireEvent.click(button('내용 보기'))
+  expect(within(item).getByText('+ line')).toBeTruthy()
+  expect(within(item).getByText(/앞부분만 보여 줘요/)).toBeTruthy()
+  fireEvent.click(button('내용 접기'))
+  expect(within(item).queryByText('+ line')).toBeNull()
+})
+it('approves a proposal once and drops it from the list', async () => {
+  const { writes, fetcher } = await openPending(staged())
+  const answer = fetcher.getMockImplementation()!
+  let release = () => {}
+  const held = new Promise<void>(resolve => { release = resolve })
+  fetcher.mockImplementation(async (input, init) => { if (init?.method === 'POST') await held; return answer(input, init) })
+  fireEvent.click(button('승인'))
+  expect((await screen.findByRole<HTMLButtonElement>('button', { name: '승인 중…' })).disabled).toBe(true)
+  expect(button('거절').disabled).toBe(true)
+  release()
+  expect(await screen.findByText('승인을 기다리는 학습 내용이 없어요.')).toBeTruthy()
+  expect(writes).toEqual([{ method: 'POST', path: `${PENDING}/skills/aaaaaaaa/approve`, body: undefined }])
+  expect(screen.queryByLabelText(/승인 대기 \d+건/)).toBeNull()
+})
+it('asks before it rejects a proposal or approves a deletion', async () => {
+  const { writes } = await openPending(staged({ action: 'delete' }))
+  for (const [name, group] of [['거절', '거절 확인'], ['승인', '승인 확인']]) {
+    fireEvent.click(button(name))
+    expect(screen.getByRole('group', { name: group })).toBeTruthy()
+    fireEvent.click(button('취소'))
+  }
+  expect(writes).toEqual([])
+  fireEvent.click(button('거절'))
+  fireEvent.click(button('거절'))
+  await waitFor(() => expect(writes).toEqual([{ method: 'POST', path: `${PENDING}/skills/aaaaaaaa/reject`, body: undefined }]))
+})
+it('approves a deletion after the question', async () => {
+  const { writes } = await openPending(staged({ action: 'delete' }))
+  fireEvent.click(button('승인'))
+  fireEvent.click(button('승인'))
+  await waitFor(() => expect(writes.map(write => write.path)).toEqual([`${PENDING}/skills/aaaaaaaa/approve`]))
+})
+it('keeps a proposal whose approval failed and says so', async () => {
+  const { server } = await openPending(staged())
+  server.learningFailure = 409
+  fireEvent.click(button('승인'))
+  expect((await screen.findByRole('alert')).textContent).toContain('그 사이 스킬이 바뀌었을 수 있어요')
+  expect(screen.getByRole('listitem')).toBeTruthy()
+  await waitFor(() => expect(button('승인').disabled).toBe(false))
+})
+it('offers a retry when the learning list does not load', async () => {
+  const { server } = setup(server => { server.learningFailure = 500 })
+  await open('학습 승인')
+  const retry = await screen.findByRole('button', { name: '다시 시도' })
+  server.learningFailure = null
+  fireEvent.click(retry)
+  expect(await screen.findByText('승인을 기다리는 학습 내용이 없어요.')).toBeTruthy()
+})
+it('warns while skill approval is off and turns it on again', async () => {
+  const { writes } = setup(({ config }) => { config.skills.write_approval = false })
+  await open('학습 승인')
+  expect(await screen.findByText(/스킬 승인이 꺼져 있어요/)).toBeTruthy()
+  fireEvent.click(button('다시 켜기'))
+  await waitFor(() => expect(screen.queryByText(/스킬 승인이 꺼져 있어요/)).toBeNull())
+  expect(writes).toEqual([{ method: 'PUT', path: '/api/config', body: { config: { skills: { write_approval: true } } } }])
+})
+it('turns the automatic proposals off', async () => {
+  const { writes } = setup()
+  await open('학습 승인')
+  const proposals = await toggle('자동 학습 제안')
+  expect(isOn(proposals)).toBe(true)
+  fireEvent.click(proposals)
+  await waitFor(() => expect(writes).toEqual([
+    { method: 'PUT', path: '/api/config', body: { config: { auxiliary: { background_review: { enabled: false } } } } }]))
+  expect(isOn(proposals)).toBe(false)
+})
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/Settings.tsx b/yield_addons/yagent_frontend/harness_console/src/web/Settings.tsx
index 3ad3decfd7..ff6697788b 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/Settings.tsx
+++ b/yield_addons/yagent_frontend/harness_console/src/web/Settings.tsx
@@ -6,13 +6,14 @@ import type { HermesGateway } from '@/api/client'
 import { localShowReasoning } from '@/store/reasoning-disclosure'
 import { $galleryMode, setGalleryMode } from './gallery-state'
 import {
-  canEditSoul, reasoningChange, useMemories, useMemoryChange, useMemoryText, useModels, useModelSave, usePersonalSave,
-  useSettingSave, useSettingsConfig, useSoul, type SettingsConfig,
+  canEditSoul, reasoningChange, useLearningDecision, useLearningPending, useMemories, useMemoryChange, useMemoryText,
+  useModels, useModelSave, usePersonalSave, useSettingSave, useSettingsConfig, useSoul, type SettingsConfig,
 } from './settings-api'
 import { Choices, DrawerPreview, InlinePreview, LoadState, SettingsItem, ToggleItem } from './settings-controls'
 import {
-  approvalMode, clampDelegation, DELEGATION_CHOICES, isOn, modelKey, PERSONAL_LIMIT, personalityChoices, readPersonal,
-  type ApprovalChoice, type ConfigPatch, type MemoryCard, type ModelRef, type ModelSettings,
+  approvalMode, clampDelegation, DELEGATION_CHOICES, isOn, learningActionLabel, learningOriginLabel, learningSubsystems,
+  learningTargetLabel, modelKey, PERSONAL_LIMIT, personalityChoices, readPersonal,
+  type ApprovalChoice, type ConfigPatch, type LearningItem, type MemoryCard, type ModelRef, type ModelSettings,
 } from './settings-model'
 import './Settings.css'
 
@@ -193,6 +194,79 @@ function MemoryEditor({ fetcher, id, busy, onSubmit }: { fetcher: typeof fetch;
   </div>
 }
 
+function LearningPane({ fetcher }: PaneProps) {
+  const pending = useLearningPending(fetcher)
+  return <>
+    <WithConfig fetcher={fetcher}>{({ auxiliary }) =>
+      <ConfigToggle fetcher={fetcher} title="자동 학습 제안" value={auxiliary?.background_review?.enabled}
+        patch={on => ({ auxiliary: { background_review: { enabled: on } } })}
+        description="대화가 끝난 뒤 다음에 쓸 만한 분석 절차를 찾아 스킬로 제안해요. 승인하기 전에는 저장되지 않아요."/>}</WithConfig>
+    {pending.data?.gates.skills === false && <GateOffWarning fetcher={fetcher} onSaved={() => void pending.refetch()}/>}
+    <SettingsItem title="승인 대기" timing="next-chat" description="승인한 내용만 저장되고, 새 대화부터 쓰여요.">
+      {!pending.data ? <LoadState query={pending}/>
+        : !pending.data.items.length ? <p className="settings-hint">승인을 기다리는 학습 내용이 없어요.</p>
+        : <ul className="settings-pending">{pending.data.items.map(item => <PendingItem key={item.id} fetcher={fetcher} item={item}/>)}</ul>}
+    </SettingsItem>
+  </>
+}
+
+function GateOffWarning({ fetcher, onSaved }: { fetcher: typeof fetch; onSaved: () => void }) {
+  const save = useSettingSave(fetcher)
+  return <SettingsItem title="스킬 승인" timing="next-chat" error={save.error}>
+    <p className="settings-warning">스킬 승인이 꺼져 있어요. 지금은 스킬이 승인 없이 바로 저장돼요.</p>
+    <div className="settings-actions">
+      <button type="button" className="settings-primary" disabled={save.isPending}
+        onClick={() => save.mutate({ patch: { skills: { write_approval: true } } }, { onSuccess: onSaved })}>다시 켜기</button>
+    </div>
+  </SettingsItem>
+}
+
+const pendingTime = new Intl.DateTimeFormat('ko-KR', { dateStyle: 'short', timeStyle: 'short' })
+type Decision = 'approve' | 'reject'
+const confirmTexts: Record<Decision, string> = {
+  approve: '승인하면 이 스킬이 삭제돼요. 되돌릴 수 없어요', reject: '이 제안을 버릴까요? 되돌릴 수 없어요',
+}
+const decisionErrors: Record<Decision, string> = {
+  approve: '저장하지 못했어요. 그 사이 스킬이 바뀌었을 수 있어요. 거절한 뒤 다시 요청해 주세요.',
+  reject: '거절하지 못했어요. 잠시 후 다시 시도해 주세요.',
+}
+
+function PendingItem({ fetcher, item }: { fetcher: typeof fetch; item: LearningItem }) {
+  const { mutate, isPending, isError, variables } = useLearningDecision(fetcher)
+  const [showing, setShowing] = useState(false)
+  const [confirming, setConfirming] = useState<Decision | null>(null)
+  const created = new Date(item.created_at * 1000)
+  const decide = (decision: Decision) => { setConfirming(null); mutate({ item, decision }) }
+  const busy = isPending ? variables.decision : null
+  const buttons: Record<Decision, ReactNode> = {
+    approve: <button type="button" className="settings-primary" disabled={isPending}
+      onClick={() => confirming || item.action !== 'delete' ? decide('approve') : setConfirming('approve')}>{busy === 'approve' ? '승인 중…' : '승인'}</button>,
+    reject: <button type="button" className="settings-secondary" disabled={isPending}
+      onClick={() => confirming ? decide('reject') : setConfirming('reject')}>{busy === 'reject' ? '거절 중…' : '거절'}</button>,
+  }
+  return <li>
+    <div className="settings-pending-head">
+      <span className="settings-chip">{learningSubsystems[item.subsystem]}</span>
+      <span>{learningActionLabel(item.subsystem, item.action)}</span>
+      <strong>{learningTargetLabel(item)}</strong>
+      <span className="settings-chip">{learningOriginLabel(item.origin)}</span>
+      <time dateTime={created.toISOString()}>{pendingTime.format(created)}</time>
+    </div>
+    <p className="settings-hint">{item.summary}</p>
+    <button type="button" className="settings-pending-toggle" aria-expanded={showing} onClick={() => setShowing(!showing)}>{showing ? '내용 접기' : '내용 보기'}</button>
+    {showing && <>
+      <pre className="settings-pending-preview" tabIndex={0} aria-label="제안 내용">{item.preview}</pre>
+      {item.preview_truncated && <p className="settings-hint">내용이 길어 앞부분만 보여 줘요.</p>}
+    </>}
+    {isError && <p role="alert" className="settings-error">{decisionErrors[variables.decision]}</p>}
+    {confirming ? <div className="settings-actions" role="group" aria-label={confirming === 'approve' ? '승인 확인' : '거절 확인'}>
+      <span>{confirmTexts[confirming]}</span>
+      <button type="button" className="settings-secondary" onClick={() => setConfirming(null)}>취소</button>
+      {buttons[confirming]}
+    </div> : <div className="settings-actions">{buttons.reject}{buttons.approve}</div>}
+  </li>
+}
+
 function ChatPane({ fetcher }: PaneProps) {
   return <WithConfig fetcher={fetcher}>{({ compression, delegation }) => <>
     <ConfigToggle fetcher={fetcher} title="긴 대화 요약" value={compression?.enabled} patch={on => ({ compression: { enabled: on } })}
@@ -237,25 +311,30 @@ const categories = [
   { id: 'model', title: '모델', Pane: ModelPane },
   { id: 'tone', title: '말투와 지침', Pane: TonePane },
   { id: 'memory', title: '기억', Pane: MemoryPane },
+  { id: 'learning', title: '학습 승인', Pane: LearningPane },
   { id: 'chat', title: '대화', Pane: ChatPane },
   { id: 'safety', title: '안전', Pane: SafetyPane },
 ] as const
 type Category = typeof categories[number]['id']
 
+const PendingCount = ({ count }: { count: number }) =>
+  count > 0 && <span className="settings-count" role="img" aria-label={`승인 대기 ${count}건`}>{count}</span>
+
 /** The sidebar's 설정 button and its dialog. The chat stays mounted behind it. */
 export function SettingsMenu({ container, ...source }: Pick<PaneProps, 'fetcher' | 'gateway' | 'sessionId'> & { container: RefObject<HTMLElement | null> }) {
   const [category, setCategory] = useState<Category>('view')
   const [draft, setDraft] = useState<string | null>(null)
+  const pendingCount = useLearningPending(source.fetcher).data?.items.length ?? 0
   const { title, Pane } = categories.find(({ id }) => id === category)!
-  return <Dialog.Root onOpenChange={open => { if (open) setCategory('view') }}>
-    <Dialog.Trigger className="web-sidebar-action"><Settings className="web-sidebar-action-icon" size={18} aria-hidden="true"/><span>설정</span></Dialog.Trigger>
+  return <Dialog.Root onOpenChange={open => { if (open) setCategory(pendingCount ? 'learning' : 'view') }}>
+    <Dialog.Trigger className="web-sidebar-action"><Settings className="web-sidebar-action-icon" size={18} aria-hidden="true"/><span>설정</span><PendingCount count={pendingCount}/></Dialog.Trigger>
     <Dialog.Portal container={container.current}>
       <Dialog.Overlay className="settings-overlay"/>
       <Dialog.Content className="settings-dialog" aria-describedby={undefined}>
         <header><Dialog.Title>설정</Dialog.Title><Dialog.Close className="settings-close" aria-label="설정 닫기"><X size={18} strokeWidth={1.8}/></Dialog.Close></header>
         <div className="settings-body">
           <nav aria-label="설정 분류">{categories.map(({ id, title }) =>
-            <button type="button" key={id} aria-current={id === category || undefined} onClick={() => setCategory(id)}>{title}</button>)}</nav>
+            <button type="button" key={id} aria-current={id === category || undefined} onClick={() => setCategory(id)}>{title}{id === 'learning' && <PendingCount count={pendingCount}/>}</button>)}</nav>
           <div className="settings-pane" key={category} role="region" aria-label={title}><Pane {...source} draft={draft} setDraft={setDraft}/></div>
         </div>
         <footer><Dialog.Close className="settings-secondary">닫기</Dialog.Close></footer>
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/settings-api.ts b/yield_addons/yagent_frontend/harness_console/src/web/settings-api.ts
index 55f4363f9c..bb61d71431 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/settings-api.ts
+++ b/yield_addons/yagent_frontend/harness_console/src/web/settings-api.ts
@@ -5,9 +5,10 @@ import { localShowReasoning, setShowReasoningFromConfig } from '@/store/reasonin
 import { $gatewayState } from '@/store/session'
 import type { HermesConfig } from '@/types/hermes'
 import {
-  mergeConfig, writePersonal, type ConfigPatch, type MemoryCard, type ModelRef, type ModelSettings,
+  mergeConfig, writePersonal, type ConfigPatch, type LearningItem, type LearningPending, type MemoryCard, type ModelRef,
+  type ModelSettings,
 } from './settings-model'
-import { requestJson } from './yield-api'
+import { requestJson, YIELD_API } from './yield-api'
 
 export interface SettingsConfig {
   display?: HermesConfig['display']
@@ -15,6 +16,7 @@ export interface SettingsConfig {
   compression?: { enabled?: unknown }
   approvals?: { mode?: unknown }
   delegation?: { max_concurrent_children?: unknown }
+  auxiliary?: { background_review?: { enabled?: unknown } }
 }
 const settingsKey = (name: string) => ['y-agent', 'settings', name] as const
 const configKey = settingsKey('config')
@@ -135,3 +137,24 @@ export function useMemoryChange(fetcher: typeof fetch) {
     onSettled: () => client.invalidateQueries({ queryKey: settingsKey('memories') }),
   })
 }
+
+const PENDING = `${YIELD_API}/learning/pending`
+/** Polled: the review that proposes a skill finishes after its answer was delivered. */
+export function useLearningPending(fetcher: typeof fetch) {
+  return useQuery({ queryKey: settingsKey('learning'), refetchInterval: 30_000,
+    queryFn: async ({ signal }) => {
+      const pending = await requestJson<Partial<LearningPending>>(fetcher, PENDING, 'GET', undefined, signal)
+      // The sidebar reads this on every screen, so an unexpected answer must be a failed load, not a crash.
+      if (!pending.gates || !Array.isArray(pending.items)) throw new Error('Unexpected learning list')
+      return pending as LearningPending
+    } })
+}
+/** Pending until the list is read again, so a decided item cannot be decided twice. */
+export function useLearningDecision(fetcher: typeof fetch) {
+  const client = useQueryClient()
+  return useMutation({
+    mutationFn: ({ item, decision }: { item: LearningItem; decision: 'approve' | 'reject' }) =>
+      requestJson(fetcher, `${PENDING}/${item.subsystem}/${item.id}/${decision}`, 'POST'),
+    onSettled: () => client.invalidateQueries({ queryKey: settingsKey('learning') }),
+  })
+}
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/settings-model.test.ts b/yield_addons/yagent_frontend/harness_console/src/web/settings-model.test.ts
index fbf4e881b6..5a96a1e152 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/settings-model.test.ts
+++ b/yield_addons/yagent_frontend/harness_console/src/web/settings-model.test.ts
@@ -1,6 +1,7 @@
 import { expect, it } from 'vitest'
 import {
-  approvalMode, clampDelegation, mergeConfig, PERSONAL_LIMIT, personalityChoices, readPersonal, stripBlock, writePersonal,
+  approvalMode, clampDelegation, learningActionLabel, learningOriginLabel, learningTargetLabel, mergeConfig, PERSONAL_LIMIT, personalityChoices, readPersonal, stripBlock,
+  writePersonal,
 } from './settings-model'
 
 const START = '<!-- yagent:personal:start -->', END = '<!-- yagent:personal:end -->'
@@ -58,3 +59,14 @@ it('merges a patch without touching its siblings, and replaces lists', () => {
     .toEqual({ display: { personality: 'concise', show_reasoning: false }, list: [3] })
   expect(config.display.show_reasoning).toBe(true)
 })
+it('names every staged action, and shows an unknown one as it is', () => {
+  expect(['create', 'edit', 'patch', 'delete', 'write_file', 'remove_file', 'batch', 'rename'].map(action => learningActionLabel('skills', action)))
+    .toEqual(['생성', '전체 수정', '부분 수정', '삭제', '파일 추가·수정', '파일 삭제', '여러 변경', 'rename'])
+  expect(['add', 'patch', 'replace', 'remove', 'batch', 'merge'].map(action => learningActionLabel('memory', action)))
+    .toEqual(['추가', '수정', '교체', '삭제', '여러 변경', 'merge'])
+  expect(['background_review', 'foreground', 'cron'].map(learningOriginLabel)).toEqual(['자동 제안', '대화 중 요청', 'cron'])
+})
+it('names the memory stores but not a skill that is called like one', () => {
+  expect(['memory', 'user', 'other'].map(target => learningTargetLabel({ subsystem: 'memory', target }))).toEqual(['업무 기억', '내 정보', 'other'])
+  expect(learningTargetLabel({ subsystem: 'skills', target: 'memory' })).toBe('memory')
+})
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/settings-model.ts b/yield_addons/yagent_frontend/harness_console/src/web/settings-model.ts
index 9b254182b8..e03ec9e111 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/settings-model.ts
+++ b/yield_addons/yagent_frontend/harness_console/src/web/settings-model.ts
@@ -90,6 +90,33 @@ export function approvalMode(stored: unknown): ApprovalChoice | 'off' {
 export const DELEGATION_CHOICES = [1, 2, 3, 4, 5]
 export const clampDelegation = (count: number) => Math.min(5, Math.max(1, Math.round(count)))
 
+/* 학습 승인: skill and memory writes Hermes staged until the employee decides. */
+
+export type LearningSubsystem = 'skills' | 'memory'
+export interface LearningItem {
+  id: string; subsystem: LearningSubsystem; action: string; target: string; origin: string
+  /** Seconds since 1970. */
+  created_at: number
+  summary: string; preview: string; preview_truncated: boolean
+}
+export interface LearningPending { gates: Record<LearningSubsystem, boolean>; items: LearningItem[] }
+
+export const learningSubsystems: Record<LearningSubsystem, string> = { skills: '스킬', memory: '기억' }
+const learningActions: Record<LearningSubsystem, Record<string, string>> = {
+  skills: {
+    create: '생성', edit: '전체 수정', patch: '부분 수정', delete: '삭제', write_file: '파일 추가·수정', remove_file: '파일 삭제', batch: '여러 변경',
+  },
+  memory: { add: '추가', patch: '수정', replace: '교체', remove: '삭제', batch: '여러 변경' },
+}
+const learningOrigins: Record<string, string> = { background_review: '자동 제안', foreground: '대화 중 요청' }
+const memoryTargets: Record<string, string> = { memory: '업무 기억', user: '내 정보' }
+
+/** A value the menu does not know is shown as it is, not as a guess. */
+export const learningActionLabel = (subsystem: LearningSubsystem, action: string) => learningActions[subsystem][action] ?? action
+export const learningOriginLabel = (origin: string) => learningOrigins[origin] ?? origin
+export const learningTargetLabel = ({ subsystem, target }: Pick<LearningItem, 'subsystem' | 'target'>) =>
+  subsystem === 'memory' ? memoryTargets[target] ?? target : target
+
 /* config.yaml values */
 
 export type ConfigPatch = { [key: string]: unknown }
----- 차이 끝 -----

할 일:
1. 읽기만: 수정 14개와 삭제 1개가 원본 부모(bf3196b282, WK-S25 를 마친 내용)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. <클론 폴더>에 커밋이 없으면 위 차이의 '-' 줄과 앞뒤 줄이 사내 파일에 그대로 있는지로 비교합니다. 신규 4개와 같은 이름의 파일이 사내에 이미 있으면 덮어쓰지 말고 질문(WKQ)으로 올리고 멈추십시오.
   이어서 다음을 파일:줄과 함께 적으십시오.
   - 사내 엔진에 승인 기능이 있는지: tools/write_approval.py(list_pending, get_pending, discard_pending, write_approval_enabled, skill_pending_diff), tools/skill_manager_tool.py 의 apply_skill_pending, tools/memory_tool.py 의 apply_memory_pending 과 load_on_disk_store, tools/patch_parser.py 의 parse_v4a_patch, tools/file_tools_paths.py 의 _resolve_path_for_task 와 _resolve_entry_for_task, agent/skill_utils.py 의 get_skill_create_dir. 하나라도 없으면 엔진을 고치거나 자동 학습을 켜지 말고 질문(WKQ)으로 올리고 멈추십시오.
   - 사번 config.yaml 을 누가 만들고 고치는지(router.py 또는 게이트웨이. WK-S12 3번 기록 참고). 게이트웨이가 하면 위 "기존 사번 홈" 규칙이 게이트웨이에도 있어야 합니다. 특히 게이트웨이가 시작할 때마다 background_review 를 false 로 되돌리면 이 단계와 충돌합니다. 게이트웨이는 고치지 말고 파일:줄을 질문(WKQ)으로 올리십시오.
   - 브라우저의 /api/plugins/yield/learning/ 요청(GET, POST)이 그 사번의 dashboard 까지 가는지, POST 의 Origin 을 검사하는지. 원본에서는 router.py 가 합니다. 아니면 질문(WKQ)으로 올리십시오.
   질문의 답이 반영되기 전에는 배포하지 않습니다.
2. 적용: 부모와 같은 파일은 <클론 폴더>의 797d198ea0 버전 내용으로 바꾸고, 신규 4개는 그대로 복사하십시오. <클론 폴더>에 커밋이 없으면 위 차이를 옮깁니다. 부모와 다른 파일은 차이만 손으로 옮기고 사내 수정은 살리십시오. test_auto_learning_off.py 는 부모와 같을 때만 지우고, 다르면 질문(WKQ)으로 올리십시오. behavior.md 에 사내에서 더한 문장이 있어 4,000자를 넘으면 마음대로 줄이지 말고 줄일 후보를 질문(WKQ)으로 올리고 멈추십시오. UTF-8(BOM 없음)로 저장하고, 위 목록 밖 파일과 <사내 저장소>/src/(회사 게이트웨이)는 고치지 않습니다.
3. 남은 참조 확인(Select-String -SimpleMatch):
   - plugins/yield/__init__.py 에서 register_learning_guard(ctx) 가 register_code_images(ctx) 보다 앞에 있어야 합니다.
   - config.yaml.template 의 background_review 가 enabled: true, skills 가 write_approval: true, curator 가 enabled: false 여야 합니다.
   - router.py 에 "adopting", plugin_api.py 에 "/learning/pending" 이 있어야 합니다.
   - behavior.md 의 글자 수: & $PY -c "import pathlib,sys; print(len(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')))" "<HERMES 루트>/yield_addons/plugins/yield/instructions/behavior.md"   (원본 4000)
   - <사내 저장소>에서 git check-ignore 로 신규 4개가 무시되지 않는지 보십시오.
4. 백엔드 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_learning_api.py yield_addons/tests/test_learning_approval.py yield_addons/tests/test_learning_guard.py yield_addons/tests/test_memory_delegation_on.py yield_addons/tests/test_router.py yield_addons/tests/test_yield_plugin.py -q -p no:cacheprovider -rs   (원본 macOS 기준 98 passed, 2 skipped. 이 가운데 test_learning_ 세 파일이 32)
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 376 passed, 2 skipped. 사내에서는 WK-S25 뒤 대비 새 실패 0. 지운 파일의 테스트는 빼고 비교)
   test_learning_guard.py 에는 심볼릭 링크를 만드는 테스트가 있습니다. Windows 에서 링크 권한이 없어 실패하면 테스트를 고치지 말고 오류 분류를 적은 뒤 질문(WKQ)으로 올리십시오.
5. 화면 테스트와 빌드(harness_console 에서). WK-S23 6번과 같은 방법입니다.
   - npm 미러가 있으면: npm.cmd run test:protocol (원본 기준 6121 passed, 98 skipped. 사내에서는 WK-S25 뒤 대비 새 실패 0), 통과하면 npm.cmd run build (이 단계에 한해 허락).
   - 미러가 없으면: 반입본은 원본 커밋 797d198ea0 시점의 harness_console/dist 이고, 백업 폴더는 docs/porting/week/dist-backup-s26 입니다. 화면 소스에 사내 수정이 있으면 바꾸지 말고 질문(WKQ)으로 올리고 멈추십시오. vitest 는 "미실시(npm 미러 없음)"로 적습니다.
   - dist 확인: 새 dist/index.html 이 가리키는 /assets/ 파일이 모두 있고, assets 안 JS 에 "/learning/pending", CSS 에 "settings-pending" 이 있어야 합니다. dist 는 폴더 전체를 한 번에 바꿉니다.
6. 동작 확인(가능하면 로컬 라우터로. 라우터와 시험 사번 dashboard 를 새로 띄우고 브라우저를 새로 고친 뒤 합니다). 시험 사번(TEST0001, TEST0002)만 씁니다.
   - 기존 홈: 이미 홈이 있는 시험 사번의 config.yaml 에 위 정책 값이 들어갔는지 항목별 참/거짓으로만 적으십시오. 설정 전체는 출력하지 않습니다.
   - 대기: 새 대화에서 "테스트용 스킬 wk-s26-approve 를 만들어 저장해줘" 라고 합니다. 답변이 저장됐다고 하지 않고 "설정 > 학습 승인"을 안내하는지, 배지가 30초 안에 나오는지, 사번 홈의 skills 폴더에 아직 파일이 없는지.
   - 승인: 내용을 보고 승인하면 목록에서 사라지고 skills 폴더에 파일이 생기는지.
   - 거절: 다른 이름의 스킬 하나를 더 제안하게 하고 거절합니다. 목록에서 사라지고 파일이 생기지 않는지.
   - 격리: TEST0002 에 TEST0001 의 대기가 보이지 않는지.
   - 스위치: "자동 학습 제안"을 끄고 라우터를 다시 시작해도 꺼진 채인지. 확인 뒤 다시 켭니다.
   원본 확인 결과(2026-12-31): 대화에서 요청한 스킬 하나는 승인, 하나는 거절했고 두 번 모두 대기 목록이 비었습니다. 사번 격리와 다른 Origin 의 403 도 확인했습니다. 긴 분석 뒤 자동 제안이 실제로 나오는지는 원본에서 확인하지 못했습니다. 사내에서 보이면 적고, 안 보이면 "미검증"으로 적으십시오.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 함께 확인합니다.
7. WEEK_PROGRESS.md 에 결과(1번 같음/다름과 엔진·홈·요청 경로 확인, 고친 파일, 3번 참조와 글자 수, 테스트 passed/failed/skipped 수, dist 를 만든 방법, 6번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

재시작:
- 라우터와 사번 dashboard 를 모두 다시 시작해야 반영됩니다. 사번 홈의 설정은 그 사번 dashboard 가 시작될 때 바뀝니다. 재시작 없이 dist 만 바꾸면 "학습 승인"이 목록을 불러오지 못합니다. 끄는 방법과 옛 프로세스 확인은 WK-S24 의 "재시작"과 같습니다. 운영 재시작은 배포(WK-S8)에서 합니다.
- 백엔드와 dist 를 함께 배포합니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 엔진 파일 수정, 스킬 승인을 끈 채 자동 학습만 켜기, curator 켜기, 사번 홈 config.yaml 직접 수정, 실제 직원의 대기 항목을 승인·거절하기, 목록에 없는 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S27. 지침을 핵심과 스킬 3개로 분리 (원본 d871624135, 2026-12-31 추가)

```text
WK-S27 을 하십시오. 매 턴 들어가는 도메인 지식 문서 domain-notes.md 를 핵심만 남기고, 테이블 상세를 yield 스킬 3개로 옮기는 지침 변경입니다. 원본 커밋은 d871624135(부모 797d198ea0) 하나이고, 화면·dist 변경은 없습니다. WK-S26 까지 끝나 있어야 합니다. WK-S24, WK-S25 를 안 했으면 먼저 하십시오.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. 차이 전체가 아래에 있으므로 <클론 폴더>에 이 커밋이 없어도 진행할 수 있습니다.

이유:
- domain-notes.md 는 질문마다 붙고 지난 턴의 것도 대화 이력에 남습니다. 그래서 턴마다 약 1만 자가 쌓였습니다.
- 원본에서 domain-notes.md 는 9,391자에서 2,518자로, Current turn time 노트까지 합친 글은 9,993자에서 3,120자로 줄었습니다(앞뒤 공백을 뺀 글자 수).
- 스킬 본문은 모델이 필요할 때 skill_view 로 한 번 엽니다.

무엇이 어디로 갔나:
- 핵심(domain-notes.md, 매 턴): 출처와 적용 범위, 용어집(팹아웃 자재, 날짜 07시 기준), 데이터 단위, "수율"은 PT1H, 자재 선정은 검사별 독립, 동일시점 팹아웃, 아직 확인되지 않은 사항, 스킬 안내.
- yield:prb-yield-data: DF_WF_ALL_PRB_V2, DF_ALL_PARA_PRB, DF_GMS_YIELD_WEEKLY 의 뜻과 조회 규칙, 수율·bin·cummap 수치, 재검사 선택, 최근 N주/월/일, 기간·그룹 리포트.
- yield:wads-reports: DF_WADS_REPORT, DF_GOOD_BAD_WF.
- yield:lot-history-legend: LOT 이벤트 이력, DF_WF_LEGEND.
- 사실은 하나도 빼지 않았습니다. 옮기면서 가리키는 곳이 없어진 문구 두 곳("아래 cummap 구현", "위 미확인 사항")만 고쳤습니다.

바뀐 점(요지, 원본 기준):
- plugins/yield/__init__.py: _register_skills(ctx) 가 plugins/yield/skills/*/SKILL.md 를 모두 ctx.register_skill 로 등록합니다. description 은 frontmatter 에서 읽어 인자로 넘깁니다. 넘기지 않으면 Hermes 가 목록의 설명을 60자로 자릅니다.
- check_discovery.py: 보고에 plugin_skills 와 skills_index 를 더합니다.
- 테스트: test_turn_context_stays_under_hook_spill_limit(10,000자 상한)이 test_turn_context_stays_small(핵심 3,000자, 합친 글 3,700자)로 바뀝니다. WK-S24, WK-S25 의 10,000자 기준은 이 단계 뒤에는 쓰지 않습니다. 이 교체는 원본 커밋의 변경이므로 그대로 적용합니다.
- test_domain_notes_split.py 는 옮기기 전 문서(tests/fixtures/domain-notes.before.md)의 모든 문장이 정확히 한 곳에 있는지 봅니다. 나중에 업무 지식을 일부러 고치면 실패하므로, 그때 이 테스트와 fixture 를 함께 지웁니다. 이번 단계에서는 지우지 않습니다.
- 바뀌지 않는 것: behavior.md, 도구, router.py, 설정 템플릿, 원본 Hermes 엔진, dist.

바뀐 파일(git show --name-status --no-renames d871624135 로 확인. 10개: 수정 5, 신규 5):
- 수정 <HERMES 루트>/yield_addons/: check_discovery.py, plugins/yield/__init__.py, plugins/yield/instructions/domain-notes.md, tests/test_code_images.py, tests/test_yield_plugin.py
- 신규 스킬 폴더 3개 <HERMES 루트>/yield_addons/plugins/yield/skills/: prb-yield-data/SKILL.md, wads-reports/SKILL.md, lot-history-legend/SKILL.md
- 신규 테스트 2 tests/: test_domain_notes_split.py, fixtures/domain-notes.before.md

원본 차이(git show --no-renames d871624135 --format= -- yield_addons 의 출력 그대로. "차이 시작"과 "차이 끝" 줄은 차이가 아님):
----- 차이 시작 -----
diff --git a/yield_addons/check_discovery.py b/yield_addons/check_discovery.py
index 779aeaa3ca..fb42c889c2 100644
--- a/yield_addons/check_discovery.py
+++ b/yield_addons/check_discovery.py
@@ -8,6 +8,7 @@ import sys
 
 sys.path.insert(0, os.getcwd())
 
+from agent.prompt_builder import build_skills_system_prompt
 from hermes_cli.config import load_config
 from hermes_cli.plugins import discover_plugins, get_plugin_manager, render_system_prompt_sections
 from hermes_cli.tools_config import _get_platform_tools
@@ -19,6 +20,7 @@ discover_plugins()
 plugin = next((p for p in get_plugin_manager().list_plugins() if p["name"] == "yield"), None)
 toolsets = sorted(_get_platform_tools(load_config(), "cli"))
 model_tools = sorted(d["function"]["name"] for d in get_tool_definitions(enabled_toolsets=toolsets, quiet_mode=True))
+skills_prompt = build_skills_system_prompt(available_tools=set(model_tools), available_toolsets=set(toolsets))
 report = {
     "hermes_home": str(get_hermes_home()),
     "plugin": plugin,
@@ -26,5 +28,8 @@ report = {
     "cli_toolsets_include_yield": "yield" in toolsets,
     "yield_tools_sent_to_model": [name for name in model_tools if registry.get_toolset_for_tool(name) == "yield"],
     "system_prompt_sections": [s.id for s in render_system_prompt_sections({})],
+    "plugin_skills": [skill["name"] for skill in get_plugin_manager().list_plugin_skill_metadata()
+                      if skill["name"].startswith("yield:")],
+    "skills_index": [line.strip() for line in skills_prompt.splitlines() if line.strip().startswith("- yield:")],
 }
 print(json.dumps(report, ensure_ascii=False, indent=2))
diff --git a/yield_addons/plugins/yield/__init__.py b/yield_addons/plugins/yield/__init__.py
index 37d1a17841..77dad2cb38 100644
--- a/yield_addons/plugins/yield/__init__.py
+++ b/yield_addons/plugins/yield/__init__.py
@@ -1,8 +1,8 @@
 """Yield tools as an original Hermes user plugin.
 
 register(ctx) adds the Oracle yield tools to the ``yield`` toolset, the behaviour, files and
-background-run (run_tool.py) notes as system-prompt sections, and the domain notes + current plant time as per-turn ``pre_llm_call``
-context (the notes exceed the 4,000-character system-prompt section cap).
+background-run (run_tool.py) notes as system-prompt sections, and the core domain notes + current plant time as per-turn
+``pre_llm_call`` context. Table details are plugin skills (skills/*/SKILL.md) that the core notes name.
 """
 from __future__ import annotations
 
@@ -220,6 +220,15 @@ def _handler(plugin, name, args, **kwargs):
     return plugin.invoke(name, args, interrupt_tid=threading.get_ident(), **kwargs)
 
 
+def _register_skills(ctx):
+    """Without ``description=`` Hermes cuts the listed description to 60 characters."""
+    from agent.skill_utils import parse_frontmatter
+
+    for path in sorted((_HERE / "skills").glob("*/SKILL.md")):
+        frontmatter, _ = parse_frontmatter(path.read_text(encoding="utf-8"))
+        ctx.register_skill(path.parent.name, path, description=frontmatter["description"])
+
+
 def register(ctx):
     plugin = YieldPlugin()
     for tool in plugin.registry.model_tools():
@@ -243,4 +252,5 @@ def register(ctx):
     ctx.register_system_prompt_section("yield.behavior", _note("behavior.md"))
     ctx.register_system_prompt_section("yield.files", FILES_NOTE)
     ctx.register_system_prompt_section("yield.background", background_note())
+    _register_skills(ctx)
     return plugin
diff --git a/yield_addons/plugins/yield/instructions/domain-notes.md b/yield_addons/plugins/yield/instructions/domain-notes.md
index 198a798266..8928284b07 100644
--- a/yield_addons/plugins/yield/instructions/domain-notes.md
+++ b/yield_addons/plugins/yield/instructions/domain-notes.md
@@ -24,84 +24,23 @@
 ## 사용자가 확인한 사내 업무 정의
 
 - 데이터 단위(사용자 확인, 2026-11-06): DF_BIN_JSON은 die level data이고, DF_WF_ALL_PRB_V2는 wafer level data다. wafer 수율·파라미터 조회(일별 포함)에는 DF_WF_ALL_PRB_V2만, die 위치·심볼·map 분석에는 DF_BIN_JSON을 사용한다. DF_BIN_JSON 행 수를 wafer 수로 세거나 wafer 수율 조회를 die 데이터 조회로 대체하지 않는다. DF_DIE_TO_WF_YLD는 더 이상 사용하지 않으므로 조회하지 않는다.
-- 시각 대응(사용자 확인, 2026-11-06): 동일한 대응 테스트의 DF_BIN_JSON.END_TM과 DF_WF_ALL_PRB_V2.MEASURETIME_START는 같은 값이다. DF_BIN_JSON의 날짜를 사용했다는 이유만으로 날짜가 틀렸다고 판단하지 않는다. 두 테이블의 데이터 단위 차이와 시각 값의 동일성은 구분한다. 대응 키나 재검사 간 매칭 규칙은 이 설명만으로 추정하지 않는다.
-- WADS 리포트(사용자 정의, 2026-12-16): DF_WADS_REPORT는 LOTCD(제품 코드), CATEGORY('PT1H_TEST'), PARAMETER(fail 파라미터 이름, 예 'IGATE(P)'), END_TM(KST), HTML(리포트 원문 CLOB: 트렌드 scatterplot, wafer list, 유사 parameter list, bad map)이다.
-- WADS good/bad wafer(사용자 정의, 2026-12-16): DF_GOOD_BAD_WF는 리포트 1건당 1행이며 OPER_PARA(리포트 CATEGORY||'_'||PARAMETER, 예 'PT1H_TEST_IGATE(P)'), END_TM(리포트 END_TM과 같은 값, KST), LOT_CD(리포트 LOTCD), GOOD_WF·BAD_WF('LOT_ID.두 자리 wafer 번호'를 ', '로 이은 목록, 예 'TSSK226.15, TSSK545.03')다. LOT_ID가 SYN으로 시작해도 같은 제품의 lot이다. DF_WADS_GOOD_BAD_LOT·DF_WADS_WF_LIST·DF_WADS_MAIN_OPER·WADS_TABLE은 쓰지 않는다.
-- 데이터 단위만으로 테이블의 한 행이 고유 wafer 하나 또는 고유 die 하나라고 단정하지 않는다. 상세 컬럼, 식별 키, 집계·재검사 규칙은 실제 schema와 확인된 업무 정의를 따른다.
 - 검사 단계가 명시되지 않은 “수율”은 PT1H를 뜻한다. 다른 test가 명시되면 해당 test를 따른다. 이 기본값은 검사를 명시한 질문의 자재(lot/wafer) 선정에 쓰지 않는다.
 - 자재 선정은 검사(공정)별로 독립이다. 여러 검사를 함께 요청하면 검사마다 그 검사의 측정 기록으로 따로 고르며 검사별 lot/wafer 목록이 달라도 된다. 한 검사로 고른 목록을 다른 검사에 쓰지 않는다.
-- 검사 순서와 pass die(사용자 확인, 2026-12-27): FABOUT 이후 PT1H TEST → PT1C TEST → PT2H TEST 순이다. 모든 자재의 필수 검사 여부는 확정하지 않는다. PT1H TEST에서 bin category(PARAM_NM)가 PT1H인 die가 pass die이며 “수율”은 보통 이 비율이다(PT1C, PT2H 동일).
-- 공정명 표기(사용자 확인, 2026-12-27): 공정명(PROCESS, OPER_DET_DESC 등)은 테이블·행에 따라 'PT1H TEST' 또는 'PT1H'이며 같은 검사다(PT1C, PT2H 동일). PARAM_NM은 항상 'PT1H'다. 도구는 두 표기를 함께 찾아 'PT1H TEST'로 보여 주나 query_db 결과·group_by에는 저장 표기가 그대로 나온다.
 - 동일시점 팹아웃(사용자 확인, 2026-11-15): 동일한 PT 측정일 범위를 뜻하며 실제 FABOUT 날짜 범위와는 구분한다.
-- WFID는 LOT 안의 웨이퍼 번호다. 다른 LOT에 같은 번호가 있을 수 있다. 자재 목록의 전체 웨이퍼 수는 같은 조회 범위의 LOT별 고유 웨이퍼 수를 합산한 값이다.
-- test별 bin rate를 모두 합치면 1이 된다. die 검사 이후 left와 right SDA symbol을 부여하며, 예를 들어 `??`는 pass이고 각 심볼별 fail이 지정된다. 전체 심볼별 매핑은 아직 제공되지 않았다.
-- test별 item parameter도 있다. 이는 screen 값이 아니라 품질을 의미할 수도 있으며, die 수율 분석 업무에서 중요하다. item parameter를 bin rate와 동일하게 취급하거나 합이 1이라고 가정하지 않는다.
 
 ## 아직 확인되지 않은 사항
 
 - PT1H / PT1C / PT2H 명칭의 풀네임과 H/C 등의 의미를 추정해 확정하지 않는다.
 - 재검사 선택 기준, 최초/최종 검사 우선순위, 중복 처리 기준은 미확인이다.
-- 수율과 bin rate의 정확한 분모, 제외 die, 결측·미측정 처리 기준은 미확인이다. 아래 cummap 구현의 좌표별 분모와 업무 수율 분모를 혼동하지 않는다.
+- 수율과 bin rate의 정확한 분모, 제외 die, 결측·미측정 처리 기준은 미확인이다. cummap 구현(yield:prb-yield-data 스킬)의 좌표별 분모와 업무 수율 분모를 혼동하지 않는다.
 - `??` 이외의 전체 left/right SDA 심볼과 fail/bin 매핑, 매핑 테이블의 업무상 권위는 미확인이다.
 - 저수율 판정 임계값·기준 출처는 미확인이다. 85%를 기본 기준으로 사용하지 않는다.
 - 시간대: 오프셋 없는 시각은 KST(공장 현지 시각)다. 웨이퍼 테스트의 모든 날짜는 용어집을 따르고, 그 밖의 날짜 컬럼과 “오늘”의 마감 시각은 실제 데이터 정의를 확인한다. 미래 날짜나 최신 데이터 날짜로 요청 날짜를 임의 대체하지 않는다.
 
-## 기존 구현 참고 — 사용자 확인 정의와 구분
+## 상세 지식 (yield 스킬)
 
-사용자 확인 정의나 공개 표준으로 승격하지 않고 실제 schema·도구 계약과 대조하며, 위 미확인 사항을 해소한 것으로 취급하지 않는다.
+아래 스킬은 이 문서의 나머지 부분이며 사용자 스킬·메모리보다 우선한다. 해당 작업에서 조회하거나 설명하기 전에 skill_view로 연다. 이 대화에서 이미 열어 내용이 보이면 다시 열지 않는다.
 
-- 웨이퍼 PT1H/PT1C 수율은 DF_WF_ALL_PRB_V2의 PARAM_NM='PT1H'/'PT1C'이고 PROCESS가 그 검사인 값이며 0–1 비율이다.
-- 오늘·일별 수율 조회는 DF_WF_ALL_PRB_V2에서 PROCESS와 `MEASURETIME_START >= :start_dt AND MEASURETIME_START < :end_dt`를 함께 필터링하고 PARAM_NM별로 집계한다(PT1H만 물으면 PARAM_NM='PT1H'). DF_BIN_JSON에서 고른 lot만으로 날짜 조건 없이 수율을 조회하면 요청한 테스트 범위를 보존했다고 보장할 수 없다.
-- 수율·불량 수치는
-  DF_WF_YLD 계열 웨이퍼 테이블에서 가져오며 맵으로 계산하지 않는다.
-- bin은 왼쪽 문자와 오른쪽 문자를 결합한 두 글자다.
-  결합한 쌍이 DF_SYMBOL_BIN.REGEX_PATTERN에 매칭될 때만 fail이다.
-- cummap은 선택된 wafer·measurement의 공통 좌표별
-  `fail_rate = fail_count / observation_count`다. 좌표에 유효 관측이 없으면
-  NaN이며 missing die는 pass가 아니다. 단일 wafer도 분모 1의 0/1 rate다.
-- 특정 bin cummap은 지정 bin 집합만 분자에 포함하고 좌표별 유효 관측
-  분모는 바꾸지 않는다. binmap은 cummap과 다른 지표다.
-- 재측정은 measurement_id로 구분하며 어떤 측정을 포함했는지 정책과
-  `(lot_id, wf_id, measurement_id)` 구성으로 남긴다.
-- DF_WF_ALL_PRB_V2에서 한 웨이퍼(GORUPKEY)·PROCESS의 bin PARAM_NM(X(Y) 형태)과 pass PARAM_NM(PT1H/PT1C, '??' 비율)의 합은 1이다. CFTA는 bin(B)이지만 이 합에 포함하지 않는다. item PARAM(VTH, FMAX 등)은 테스트 측정값이며 bin이 아니므로 합이 1일 필요가 없다.
-
-## 테이블 설명 (사용자 확인, 2026-11-10)
-
-### DF_ALL_PARA_PRB (제품·공정별 파라미터 목록)
-
-- 제품(LOT_CD)과 검사공정(PROC_GBN_CD: PT1H, PT1C)마다 어떤 파라미터(PARAM_NM)가 있는지 담은 목록이다.
-- PARAM_KIND_CD: I는 item(VTH, FMAX 같은 측정값), B는 bin(X(Y) 모양, pass bin PT1H·PT1C, CFTA)이다.
-- PARAM_SEQNO: 공정 안에서의 표시 순서다.
-- YIELD_TABLE: 렌더러가 DF_ALL_PARA_PRB에서 해당 LOT_CD의 TRIM(YIELD_TABLE)='o' 파라미터를 직접 조회한다. PT1H, PT1C, PT2H(해당 항목이 있는 제품만) 차례로 각각 PARAM_SEQNO 순서에 따라 정확한 PARAM_NM을 표시하며 x는 제외한다. 주차·그룹 보고서 파라미터는 x100 소수 1자리, % 없이 표시한다. GMS는 원값 소수 1자리, lot/wafer 수는 정수다. 답변에는 전체 파라미터가 아니라 YIELD_TABLE='o' 파라미터라고 설명한다.
-
-### DF_WF_ALL_PRB_V2 (wafer별 수율·파라미터 값)
-
-- 한 행은 wafer 하나·검사공정(PROCESS) 하나·파라미터(PARAM_NM) 하나의 값(VALUE)이다.
-- LOT_CD(PRODUCT와 같은 값)는 제품 코드다.
-- ALIAS_LOT_ID는 원래 lot이다. LOT_ID는 ALIAS_LOT_ID와 같거나, 스플릿된 lot이면 다른 ID다(예: 4SS7T9A → 4SS7T9AA, 4SSOYR2 → 4SSZ11TA). 원래 lot은 ID 모양으로 짐작하지 말고 ALIAS_LOT_ID 컬럼으로 확인한다. lot은 LOT_ID를 뜻하고 lot 수는 distinct LOT_ID로 센다(스플릿 lot도 별도 lot).
-- WFID는 wafer 번호이며 한 자리 번호는 앞에 0 없이 적힌다(예: '7'). ALIAS_LOT_ID_N은 ALIAS_LOT_ID.두 자리 wafer 번호(예: 4SSTQXD.05)이고, GORUPKEY는 LOT_ID.두 자리 wafer 번호(예: 4SS7T9AA.10)다. wafer 수는 distinct GORUPKEY로 센다. 키를 직접 만들 때 WFID를 그대로 붙이지 말고 GORUPKEY·ALIAS_LOT_ID_N 컬럼을 사용한다.
-- PARAM_NM과 PARAM_SEQNO는 DF_ALL_PARA_PRB의 PARAM_NM·PARAM_SEQNO와 같다. BINITEM은 I=item, B=bin이며 DF_ALL_PARA_PRB.PARAM_KIND_CD와 같은 구분이다.
-- WEEK_HYNIX는 ISO 주차 'YYYY-WW'(월요일 시작, Oracle IYYY-IW)로 측정 날짜의 ISO 주차와 같다. YEAR·MONTH·DAY는 측정 날짜이며 TRUNC(MEASURETIME_START)와 일치한다. 최근 N주/월/일은 LOT_CD의 PT1H 검사에서 MAX(MEASURETIME_START)의 날짜를 기준으로 하고 이 값은 get_latest_measurement로 조회하며 LAST_UPDATE나 호스트 시계를 사용하지 않는다. 해당 행이 없으면 기간을 만들지 않는다.
-- MEASURETIME_START·MEASURETIME_END는 테스트 측정 시작·종료 시각이다. 동일 LOT_CD 안에서 (LOT_ID, WFID, PROCESS, MEASURETIME_START, MEASURETIME_END)가 같은 행들을 한 테스트로 본다. 제품 전체에서 (LOT_CD, LOT_ID, WFID, PROCESS)별 START가 가장 최신인 테스트만 사용하고, START 동률이면 END가 최신인 테스트를 선택한다. START·END가 모두 같으면 모든 행을 유지해 기존 SUM/COUNT로 집계한다. LOT_ID 또는 WFID가 NULL이면 제거하지 않는다. 이 선택 후 START 기준 측정일로 기간·버킷을 필터링하므로 재시험은 최신 버킷으로 이동하며 최신 테스트가 기간 밖이면 제외된다. 기간·lot·wafer 리포트와 기준일 조회에 같은 규칙을 적용한다.
-- GMS 테이블은 DF_GMS_YIELD_WEEKLY / DF_GMS_YIELD_MONTHLY / DF_GMS_YIELD_DAILY이며 PERIOD_DATE는 각각 YYYYWW / YYYYMM / YYYYMMDD다(버킷의 대시 제거). 모두 LOTCODE, FAB_YIELD, PRB_YIELD, CUM0_YIELD를 제공하며 CUM2/PNT 원천 컬럼은 없다.
-- 최근 N은 기준 측정일의 버킷까지 연속 ISO 주/달력 월/날짜를 포함한다. 최근 N개월의 주별 결합은 첫 달 1일~기준 측정일에 겹치는 모든 ISO 주를 포함하며, 집계 날짜는 그 닫힌 구간으로 제한한다.
-- 리포트 구현 계약(업무 정의와 구분): 기간 리포트가 보존한 lot_population의 pt1h_mean은 해당 기간 lot의 PT1H 값에 대한 평균이며 pt1h_value_count는 그 평균의 관측 건수다. 이 통계는 그룹 구성·순위 판단의 근거이며 wafer 수와 동일하지 않다. 그룹 파라미터 집계는 저장된 value_sum/value_count를 합쳐 계산하고 lot 평균을 단순 평균하지 않는다. 그룹은 lot 멤버십(group_id,lot_id) 또는 wafer 멤버십(member_grain:"wafer", group_id,lot_id,wf_id)으로 정의한다. wf_id는 PRB WFID 원문 문자열이며 표시 이름만으로 구성원을 추정하지 않는다.
-- 그 밖의 컬럼(T_ET~E1_E2 영역 값, AREA_STATUS, REPAIR_VAL, REJ_YN, TESTER_MODEL 등)의 업무 의미는 아직 확인되지 않았으므로 추정해서 쓰지 않는다.
-
-### DF_GMS_YIELD_WEEKLY (제품별 주차 GMS)
-
-- 한 행은 제품(LOTCODE) 하나·주차(PERIOD_DATE) 하나의 FAB_YIELD, PRB_YIELD, CUM0_YIELD다.
-- PERIOD_DATE는 대시 없는 'YYYYWW' 문자열(예: '202646')이다. 문자열이라 '>= 2026-46' 같은 대시 형식 비교는 모든 주차에 맞아 버리므로, 필요한 주차를 'YYYYWW'로 바꿔 IN으로 조회한다.
-
-### LOT 이벤트 이력
-
-- LOT 이벤트 이력의 키는 LOT_ID다. `query_lot_history`는 FDC 알람 등 지정한 이벤트 종류의 상세 행과 LOT별 건수를 반환한다. 전체 LOT 이력은 FDC, Q-TIME, 트러블, 예정 조치, 샘플 분할 다섯 종류다.
-- FDC 알람 기간은 DF_FDC_ALARM.TRANSFER_TM에 적용한다. 이벤트 LOT와 DF_BIN_JSON의 연결 키는 두 테이블의 LOT_ID다. 후속 맵의 lot_result_id는 해당 조회의 전체 LOT 집합을 가리킨다. 이벤트 LOT로 그리는 이 후속 맵에서만, 맵 측정 시점 제한은 별도 요청이 있을 때 적용한다. 측정 기록으로 고른 자재의 맵에는 고를 때 쓴 측정 기간을 그대로 적용한다. lot_map_coverage는 요청한 검사·LOT의 전체 매칭 결과이며, 0건이면 그 검사에 표시할 맵이 없다는 뜻이다. 다른 검사나 연관 LOT는 별도의 조회 범위다.
-
-### DF_WF_LEGEND (wafer별 공정 이력·레전드, 사용자 확인, 2026-11-15)
-
-- 한 wafer는 여러 OPER_ID 행을 가진다. 행은 공정 순서이며 OPER_DET_DESC는 공정 설명이다.
-- 식별 키는 LOT_ID, WF_ID, ALIAS_LOT_ID, LOT_CD, PROD_ID다. 수율 테이블 DF_WF_ALL_PRB_V2와는 LOT_ID와 WF_ID=WFID로 조인한다. WF_ID는 선행 0 없는 문자다(예: '7').
-- 레전드 열: EQP_ID(장비), EQP_CH(챔버), RECIPE_ID, RETICLE_ID·STEPPER_ID·STEPPER_RECIPE_ID·CHUCK_ID·START_CHUCK_ID(포토 공정에만 값), ZONE_ID, EQP_MODEL_CD, FLOW_ID, PORT_NO, BATCH_ID, WF_CNT, RWK_CNT(리워크 횟수), HOT_TYP, TRBL_LOT_YN, DELAY_TIME, END_TM(공정 종료 시각 'YYYY-MM-DD HH24:MI:SS').
-- 장비·챔버·레시피·레티클 등 레전드별 수율 비교는 이 테이블과 DF_WF_ALL_PRB_V2를 LOT_ID 및 WF_ID=WFID로 조인해 query_db와 Python으로 멤버십을 조회·구성한다. OPER_ID별 EQP_ID 그룹을 포함한 모든 공식 그룹 수율 표는 render_yield_table로 렌더링하며 직접 만들지 않는다. 같은 OPER_ID에서 한 wafer에 여러 EQP 행이 매칭되면 임의 중복 제거 없이 clarify로 분류 기준을 확인한다. 기간(최근 N주)은 기존 규칙대로 수율 측정일 기준이다. 사용자가 OPER_ID나 공정 설명을 주면 이 테이블에서 찾는다.
-- 장비 이력 조회에는 DF_WF_LEGEND를 사용한다. DF_LEGEND_LONG과 DF_FDC_ALARM은 장비 이력 용도로 쓰지 않는다.
+- yield:prb-yield-data — DF_WF_ALL_PRB_V2·DF_ALL_PARA_PRB·DF_GMS_YIELD_* 조회, 수율·bin·item 파라미터·cummap 수치, lot/wafer 수 세기, 재검사 선택, 최근 N주/월/일, 기간·그룹 리포트
+- yield:wads-reports — WADS 리포트(DF_WADS_REPORT), good/bad wafer(DF_GOOD_BAD_WF)
+- yield:lot-history-legend — LOT 이벤트 이력(FDC 알람 등), DF_WF_LEGEND 공정 이력, 장비·챔버·레시피별 수율 비교
diff --git a/yield_addons/plugins/yield/skills/lot-history-legend/SKILL.md b/yield_addons/plugins/yield/skills/lot-history-legend/SKILL.md
new file mode 100644
index 0000000000..73d8213c72
--- /dev/null
+++ b/yield_addons/plugins/yield/skills/lot-history-legend/SKILL.md
@@ -0,0 +1,25 @@
+---
+name: lot-history-legend
+description: "LOT 이벤트 이력(FDC 알람·Q-TIME·트러블 등, query_lot_history)과 이벤트 LOT 후속 맵, DF_WF_LEGEND 공정 이력, 장비·챔버·레시피·레티클별 수율 비교 규칙. 이 조회나 비교를 하기 전에 읽는다."
+version: 1.0.0
+author: Yield team
+---
+
+# LOT 이벤트 이력과 공정 레전드 (수율 업무 지식의 일부)
+
+매 턴 지침(용어집, 미확인 사항)과 함께 적용한다.
+
+## 테이블 설명 (사용자 확인, 2026-11-10)
+
+### LOT 이벤트 이력
+
+- LOT 이벤트 이력의 키는 LOT_ID다. `query_lot_history`는 FDC 알람 등 지정한 이벤트 종류의 상세 행과 LOT별 건수를 반환한다. 전체 LOT 이력은 FDC, Q-TIME, 트러블, 예정 조치, 샘플 분할 다섯 종류다.
+- FDC 알람 기간은 DF_FDC_ALARM.TRANSFER_TM에 적용한다. 이벤트 LOT와 DF_BIN_JSON의 연결 키는 두 테이블의 LOT_ID다. 후속 맵의 lot_result_id는 해당 조회의 전체 LOT 집합을 가리킨다. 이벤트 LOT로 그리는 이 후속 맵에서만, 맵 측정 시점 제한은 별도 요청이 있을 때 적용한다. 측정 기록으로 고른 자재의 맵에는 고를 때 쓴 측정 기간을 그대로 적용한다. lot_map_coverage는 요청한 검사·LOT의 전체 매칭 결과이며, 0건이면 그 검사에 표시할 맵이 없다는 뜻이다. 다른 검사나 연관 LOT는 별도의 조회 범위다.
+
+### DF_WF_LEGEND (wafer별 공정 이력·레전드, 사용자 확인, 2026-11-15)
+
+- 한 wafer는 여러 OPER_ID 행을 가진다. 행은 공정 순서이며 OPER_DET_DESC는 공정 설명이다.
+- 식별 키는 LOT_ID, WF_ID, ALIAS_LOT_ID, LOT_CD, PROD_ID다. 수율 테이블 DF_WF_ALL_PRB_V2와는 LOT_ID와 WF_ID=WFID로 조인한다. WF_ID는 선행 0 없는 문자다(예: '7').
+- 레전드 열: EQP_ID(장비), EQP_CH(챔버), RECIPE_ID, RETICLE_ID·STEPPER_ID·STEPPER_RECIPE_ID·CHUCK_ID·START_CHUCK_ID(포토 공정에만 값), ZONE_ID, EQP_MODEL_CD, FLOW_ID, PORT_NO, BATCH_ID, WF_CNT, RWK_CNT(리워크 횟수), HOT_TYP, TRBL_LOT_YN, DELAY_TIME, END_TM(공정 종료 시각 'YYYY-MM-DD HH24:MI:SS').
+- 장비·챔버·레시피·레티클 등 레전드별 수율 비교는 이 테이블과 DF_WF_ALL_PRB_V2를 LOT_ID 및 WF_ID=WFID로 조인해 query_db와 Python으로 멤버십을 조회·구성한다. OPER_ID별 EQP_ID 그룹을 포함한 모든 공식 그룹 수율 표는 render_yield_table로 렌더링하며 직접 만들지 않는다. 같은 OPER_ID에서 한 wafer에 여러 EQP 행이 매칭되면 임의 중복 제거 없이 clarify로 분류 기준을 확인한다. 기간(최근 N주)은 기존 규칙대로 수율 측정일 기준이다. 사용자가 OPER_ID나 공정 설명을 주면 이 테이블에서 찾는다.
+- 장비 이력 조회에는 DF_WF_LEGEND를 사용한다. DF_LEGEND_LONG과 DF_FDC_ALARM은 장비 이력 용도로 쓰지 않는다.
diff --git a/yield_addons/plugins/yield/skills/prb-yield-data/SKILL.md b/yield_addons/plugins/yield/skills/prb-yield-data/SKILL.md
new file mode 100644
index 0000000000..b292d90e7f
--- /dev/null
+++ b/yield_addons/plugins/yield/skills/prb-yield-data/SKILL.md
@@ -0,0 +1,67 @@
+---
+name: prb-yield-data
+description: "DF_WF_ALL_PRB_V2·DF_ALL_PARA_PRB·DF_GMS_YIELD_* 조회, 수율·bin·item 파라미터·cummap 수치, lot/wafer 수 세기, 재검사 선택, 최근 N주/월/일, 기간·그룹 리포트 규칙. 이 테이블을 조회하거나 수율 수치를 설명하기 전에 읽는다."
+version: 1.0.0
+author: Yield team
+---
+
+# 웨이퍼 수율·파라미터 데이터 (수율 업무 지식의 일부)
+
+매 턴 지침(용어집, 미확인 사항)과 함께 적용한다.
+
+## 사용자가 확인한 사내 업무 정의
+
+- 시각 대응(사용자 확인, 2026-11-06): 동일한 대응 테스트의 DF_BIN_JSON.END_TM과 DF_WF_ALL_PRB_V2.MEASURETIME_START는 같은 값이다. DF_BIN_JSON의 날짜를 사용했다는 이유만으로 날짜가 틀렸다고 판단하지 않는다. 두 테이블의 데이터 단위 차이와 시각 값의 동일성은 구분한다. 대응 키나 재검사 간 매칭 규칙은 이 설명만으로 추정하지 않는다.
+- 데이터 단위만으로 테이블의 한 행이 고유 wafer 하나 또는 고유 die 하나라고 단정하지 않는다. 상세 컬럼, 식별 키, 집계·재검사 규칙은 실제 schema와 확인된 업무 정의를 따른다.
+- 검사 순서와 pass die(사용자 확인, 2026-12-27): FABOUT 이후 PT1H TEST → PT1C TEST → PT2H TEST 순이다. 모든 자재의 필수 검사 여부는 확정하지 않는다. PT1H TEST에서 bin category(PARAM_NM)가 PT1H인 die가 pass die이며 “수율”은 보통 이 비율이다(PT1C, PT2H 동일).
+- 공정명 표기(사용자 확인, 2026-12-27): 공정명(PROCESS, OPER_DET_DESC 등)은 테이블·행에 따라 'PT1H TEST' 또는 'PT1H'이며 같은 검사다(PT1C, PT2H 동일). PARAM_NM은 항상 'PT1H'다. 도구는 두 표기를 함께 찾아 'PT1H TEST'로 보여 주나 query_db 결과·group_by에는 저장 표기가 그대로 나온다.
+- WFID는 LOT 안의 웨이퍼 번호다. 다른 LOT에 같은 번호가 있을 수 있다. 자재 목록의 전체 웨이퍼 수는 같은 조회 범위의 LOT별 고유 웨이퍼 수를 합산한 값이다.
+- test별 bin rate를 모두 합치면 1이 된다. die 검사 이후 left와 right SDA symbol을 부여하며, 예를 들어 `??`는 pass이고 각 심볼별 fail이 지정된다. 전체 심볼별 매핑은 아직 제공되지 않았다.
+- test별 item parameter도 있다. 이는 screen 값이 아니라 품질을 의미할 수도 있으며, die 수율 분석 업무에서 중요하다. item parameter를 bin rate와 동일하게 취급하거나 합이 1이라고 가정하지 않는다.
+
+## 기존 구현 참고 — 사용자 확인 정의와 구분
+
+사용자 확인 정의나 공개 표준으로 승격하지 않고 실제 schema·도구 계약과 대조하며, 매 턴 지침의 “아직 확인되지 않은 사항”을 해소한 것으로 취급하지 않는다.
+
+- 웨이퍼 PT1H/PT1C 수율은 DF_WF_ALL_PRB_V2의 PARAM_NM='PT1H'/'PT1C'이고 PROCESS가 그 검사인 값이며 0–1 비율이다.
+- 오늘·일별 수율 조회는 DF_WF_ALL_PRB_V2에서 PROCESS와 `MEASURETIME_START >= :start_dt AND MEASURETIME_START < :end_dt`를 함께 필터링하고 PARAM_NM별로 집계한다(PT1H만 물으면 PARAM_NM='PT1H'). DF_BIN_JSON에서 고른 lot만으로 날짜 조건 없이 수율을 조회하면 요청한 테스트 범위를 보존했다고 보장할 수 없다.
+- 수율·불량 수치는
+  DF_WF_YLD 계열 웨이퍼 테이블에서 가져오며 맵으로 계산하지 않는다.
+- bin은 왼쪽 문자와 오른쪽 문자를 결합한 두 글자다.
+  결합한 쌍이 DF_SYMBOL_BIN.REGEX_PATTERN에 매칭될 때만 fail이다.
+- cummap은 선택된 wafer·measurement의 공통 좌표별
+  `fail_rate = fail_count / observation_count`다. 좌표에 유효 관측이 없으면
+  NaN이며 missing die는 pass가 아니다. 단일 wafer도 분모 1의 0/1 rate다.
+- 특정 bin cummap은 지정 bin 집합만 분자에 포함하고 좌표별 유효 관측
+  분모는 바꾸지 않는다. binmap은 cummap과 다른 지표다.
+- 재측정은 measurement_id로 구분하며 어떤 측정을 포함했는지 정책과
+  `(lot_id, wf_id, measurement_id)` 구성으로 남긴다.
+- DF_WF_ALL_PRB_V2에서 한 웨이퍼(GORUPKEY)·PROCESS의 bin PARAM_NM(X(Y) 형태)과 pass PARAM_NM(PT1H/PT1C, '??' 비율)의 합은 1이다. CFTA는 bin(B)이지만 이 합에 포함하지 않는다. item PARAM(VTH, FMAX 등)은 테스트 측정값이며 bin이 아니므로 합이 1일 필요가 없다.
+
+## 테이블 설명 (사용자 확인, 2026-11-10)
+
+### DF_ALL_PARA_PRB (제품·공정별 파라미터 목록)
+
+- 제품(LOT_CD)과 검사공정(PROC_GBN_CD: PT1H, PT1C)마다 어떤 파라미터(PARAM_NM)가 있는지 담은 목록이다.
+- PARAM_KIND_CD: I는 item(VTH, FMAX 같은 측정값), B는 bin(X(Y) 모양, pass bin PT1H·PT1C, CFTA)이다.
+- PARAM_SEQNO: 공정 안에서의 표시 순서다.
+- YIELD_TABLE: 렌더러가 DF_ALL_PARA_PRB에서 해당 LOT_CD의 TRIM(YIELD_TABLE)='o' 파라미터를 직접 조회한다. PT1H, PT1C, PT2H(해당 항목이 있는 제품만) 차례로 각각 PARAM_SEQNO 순서에 따라 정확한 PARAM_NM을 표시하며 x는 제외한다. 주차·그룹 보고서 파라미터는 x100 소수 1자리, % 없이 표시한다. GMS는 원값 소수 1자리, lot/wafer 수는 정수다. 답변에는 전체 파라미터가 아니라 YIELD_TABLE='o' 파라미터라고 설명한다.
+
+### DF_WF_ALL_PRB_V2 (wafer별 수율·파라미터 값)
+
+- 한 행은 wafer 하나·검사공정(PROCESS) 하나·파라미터(PARAM_NM) 하나의 값(VALUE)이다.
+- LOT_CD(PRODUCT와 같은 값)는 제품 코드다.
+- ALIAS_LOT_ID는 원래 lot이다. LOT_ID는 ALIAS_LOT_ID와 같거나, 스플릿된 lot이면 다른 ID다(예: 4SS7T9A → 4SS7T9AA, 4SSOYR2 → 4SSZ11TA). 원래 lot은 ID 모양으로 짐작하지 말고 ALIAS_LOT_ID 컬럼으로 확인한다. lot은 LOT_ID를 뜻하고 lot 수는 distinct LOT_ID로 센다(스플릿 lot도 별도 lot).
+- WFID는 wafer 번호이며 한 자리 번호는 앞에 0 없이 적힌다(예: '7'). ALIAS_LOT_ID_N은 ALIAS_LOT_ID.두 자리 wafer 번호(예: 4SSTQXD.05)이고, GORUPKEY는 LOT_ID.두 자리 wafer 번호(예: 4SS7T9AA.10)다. wafer 수는 distinct GORUPKEY로 센다. 키를 직접 만들 때 WFID를 그대로 붙이지 말고 GORUPKEY·ALIAS_LOT_ID_N 컬럼을 사용한다.
+- PARAM_NM과 PARAM_SEQNO는 DF_ALL_PARA_PRB의 PARAM_NM·PARAM_SEQNO와 같다. BINITEM은 I=item, B=bin이며 DF_ALL_PARA_PRB.PARAM_KIND_CD와 같은 구분이다.
+- WEEK_HYNIX는 ISO 주차 'YYYY-WW'(월요일 시작, Oracle IYYY-IW)로 측정 날짜의 ISO 주차와 같다. YEAR·MONTH·DAY는 측정 날짜이며 TRUNC(MEASURETIME_START)와 일치한다. 최근 N주/월/일은 LOT_CD의 PT1H 검사에서 MAX(MEASURETIME_START)의 날짜를 기준으로 하고 이 값은 get_latest_measurement로 조회하며 LAST_UPDATE나 호스트 시계를 사용하지 않는다. 해당 행이 없으면 기간을 만들지 않는다.
+- MEASURETIME_START·MEASURETIME_END는 테스트 측정 시작·종료 시각이다. 동일 LOT_CD 안에서 (LOT_ID, WFID, PROCESS, MEASURETIME_START, MEASURETIME_END)가 같은 행들을 한 테스트로 본다. 제품 전체에서 (LOT_CD, LOT_ID, WFID, PROCESS)별 START가 가장 최신인 테스트만 사용하고, START 동률이면 END가 최신인 테스트를 선택한다. START·END가 모두 같으면 모든 행을 유지해 기존 SUM/COUNT로 집계한다. LOT_ID 또는 WFID가 NULL이면 제거하지 않는다. 이 선택 후 START 기준 측정일로 기간·버킷을 필터링하므로 재시험은 최신 버킷으로 이동하며 최신 테스트가 기간 밖이면 제외된다. 기간·lot·wafer 리포트와 기준일 조회에 같은 규칙을 적용한다.
+- GMS 테이블은 DF_GMS_YIELD_WEEKLY / DF_GMS_YIELD_MONTHLY / DF_GMS_YIELD_DAILY이며 PERIOD_DATE는 각각 YYYYWW / YYYYMM / YYYYMMDD다(버킷의 대시 제거). 모두 LOTCODE, FAB_YIELD, PRB_YIELD, CUM0_YIELD를 제공하며 CUM2/PNT 원천 컬럼은 없다.
+- 최근 N은 기준 측정일의 버킷까지 연속 ISO 주/달력 월/날짜를 포함한다. 최근 N개월의 주별 결합은 첫 달 1일~기준 측정일에 겹치는 모든 ISO 주를 포함하며, 집계 날짜는 그 닫힌 구간으로 제한한다.
+- 리포트 구현 계약(업무 정의와 구분): 기간 리포트가 보존한 lot_population의 pt1h_mean은 해당 기간 lot의 PT1H 값에 대한 평균이며 pt1h_value_count는 그 평균의 관측 건수다. 이 통계는 그룹 구성·순위 판단의 근거이며 wafer 수와 동일하지 않다. 그룹 파라미터 집계는 저장된 value_sum/value_count를 합쳐 계산하고 lot 평균을 단순 평균하지 않는다. 그룹은 lot 멤버십(group_id,lot_id) 또는 wafer 멤버십(member_grain:"wafer", group_id,lot_id,wf_id)으로 정의한다. wf_id는 PRB WFID 원문 문자열이며 표시 이름만으로 구성원을 추정하지 않는다.
+- 그 밖의 컬럼(T_ET~E1_E2 영역 값, AREA_STATUS, REPAIR_VAL, REJ_YN, TESTER_MODEL 등)의 업무 의미는 아직 확인되지 않았으므로 추정해서 쓰지 않는다.
+
+### DF_GMS_YIELD_WEEKLY (제품별 주차 GMS)
+
+- 한 행은 제품(LOTCODE) 하나·주차(PERIOD_DATE) 하나의 FAB_YIELD, PRB_YIELD, CUM0_YIELD다.
+- PERIOD_DATE는 대시 없는 'YYYYWW' 문자열(예: '202646')이다. 문자열이라 '>= 2026-46' 같은 대시 형식 비교는 모든 주차에 맞아 버리므로, 필요한 주차를 'YYYYWW'로 바꿔 IN으로 조회한다.
diff --git a/yield_addons/plugins/yield/skills/wads-reports/SKILL.md b/yield_addons/plugins/yield/skills/wads-reports/SKILL.md
new file mode 100644
index 0000000000..8289107c78
--- /dev/null
+++ b/yield_addons/plugins/yield/skills/wads-reports/SKILL.md
@@ -0,0 +1,15 @@
+---
+name: wads-reports
+description: "WADS 리포트(DF_WADS_REPORT)와 good/bad wafer(DF_GOOD_BAD_WF) 테이블의 컬럼 뜻과 키. WADS 질문에 조회하거나 답하기 전에 읽는다."
+version: 1.0.0
+author: Yield team
+---
+
+# WADS 리포트 데이터 (수율 업무 지식의 일부)
+
+매 턴 지침(용어집, 미확인 사항)과 함께 적용한다.
+
+## 사용자가 확인한 사내 업무 정의
+
+- WADS 리포트(사용자 정의, 2026-12-16): DF_WADS_REPORT는 LOTCD(제품 코드), CATEGORY('PT1H_TEST'), PARAMETER(fail 파라미터 이름, 예 'IGATE(P)'), END_TM(KST), HTML(리포트 원문 CLOB: 트렌드 scatterplot, wafer list, 유사 parameter list, bad map)이다.
+- WADS good/bad wafer(사용자 정의, 2026-12-16): DF_GOOD_BAD_WF는 리포트 1건당 1행이며 OPER_PARA(리포트 CATEGORY||'_'||PARAMETER, 예 'PT1H_TEST_IGATE(P)'), END_TM(리포트 END_TM과 같은 값, KST), LOT_CD(리포트 LOTCD), GOOD_WF·BAD_WF('LOT_ID.두 자리 wafer 번호'를 ', '로 이은 목록, 예 'TSSK226.15, TSSK545.03')다. LOT_ID가 SYN으로 시작해도 같은 제품의 lot이다. DF_WADS_GOOD_BAD_LOT·DF_WADS_WF_LIST·DF_WADS_MAIN_OPER·WADS_TABLE은 쓰지 않는다.
diff --git a/yield_addons/tests/fixtures/domain-notes.before.md b/yield_addons/tests/fixtures/domain-notes.before.md
new file mode 100644
index 0000000000..198a798266
--- /dev/null
+++ b/yield_addons/tests/fixtures/domain-notes.before.md
@@ -0,0 +1,107 @@
+# 수율 업무 지식 — 사용자 편집 문서
+
+## 출처와 적용 범위
+
+아래 사내 업무 정의는 사용자가 직접 설명한 내용(2026-11-06)이다. 공개된 반도체 일반 설명과 구분하며, 다른 회사·공정에도 같은 의미라고 일반화하지 않는다. 사용자 최신 정정과 실제 데이터의 명시적 정의를 우선한다. 이 문서는 업무 배경이지 DB 조회 결과나 저수율 판정 정책 자체가 아니다.
+
+## 용어집 (사용자 확인, 2026-12-31)
+
+### 팹아웃 자재
+
+- 별칭: fabout, fab out, 팹아웃
+- 뜻: 웨이퍼가 공정을 모두 마친 것. “팹아웃 자재”는 웨이퍼 테스트(PT1H TEST, PT1C TEST 등 모든 검사)가 찍힌 웨이퍼다.
+- 찾는 법: DF_WF_ALL_PRB_V2에서 MEASURETIME_START가 해당 기간인 웨이퍼. 검사(PROCESS)를 제한하거나 되묻지 않고, 그 기간에 기록이 있는 검사마다 조회한다. 사용자가 검사를 말하면 그 검사만.
+- 자재·맵 선정에는 PT1H 기본값을 쓰지 않는다. 검사를 말하지 않은 “수율” 값은 PT1H 기준이다.
+- 예: “오늘 fabout 자재 맵 보여줘” = 오늘 테스트가 찍힌 웨이퍼의 맵을 검사별로.
+
+### 날짜 (웨이퍼 테스트 기준)
+
+- 별칭: 웨이퍼 테스트 질문의 모든 날짜(오늘·어제·특정일·기간, “오늘 fabout 자재”, “오늘 나온 맵”)
+- 뜻: 날짜 D = [D-1 07:00, D 07:00) KST. 기간은 첫날 시작~마지막 날 끝.
+- 찾는 법: Current turn time 노트의 Today(자정 기준)보다 우선한다. 웨이퍼 테스트가 아닌 데이터(WADS 리포트 등)는 제외.
+- 예: 12/27 = 12/26 07:00~12/27 07:00. 31일의 오늘 = 30일 07:00~31일 07:00, 어제 = 29일 07:00~30일 07:00. 12/1~12/7 = 11/30 07:00~12/7 07:00.
+
+## 사용자가 확인한 사내 업무 정의
+
+- 데이터 단위(사용자 확인, 2026-11-06): DF_BIN_JSON은 die level data이고, DF_WF_ALL_PRB_V2는 wafer level data다. wafer 수율·파라미터 조회(일별 포함)에는 DF_WF_ALL_PRB_V2만, die 위치·심볼·map 분석에는 DF_BIN_JSON을 사용한다. DF_BIN_JSON 행 수를 wafer 수로 세거나 wafer 수율 조회를 die 데이터 조회로 대체하지 않는다. DF_DIE_TO_WF_YLD는 더 이상 사용하지 않으므로 조회하지 않는다.
+- 시각 대응(사용자 확인, 2026-11-06): 동일한 대응 테스트의 DF_BIN_JSON.END_TM과 DF_WF_ALL_PRB_V2.MEASURETIME_START는 같은 값이다. DF_BIN_JSON의 날짜를 사용했다는 이유만으로 날짜가 틀렸다고 판단하지 않는다. 두 테이블의 데이터 단위 차이와 시각 값의 동일성은 구분한다. 대응 키나 재검사 간 매칭 규칙은 이 설명만으로 추정하지 않는다.
+- WADS 리포트(사용자 정의, 2026-12-16): DF_WADS_REPORT는 LOTCD(제품 코드), CATEGORY('PT1H_TEST'), PARAMETER(fail 파라미터 이름, 예 'IGATE(P)'), END_TM(KST), HTML(리포트 원문 CLOB: 트렌드 scatterplot, wafer list, 유사 parameter list, bad map)이다.
+- WADS good/bad wafer(사용자 정의, 2026-12-16): DF_GOOD_BAD_WF는 리포트 1건당 1행이며 OPER_PARA(리포트 CATEGORY||'_'||PARAMETER, 예 'PT1H_TEST_IGATE(P)'), END_TM(리포트 END_TM과 같은 값, KST), LOT_CD(리포트 LOTCD), GOOD_WF·BAD_WF('LOT_ID.두 자리 wafer 번호'를 ', '로 이은 목록, 예 'TSSK226.15, TSSK545.03')다. LOT_ID가 SYN으로 시작해도 같은 제품의 lot이다. DF_WADS_GOOD_BAD_LOT·DF_WADS_WF_LIST·DF_WADS_MAIN_OPER·WADS_TABLE은 쓰지 않는다.
+- 데이터 단위만으로 테이블의 한 행이 고유 wafer 하나 또는 고유 die 하나라고 단정하지 않는다. 상세 컬럼, 식별 키, 집계·재검사 규칙은 실제 schema와 확인된 업무 정의를 따른다.
+- 검사 단계가 명시되지 않은 “수율”은 PT1H를 뜻한다. 다른 test가 명시되면 해당 test를 따른다. 이 기본값은 검사를 명시한 질문의 자재(lot/wafer) 선정에 쓰지 않는다.
+- 자재 선정은 검사(공정)별로 독립이다. 여러 검사를 함께 요청하면 검사마다 그 검사의 측정 기록으로 따로 고르며 검사별 lot/wafer 목록이 달라도 된다. 한 검사로 고른 목록을 다른 검사에 쓰지 않는다.
+- 검사 순서와 pass die(사용자 확인, 2026-12-27): FABOUT 이후 PT1H TEST → PT1C TEST → PT2H TEST 순이다. 모든 자재의 필수 검사 여부는 확정하지 않는다. PT1H TEST에서 bin category(PARAM_NM)가 PT1H인 die가 pass die이며 “수율”은 보통 이 비율이다(PT1C, PT2H 동일).
+- 공정명 표기(사용자 확인, 2026-12-27): 공정명(PROCESS, OPER_DET_DESC 등)은 테이블·행에 따라 'PT1H TEST' 또는 'PT1H'이며 같은 검사다(PT1C, PT2H 동일). PARAM_NM은 항상 'PT1H'다. 도구는 두 표기를 함께 찾아 'PT1H TEST'로 보여 주나 query_db 결과·group_by에는 저장 표기가 그대로 나온다.
+- 동일시점 팹아웃(사용자 확인, 2026-11-15): 동일한 PT 측정일 범위를 뜻하며 실제 FABOUT 날짜 범위와는 구분한다.
+- WFID는 LOT 안의 웨이퍼 번호다. 다른 LOT에 같은 번호가 있을 수 있다. 자재 목록의 전체 웨이퍼 수는 같은 조회 범위의 LOT별 고유 웨이퍼 수를 합산한 값이다.
+- test별 bin rate를 모두 합치면 1이 된다. die 검사 이후 left와 right SDA symbol을 부여하며, 예를 들어 `??`는 pass이고 각 심볼별 fail이 지정된다. 전체 심볼별 매핑은 아직 제공되지 않았다.
+- test별 item parameter도 있다. 이는 screen 값이 아니라 품질을 의미할 수도 있으며, die 수율 분석 업무에서 중요하다. item parameter를 bin rate와 동일하게 취급하거나 합이 1이라고 가정하지 않는다.
+
+## 아직 확인되지 않은 사항
+
+- PT1H / PT1C / PT2H 명칭의 풀네임과 H/C 등의 의미를 추정해 확정하지 않는다.
+- 재검사 선택 기준, 최초/최종 검사 우선순위, 중복 처리 기준은 미확인이다.
+- 수율과 bin rate의 정확한 분모, 제외 die, 결측·미측정 처리 기준은 미확인이다. 아래 cummap 구현의 좌표별 분모와 업무 수율 분모를 혼동하지 않는다.
+- `??` 이외의 전체 left/right SDA 심볼과 fail/bin 매핑, 매핑 테이블의 업무상 권위는 미확인이다.
+- 저수율 판정 임계값·기준 출처는 미확인이다. 85%를 기본 기준으로 사용하지 않는다.
+- 시간대: 오프셋 없는 시각은 KST(공장 현지 시각)다. 웨이퍼 테스트의 모든 날짜는 용어집을 따르고, 그 밖의 날짜 컬럼과 “오늘”의 마감 시각은 실제 데이터 정의를 확인한다. 미래 날짜나 최신 데이터 날짜로 요청 날짜를 임의 대체하지 않는다.
+
+## 기존 구현 참고 — 사용자 확인 정의와 구분
+
+사용자 확인 정의나 공개 표준으로 승격하지 않고 실제 schema·도구 계약과 대조하며, 위 미확인 사항을 해소한 것으로 취급하지 않는다.
+
+- 웨이퍼 PT1H/PT1C 수율은 DF_WF_ALL_PRB_V2의 PARAM_NM='PT1H'/'PT1C'이고 PROCESS가 그 검사인 값이며 0–1 비율이다.
+- 오늘·일별 수율 조회는 DF_WF_ALL_PRB_V2에서 PROCESS와 `MEASURETIME_START >= :start_dt AND MEASURETIME_START < :end_dt`를 함께 필터링하고 PARAM_NM별로 집계한다(PT1H만 물으면 PARAM_NM='PT1H'). DF_BIN_JSON에서 고른 lot만으로 날짜 조건 없이 수율을 조회하면 요청한 테스트 범위를 보존했다고 보장할 수 없다.
+- 수율·불량 수치는
+  DF_WF_YLD 계열 웨이퍼 테이블에서 가져오며 맵으로 계산하지 않는다.
+- bin은 왼쪽 문자와 오른쪽 문자를 결합한 두 글자다.
+  결합한 쌍이 DF_SYMBOL_BIN.REGEX_PATTERN에 매칭될 때만 fail이다.
+- cummap은 선택된 wafer·measurement의 공통 좌표별
+  `fail_rate = fail_count / observation_count`다. 좌표에 유효 관측이 없으면
+  NaN이며 missing die는 pass가 아니다. 단일 wafer도 분모 1의 0/1 rate다.
+- 특정 bin cummap은 지정 bin 집합만 분자에 포함하고 좌표별 유효 관측
+  분모는 바꾸지 않는다. binmap은 cummap과 다른 지표다.
+- 재측정은 measurement_id로 구분하며 어떤 측정을 포함했는지 정책과
+  `(lot_id, wf_id, measurement_id)` 구성으로 남긴다.
+- DF_WF_ALL_PRB_V2에서 한 웨이퍼(GORUPKEY)·PROCESS의 bin PARAM_NM(X(Y) 형태)과 pass PARAM_NM(PT1H/PT1C, '??' 비율)의 합은 1이다. CFTA는 bin(B)이지만 이 합에 포함하지 않는다. item PARAM(VTH, FMAX 등)은 테스트 측정값이며 bin이 아니므로 합이 1일 필요가 없다.
+
+## 테이블 설명 (사용자 확인, 2026-11-10)
+
+### DF_ALL_PARA_PRB (제품·공정별 파라미터 목록)
+
+- 제품(LOT_CD)과 검사공정(PROC_GBN_CD: PT1H, PT1C)마다 어떤 파라미터(PARAM_NM)가 있는지 담은 목록이다.
+- PARAM_KIND_CD: I는 item(VTH, FMAX 같은 측정값), B는 bin(X(Y) 모양, pass bin PT1H·PT1C, CFTA)이다.
+- PARAM_SEQNO: 공정 안에서의 표시 순서다.
+- YIELD_TABLE: 렌더러가 DF_ALL_PARA_PRB에서 해당 LOT_CD의 TRIM(YIELD_TABLE)='o' 파라미터를 직접 조회한다. PT1H, PT1C, PT2H(해당 항목이 있는 제품만) 차례로 각각 PARAM_SEQNO 순서에 따라 정확한 PARAM_NM을 표시하며 x는 제외한다. 주차·그룹 보고서 파라미터는 x100 소수 1자리, % 없이 표시한다. GMS는 원값 소수 1자리, lot/wafer 수는 정수다. 답변에는 전체 파라미터가 아니라 YIELD_TABLE='o' 파라미터라고 설명한다.
+
+### DF_WF_ALL_PRB_V2 (wafer별 수율·파라미터 값)
+
+- 한 행은 wafer 하나·검사공정(PROCESS) 하나·파라미터(PARAM_NM) 하나의 값(VALUE)이다.
+- LOT_CD(PRODUCT와 같은 값)는 제품 코드다.
+- ALIAS_LOT_ID는 원래 lot이다. LOT_ID는 ALIAS_LOT_ID와 같거나, 스플릿된 lot이면 다른 ID다(예: 4SS7T9A → 4SS7T9AA, 4SSOYR2 → 4SSZ11TA). 원래 lot은 ID 모양으로 짐작하지 말고 ALIAS_LOT_ID 컬럼으로 확인한다. lot은 LOT_ID를 뜻하고 lot 수는 distinct LOT_ID로 센다(스플릿 lot도 별도 lot).
+- WFID는 wafer 번호이며 한 자리 번호는 앞에 0 없이 적힌다(예: '7'). ALIAS_LOT_ID_N은 ALIAS_LOT_ID.두 자리 wafer 번호(예: 4SSTQXD.05)이고, GORUPKEY는 LOT_ID.두 자리 wafer 번호(예: 4SS7T9AA.10)다. wafer 수는 distinct GORUPKEY로 센다. 키를 직접 만들 때 WFID를 그대로 붙이지 말고 GORUPKEY·ALIAS_LOT_ID_N 컬럼을 사용한다.
+- PARAM_NM과 PARAM_SEQNO는 DF_ALL_PARA_PRB의 PARAM_NM·PARAM_SEQNO와 같다. BINITEM은 I=item, B=bin이며 DF_ALL_PARA_PRB.PARAM_KIND_CD와 같은 구분이다.
+- WEEK_HYNIX는 ISO 주차 'YYYY-WW'(월요일 시작, Oracle IYYY-IW)로 측정 날짜의 ISO 주차와 같다. YEAR·MONTH·DAY는 측정 날짜이며 TRUNC(MEASURETIME_START)와 일치한다. 최근 N주/월/일은 LOT_CD의 PT1H 검사에서 MAX(MEASURETIME_START)의 날짜를 기준으로 하고 이 값은 get_latest_measurement로 조회하며 LAST_UPDATE나 호스트 시계를 사용하지 않는다. 해당 행이 없으면 기간을 만들지 않는다.
+- MEASURETIME_START·MEASURETIME_END는 테스트 측정 시작·종료 시각이다. 동일 LOT_CD 안에서 (LOT_ID, WFID, PROCESS, MEASURETIME_START, MEASURETIME_END)가 같은 행들을 한 테스트로 본다. 제품 전체에서 (LOT_CD, LOT_ID, WFID, PROCESS)별 START가 가장 최신인 테스트만 사용하고, START 동률이면 END가 최신인 테스트를 선택한다. START·END가 모두 같으면 모든 행을 유지해 기존 SUM/COUNT로 집계한다. LOT_ID 또는 WFID가 NULL이면 제거하지 않는다. 이 선택 후 START 기준 측정일로 기간·버킷을 필터링하므로 재시험은 최신 버킷으로 이동하며 최신 테스트가 기간 밖이면 제외된다. 기간·lot·wafer 리포트와 기준일 조회에 같은 규칙을 적용한다.
+- GMS 테이블은 DF_GMS_YIELD_WEEKLY / DF_GMS_YIELD_MONTHLY / DF_GMS_YIELD_DAILY이며 PERIOD_DATE는 각각 YYYYWW / YYYYMM / YYYYMMDD다(버킷의 대시 제거). 모두 LOTCODE, FAB_YIELD, PRB_YIELD, CUM0_YIELD를 제공하며 CUM2/PNT 원천 컬럼은 없다.
+- 최근 N은 기준 측정일의 버킷까지 연속 ISO 주/달력 월/날짜를 포함한다. 최근 N개월의 주별 결합은 첫 달 1일~기준 측정일에 겹치는 모든 ISO 주를 포함하며, 집계 날짜는 그 닫힌 구간으로 제한한다.
+- 리포트 구현 계약(업무 정의와 구분): 기간 리포트가 보존한 lot_population의 pt1h_mean은 해당 기간 lot의 PT1H 값에 대한 평균이며 pt1h_value_count는 그 평균의 관측 건수다. 이 통계는 그룹 구성·순위 판단의 근거이며 wafer 수와 동일하지 않다. 그룹 파라미터 집계는 저장된 value_sum/value_count를 합쳐 계산하고 lot 평균을 단순 평균하지 않는다. 그룹은 lot 멤버십(group_id,lot_id) 또는 wafer 멤버십(member_grain:"wafer", group_id,lot_id,wf_id)으로 정의한다. wf_id는 PRB WFID 원문 문자열이며 표시 이름만으로 구성원을 추정하지 않는다.
+- 그 밖의 컬럼(T_ET~E1_E2 영역 값, AREA_STATUS, REPAIR_VAL, REJ_YN, TESTER_MODEL 등)의 업무 의미는 아직 확인되지 않았으므로 추정해서 쓰지 않는다.
+
+### DF_GMS_YIELD_WEEKLY (제품별 주차 GMS)
+
+- 한 행은 제품(LOTCODE) 하나·주차(PERIOD_DATE) 하나의 FAB_YIELD, PRB_YIELD, CUM0_YIELD다.
+- PERIOD_DATE는 대시 없는 'YYYYWW' 문자열(예: '202646')이다. 문자열이라 '>= 2026-46' 같은 대시 형식 비교는 모든 주차에 맞아 버리므로, 필요한 주차를 'YYYYWW'로 바꿔 IN으로 조회한다.
+
+### LOT 이벤트 이력
+
+- LOT 이벤트 이력의 키는 LOT_ID다. `query_lot_history`는 FDC 알람 등 지정한 이벤트 종류의 상세 행과 LOT별 건수를 반환한다. 전체 LOT 이력은 FDC, Q-TIME, 트러블, 예정 조치, 샘플 분할 다섯 종류다.
+- FDC 알람 기간은 DF_FDC_ALARM.TRANSFER_TM에 적용한다. 이벤트 LOT와 DF_BIN_JSON의 연결 키는 두 테이블의 LOT_ID다. 후속 맵의 lot_result_id는 해당 조회의 전체 LOT 집합을 가리킨다. 이벤트 LOT로 그리는 이 후속 맵에서만, 맵 측정 시점 제한은 별도 요청이 있을 때 적용한다. 측정 기록으로 고른 자재의 맵에는 고를 때 쓴 측정 기간을 그대로 적용한다. lot_map_coverage는 요청한 검사·LOT의 전체 매칭 결과이며, 0건이면 그 검사에 표시할 맵이 없다는 뜻이다. 다른 검사나 연관 LOT는 별도의 조회 범위다.
+
+### DF_WF_LEGEND (wafer별 공정 이력·레전드, 사용자 확인, 2026-11-15)
+
+- 한 wafer는 여러 OPER_ID 행을 가진다. 행은 공정 순서이며 OPER_DET_DESC는 공정 설명이다.
+- 식별 키는 LOT_ID, WF_ID, ALIAS_LOT_ID, LOT_CD, PROD_ID다. 수율 테이블 DF_WF_ALL_PRB_V2와는 LOT_ID와 WF_ID=WFID로 조인한다. WF_ID는 선행 0 없는 문자다(예: '7').
+- 레전드 열: EQP_ID(장비), EQP_CH(챔버), RECIPE_ID, RETICLE_ID·STEPPER_ID·STEPPER_RECIPE_ID·CHUCK_ID·START_CHUCK_ID(포토 공정에만 값), ZONE_ID, EQP_MODEL_CD, FLOW_ID, PORT_NO, BATCH_ID, WF_CNT, RWK_CNT(리워크 횟수), HOT_TYP, TRBL_LOT_YN, DELAY_TIME, END_TM(공정 종료 시각 'YYYY-MM-DD HH24:MI:SS').
+- 장비·챔버·레시피·레티클 등 레전드별 수율 비교는 이 테이블과 DF_WF_ALL_PRB_V2를 LOT_ID 및 WF_ID=WFID로 조인해 query_db와 Python으로 멤버십을 조회·구성한다. OPER_ID별 EQP_ID 그룹을 포함한 모든 공식 그룹 수율 표는 render_yield_table로 렌더링하며 직접 만들지 않는다. 같은 OPER_ID에서 한 wafer에 여러 EQP 행이 매칭되면 임의 중복 제거 없이 clarify로 분류 기준을 확인한다. 기간(최근 N주)은 기존 규칙대로 수율 측정일 기준이다. 사용자가 OPER_ID나 공정 설명을 주면 이 테이블에서 찾는다.
+- 장비 이력 조회에는 DF_WF_LEGEND를 사용한다. DF_LEGEND_LONG과 DF_FDC_ALARM은 장비 이력 용도로 쓰지 않는다.
diff --git a/yield_addons/tests/test_code_images.py b/yield_addons/tests/test_code_images.py
index 928a01393e..058677f743 100644
--- a/yield_addons/tests/test_code_images.py
+++ b/yield_addons/tests/test_code_images.py
@@ -36,6 +36,9 @@ class Hooks:
     def register_system_prompt_section(self, *_):
         pass
 
+    def register_skill(self, *_, **__):
+        pass
+
     def start(self, session="s1", turn="t1", call="c1", tool="execute_code"):
         assert self.found["pre_tool_call"](tool_name=tool, args={}, task_id=session, session_id=session,
                                            turn_id=turn, tool_call_id=call) is None
diff --git a/yield_addons/tests/test_domain_notes_split.py b/yield_addons/tests/test_domain_notes_split.py
new file mode 100644
index 0000000000..868931b244
--- /dev/null
+++ b/yield_addons/tests/test_domain_notes_split.py
@@ -0,0 +1,65 @@
+"""Every fact of the pre-split domain-notes.md survives in the per-turn core or in exactly one yield skill.
+
+Port check for the split only: the fixture is the original text, so an intentional edit of the domain
+knowledge fails here. Delete this file and its fixture in the commit that makes the first such edit.
+"""
+from collections import Counter
+from pathlib import Path
+
+from agent.skill_utils import parse_frontmatter
+
+from conftest import PLUGIN_DIR
+
+ORIGINAL = Path(__file__).parent / "fixtures" / "domain-notes.before.md"
+CORE = PLUGIN_DIR / "instructions" / "domain-notes.md"
+
+# "above"/"below" pointed at text that now lives in another file.
+REWORDED = {
+    "아래 cummap 구현의 좌표별 분모와": "cummap 구현(yield:prb-yield-data 스킬)의 좌표별 분모와",
+    "위 미확인 사항을 해소한 것으로": "매 턴 지침의 “아직 확인되지 않은 사항”을 해소한 것으로",
+}
+NEW_PREFIXES = (
+    "아래 스킬은 이 문서의 나머지 부분이며",
+    "- yield:prb-yield-data — ",
+    "- yield:wads-reports — ",
+    "- yield:lot-history-legend — ",
+)
+SKILL_LEAD = "매 턴 지침(용어집, 미확인 사항)과 함께 적용한다."
+
+
+def units(text):
+    """(headings, bullets and paragraphs); an indented or unbroken line continues the unit before it."""
+    headings, facts, open_unit = [], [], False
+    for line in text.splitlines():
+        if not line.strip():
+            open_unit = False
+        elif line.startswith("#"):
+            headings.append(line)
+            open_unit = False
+        elif line.startswith("- ") or not open_unit:
+            facts.append(line)
+            open_unit = True
+        else:
+            facts[-1] += " " + line
+    return [" ".join(h.split()) for h in headings], [" ".join(f.split()) for f in facts]
+
+
+def test_every_original_fact_is_in_exactly_one_destination():
+    original = ORIGINAL.read_text(encoding="utf-8")
+    for old, new in REWORDED.items():
+        assert original.count(old) == 1
+        original = original.replace(old, new)
+    old_headings, old_facts = units(original)
+    assert len(old_facts) == len(set(old_facts)) > 40
+
+    skills = sorted((PLUGIN_DIR / "skills").glob("*/SKILL.md"))
+    bodies = [parse_frontmatter(path.read_text(encoding="utf-8"))[1] for path in skills]
+    parts = [units(text) for text in [CORE.read_text(encoding="utf-8"), *bodies]]
+    headings = {heading for part_headings, _ in parts for heading in part_headings}
+    facts = Counter(fact for _, part_facts in parts for fact in part_facts)
+
+    assert {fact: facts[fact] for fact in old_facts if facts[fact] != 1} == {}
+    assert set(old_headings) - headings == set()
+    added = facts - Counter(old_facts)
+    assert added.pop(SKILL_LEAD) == len(skills)
+    assert len(added) == len(NEW_PREFIXES) and all(fact.startswith(NEW_PREFIXES) for fact in added)
diff --git a/yield_addons/tests/test_yield_plugin.py b/yield_addons/tests/test_yield_plugin.py
index 721fab6f45..66ebce611d 100644
--- a/yield_addons/tests/test_yield_plugin.py
+++ b/yield_addons/tests/test_yield_plugin.py
@@ -18,7 +18,7 @@ class RecordingContext:
     """Records what register(ctx) asks of Hermes' PluginContext."""
 
     def __init__(self):
-        self.tools, self.hooks, self.sections = {}, {}, {}
+        self.tools, self.hooks, self.sections, self.skills = {}, {}, {}, {}
 
     def register_tool(self, name, toolset, schema, handler, **kwargs):
         self.tools[name] = dict(toolset=toolset, schema=schema, handler=handler, **kwargs)
@@ -32,6 +32,9 @@ class RecordingContext:
     def register_system_prompt_section(self, id, content, **_):
         self.sections[id] = content
 
+    def register_skill(self, name, path, description=""):
+        self.skills[name] = dict(path=path, description=description)
+
 
 @pytest.fixture
 def registered(fake_db):
@@ -59,10 +62,33 @@ def test_register_uses_original_plugin_surface(registered):
     assert "skill_manage로만 제안한다" in registered.sections["yield.behavior"]
 
 
-def test_turn_context_stays_under_hook_spill_limit(registered):
+def test_turn_context_stays_small(registered):
+    """The context is stored with every user message and replayed on later turns, so its size adds up per turn."""
+    context = registered.hooks["pre_llm_call"](session_id="s1", turn_id="t1")["context"]
+    notes, _, _ = context.partition("## Current turn time")
+    assert "수율 업무 지식" in notes and notes != context
+    assert len(notes.strip()) <= 3000
+    assert len(context) <= 3700
+
+
+def test_turn_context_keeps_the_glossary_and_names_every_skill(registered):
     context = registered.hooks["pre_llm_call"](session_id="s1", turn_id="t1")["context"]
-    assert "수율 업무 지식" in context and "Current turn time" in context
-    assert len(context) < 10_000  # tools/hook_output_spill.py DEFAULT_MAX_CHARS
+    for rule in ("팹아웃 자재", "fabout", "[D-1 07:00, D 07:00)", "12/26 07:00~12/27 07:00",
+                 "검사(PROCESS)를 제한하거나 되묻지 않고"):
+        assert rule in context
+    assert registered.skills and all(f"yield:{name}" in context for name in registered.skills)
+
+
+def test_every_skill_folder_is_registered_with_its_full_description(registered):
+    from agent.skill_utils import parse_frontmatter
+
+    from conftest import PLUGIN_DIR
+
+    assert set(registered.skills) == {path.parent.name for path in (PLUGIN_DIR / "skills").glob("*/SKILL.md")}
+    for name, skill in registered.skills.items():
+        frontmatter, body = parse_frontmatter(skill["path"].read_text(encoding="utf-8"))
+        assert frontmatter["name"] == name and body.strip()
+        assert skill["description"] == frontmatter["description"] != ""
 
 
 def test_list_tables(registered, workdir):
@@ -219,3 +245,7 @@ def test_original_loader_enables_plugin_and_sends_tools_to_model(tmp_path):
     assert set(report["yield_toolset_tools"]) == TOOLS | WAFER_ITEM_TOOLS
     assert set(report["yield_tools_sent_to_model"]) == TOOLS | WAFER_ITEM_TOOLS
     assert report["system_prompt_sections"] == ["yield.background", "yield.behavior", "yield.files"]
+    skills = ["yield:lot-history-legend", "yield:prb-yield-data", "yield:wads-reports"]
+    assert report["plugin_skills"] == skills
+    assert [line.split(": ")[0] for line in report["skills_index"]] == [f"- {name}" for name in skills]
+    assert all(line.endswith("전에 읽는다.") for line in report["skills_index"])  # not cut at 60 characters
----- 차이 끝 -----

할 일:
1. 읽기만: 수정 5개가 원본 부모(797d198ea0, WK-S26 을 마친 내용)와 같은지 비교해 "같음/다름(어디)"을 적으십시오. domain-notes.md 는 사내에서 더하거나 고친 줄을 모두 적습니다. <클론 폴더>에 커밋이 없으면 위 차이의 '-' 줄과 앞뒤 줄이 사내 파일에 그대로 있는지로 비교합니다. plugins/yield/skills 폴더가 이미 있으면 덮어쓰지 말고 질문(WKQ)으로 올리고 멈추십시오.
   이어서 다음을 적으십시오.
   - 사내 엔진의 ctx.register_skill 이 description 인자를 받는지(hermes_cli/plugins_content.py), hermes_cli/plugins.py 에 list_plugin_skill_metadata 가 있는지, agent/prompt_builder.py 에 build_skills_system_prompt 가 있는지. 없으면 엔진을 고치지 말고 질문(WKQ)으로 올리고 멈추십시오.
   - 시험 사번 홈 하나의 config.yaml 의 platform_toolsets.cli 와 api_server 에 skills 가 있는지 참/거짓. 없으면 skill_view 가 없어 상세를 읽지 못합니다. 홈을 고치지 말고 질문(WKQ)으로 올리십시오.
2. 스킬 폴더 옮기기: <클론 폴더>의 다음 세 폴더를 <HERMES 루트>의 같은 경로로 폴더째 복사하십시오.
   yield_addons/plugins/yield/skills/prb-yield-data/
   yield_addons/plugins/yield/skills/wads-reports/
   yield_addons/plugins/yield/skills/lot-history-legend/
   폴더마다 SKILL.md 하나가 들어 있습니다. 폴더 이름이 스킬 이름이므로 바꾸지 마십시오. <클론 폴더>에 커밋이 없으면 위 차이의 '+' 줄로 만듭니다(맨 앞 '+' 한 글자를 뺌).
   사번 홈의 .hermes/skills 나 엔진의 skills/ 폴더로는 복사하지 마십시오. 사번 홈의 plugins/yield 가 공용 플러그인 폴더를 가리키는 링크라 홈마다 할 일은 없습니다. 사내에서 링크가 아니라 복사본을 쓰면 그 위치를 질문(WKQ)으로 올리십시오.
3. 나머지 적용: 부모와 같은 파일은 <클론 폴더>의 d871624135 버전 내용으로 바꾸고, 테스트 신규 2개를 복사하십시오. 부모와 다른 파일은 차이만 손으로 옮기고 사내 수정은 살리십시오. UTF-8(BOM 없음)로 저장하고 위 목록 밖 파일은 고치지 않습니다.
   domain-notes.md 에 사내에서 더하거나 고친 문장이 있으면 다음과 같이 합니다.
   - 그 문장을 빼지 않습니다. 표에 관한 상세면 해당 스킬에, 매 질문에 걸리는 규칙이나 용어 뜻이면 핵심에 그대로 넣습니다. 어디인지 판단되지 않거나 핵심이 3,000자를 넘으면 문장과 후보 위치를 질문(WKQ)으로 올리고 멈추십시오.
   - tests/fixtures/domain-notes.before.md 는 원본 것 대신, 적용 전의 사내 domain-notes.md 를 그대로 복사해 만듭니다. 그래야 테스트가 사내 문장까지 빠지지 않았는지 확인합니다. 테스트 코드와 상한은 바꾸지 않습니다.
4. 확인:
   - 글자 수: & $PY -c "import pathlib,sys; print(len(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')))" "<HERMES 루트>/yield_addons/plugins/yield/instructions/domain-notes.md"   (원본 2519, 파일 끝 줄바꿈 포함)
   - <사내 저장소>에서 git check-ignore 로 신규 5개가 무시되지 않는지, 백엔드 이미지의 .dockerignore 가 *.md 나 skills 폴더를 빼지 않는지 보십시오. 빼면 질문(WKQ)으로 올리십시오. SKILL.md 가 이미지에 없으면 상세 지식이 조용히 사라집니다.
5. 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_domain_notes_split.py yield_addons/tests/test_yield_plugin.py yield_addons/tests/test_code_images.py -q -p no:cacheprovider -rs   (원본 기준 30 passed)
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 379 passed, 2 skipped. 사내에서는 WK-S26 뒤 대비 새 실패 0)
6. 등록 확인: 라우터로 한 번 띄운 시험 사번 홈에 대해 <HERMES 루트>에서 HERMES_HOME 을 그 사번의 .hermes 폴더로 두고 & $PY yield_addons/check_discovery.py 를 실행하십시오. plugin_skills 에 yield:lot-history-legend, yield:prb-yield-data, yield:wads-reports 세 개가 있고, skills_index 의 세 줄이 "전에 읽는다." 로 끝나면(잘리지 않음) 통과입니다. 출력의 홈 경로에 실제 사번이 있으면 가립니다. HERMES_HOME 은 확인 뒤 되돌립니다.
7. 동작 확인(라우터와 시험 사번 dashboard 를 새로 띄운 뒤 새 대화에서):
   - "12월 27일 fabout 자재 맵 보여줘": 조회 전에 skill_view 로 yield:prb-yield-data 를 여는지. 기간이 12/26 07:00 ~ 12/27 07:00 이고 검사를 되묻지 않는지. 데이터가 없으면 WK-S25 5번처럼 날짜를 바꿉니다.
   - "<제품> 최근 4주 GMS 주차 수율 알려줘": yield:prb-yield-data 를 연 뒤 PERIOD_DATE 를 대시 없는 'YYYYWW' 로 조회하는지.
   - "이번 달 WADS 리포트 몇 건이야": yield:wads-reports 를 여는지.
   답이 맞아도 스킬을 열지 않았으면 "스킬 안 엶"으로 적고 질문(WKQ)으로 올리십시오. 지침 문구를 고쳐 통과시키지 마십시오.
   원본 확인 결과(2026-12-31): 첫 질문과 "저번주 4SA PT1H 맵 보여줘" 에서 yield:prb-yield-data 를 먼저 열었습니다. GMS 질문은 202649~202652 네 주차를 답했습니다. WADS 질문은 원본에서 확인하지 않았습니다. 사내 모델은 원본과 다르므로 세 질문을 모두 확인하십시오.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 함께 확인합니다.
8. WEEK_PROGRESS.md 에 결과(1번 같음/다름과 엔진·toolset 확인, 옮긴 스킬 폴더, 사내 문장을 넣은 위치, 4번 글자 수, 테스트 passed/failed/skipped 수, 6번 등록 확인, 7번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

재시작:
- 지침과 스킬 등록은 Yield 플러그인이 초기화될 때 한 번 읽습니다. 라우터와 사번 dashboard 를 모두 다시 시작해야 반영됩니다. 끄는 방법과 옛 프로세스 확인은 WK-S24 의 "재시작"과 같습니다. 운영 재시작은 배포(WK-S8)에서 합니다.

알아 둘 것:
- 화면의 "스킬" 메뉴에는 이 세 스킬이 나오지 않습니다. 그 메뉴는 사번 홈의 스킬만 보여 줍니다. 고장이 아닙니다.
- 재시작 전에 시작한 대화는 스킬 목록에 세 스킬이 없지만, 핵심에 이름이 적혀 있어 skill_view 로 열 수 있습니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 스킬을 사번 홈에 복사하기, 스킬 이름 바꾸기, 글자 수 상한 바꾸기, 사내에서 더한 지식을 묻지 않고 지우기, 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S28. 맵 도구 인자 혼선 방지와 시각 형식 오류 안내 (원본 23fb4c51e9, 2026-12-31 추가)

````text
WK-S28 을 하십시오. 백그라운드 맵 작업이 다른 대화의 인자 파일로 실행되던 문제를 막고, 잘못된 시각 값을 거절하고, 맵 결과마다 적용한 조건을 적게 하는 백엔드 변경입니다. 원본 커밋은 23fb4c51e9(부모 d871624135) 하나이고, 화면·dist 변경은 없습니다. WK-S27 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. 차이 전체가 아래에 있으므로 <클론 폴더>에 이 커밋이 없어도 진행할 수 있습니다.

원인(WK-S25 5번에 적은 "옛 인자 파일 문제"):
- 지침이 늘 같은 파일 이름 yield_args_maps.json 을 쓰게 했습니다. 모델은 새 파일을 Hermes scratch 폴더에 썼고, 실행기는 현재 폴더에 남아 있던 다른 대화의 같은 이름 파일을 읽었습니다. 그래서 관계없는 기간의 맵이 나왔습니다.

바뀐 동작 1, 백그라운드 명령:
- 인자를 파일에 쓰지 않고 명령 한 줄에 넣습니다.
  <dashboard python> <플러그인 폴더>/run_tool.py load_wafer_maps --args '<JSON>'
- JSON 은 한 줄이고 바깥은 작은따옴표입니다. JSON 안의 작은따옴표는 '"'"' 로 씁니다.
- heredoc(<<EOF)은 쓰지 않습니다. Hermes 가 인터프리터에 heredoc 을 넘기는 명령을 승인 대상("script execution via heredoc")으로 잡습니다. 원본에서 heredoc 으로 해 보았을 때 승인하는 사람이 없어 작업이 시작되지 않았습니다.
- 채팅 호출이 Oracle 시간 제한에 걸리면, 그 호출의 인자를 모두 채운 명령을 안내합니다. 모델은 그대로 실행합니다.

바뀐 동작 2, 상대 이름의 --args-file:
- --args-file 은 그대로 쓸 수 있습니다. 절대 경로는 전과 같이 그 파일을 읽습니다.
- 상대 이름은 실행기의 현재 폴더와 <HERMES_HOME>/cache/scratch 두 곳에서 찾습니다.
- 한 곳에만 있거나 두 파일의 내용이 같으면 실행합니다. 내용이 다르면 실행하지 않고 두 절대 경로를 적은 뒤 종료 코드 2 로 끝납니다. 어디에도 없으면 찾은 경로를 모두 적고 종료 코드 2 로 끝납니다.
- 실행기는 인자 파일을 읽기만 합니다. 사번 폴더에 남은 옛 yield_args_maps.json 을 지울 필요는 없습니다.

바뀐 동작 3, 보고서의 마지막 줄:
- args: 인자 출처입니다. inline, stdin, file <절대 경로> 가운데 하나입니다.
- applied: 적용한 기간, 검사, 제품, 선택입니다.
- result_dir: 결과 폴더입니다. 전과 같이 맨 끝입니다.
- Hermes 의 완료 알림은 출력의 마지막 2,000자만 전합니다. 그래서 이 줄들을 끝에 둡니다. 오류 보고에도 args: 줄이 있습니다.

바뀐 동작 4, 시각 형식 오류:
- 모든 도구의 시각 인자는 ISO 8601 'YYYY-MM-DDTHH:MM:SS' 를 받습니다. 2026-12-06, 2026-12-06 07:00:00, 오프셋이 붙은 형식은 전처럼 받습니다.
- '2026/12/06', '12월 6일', 20261206 같은 값은 거절합니다. 전에는 숫자 20261206 이 1970년 날짜로 바뀌어 조용히 틀린 기간을 조회했습니다.
- 오류 문구에 인자 이름, 받은 값, 올바른 형식과 예, "틀린 인자만 고치고 나머지는 그대로 다시 보내라. 오류를 피하려고 인자를 빼지 마라"가 들어갑니다. error_type 은 전과 같이 ValidationError 입니다.

바뀐 동작 5, 조건 한 줄:
- 맵 결과(원시 맵, 누적 맵, 매트릭스, 선정 LOT 0개)의 요약은 모두 "기간: … 검사: … 제품: … 선택: …" 한 줄로 시작합니다. 같은 문장이 scope.applied_conditions 에도 있습니다. 기간을 주지 않으면 "기간 제한 없음"이라고 적습니다.

알려진 한계(이번에 고치지 않음):
- 명령 길이: Hermes 는 ; & | 줄바꿈이 하나도 없는 명령이 4,096자를 넘으면 승인으로도 풀 수 없게 차단합니다(tools/approval_detection.py). 원본 시험에서 LOT 330개는 통과하고 340개는 막혔습니다. 그런 작업은 이 방법으로 시작되지 않습니다. 구분 문자를 일부러 넣어 이 검사를 피하지 마십시오. 사내에서 자주 걸리면 LOT 수와 명령 글자 수를 질문(WKQ)으로 올리십시오.
- 모델이 지침과 다르게 인자를 파일에 쓰고 --args "$(cat <파일>)" 로 넘길 수 있습니다. 원본 대화에서도 한 번 나왔습니다. 그때는 scratch 의 절대 경로와 이번 대화의 새 파일 이름을 써서 맞는 맵이 나왔습니다. 이 방식은 셸이 파일을 읽으므로 동작 2 의 겹침 검사를 거치지 않고, 보고서에는 args: inline 으로만 나옵니다. applied: 줄이 질문의 기간·검사와 맞는지로 확인합니다.
- get_wads_reports 의 형식 오류 문구는 오프셋이 있는 시각을 KST 로 바꾼다고 안내하지만, 이 도구는 +09:00 이 아닌 오프셋을 거절합니다. 거절 문구에 다시 보낼 값이 나옵니다.
- recent_weeks 를 주었는데 앞에서 고른 LOT 이 0개이면 조건 줄이 "기간 제한 없음"으로 나옵니다. 이때는 조회를 하지 않습니다.

바뀐 파일(git show --name-status --no-renames 23fb4c51e9 로 확인. 14개: 수정 12, 신규 2):
- 플러그인 수정 8 <HERMES 루트>/yield_addons/plugins/yield/: __init__.py, run_tool.py, tools/domain_process.py, tools/load_wafer_maps.py, tools/map_aggregate.py, tools/map_page_result.py, tools/types.py, tools/wads_reports.py
- 테스트 tests/: test_run_tool.py(수정), test_map_conditions.py(신규), test_time_arguments.py(신규)
- 문서 수정 3 <HERMES 루트>/yield_addons/: README.md, PORTING.md, docs/INTERNAL_BACKEND_PORTING_GUIDE.md. 사내에 이 문서가 있으면 옮기고, 없으면 "해당 없음"으로 적습니다.

원본 차이(git show --no-renames 23fb4c51e9 --format= -- yield_addons 의 출력 그대로. "차이 시작"과 "차이 끝" 줄은 차이가 아님):
----- 차이 시작 -----
diff --git a/yield_addons/PORTING.md b/yield_addons/PORTING.md
index 996e6b8c27..da152ff593 100644
--- a/yield_addons/PORTING.md
+++ b/yield_addons/PORTING.md
@@ -353,14 +353,19 @@ PY yield_addons/router.py --port 9141 --backend-ports 9142-9149
 
 ### 오래 걸리는 맵 작업 (백그라운드)
 
-`load_wafer_maps`가 오래 걸릴 요청이거나 시간 제한으로 실패하면, 모델은 같은 JSON 인자를 세션 작업 폴더에 파일로
-저장하고 원본 Hermes의 `terminal(background=true, notify=true)`로 다음을 실행합니다. 이 안내는 `yield.background`
+`load_wafer_maps`가 오래 걸릴 요청이거나 시간 제한으로 실패하면, 모델은 원본 Hermes의
+`terminal(background=true, notify=true)`로 다음을 실행합니다. 인자는 파일이 아니라 명령 안에 들어갑니다. 이 안내는 `yield.background`
 시스템 프롬프트 구역에 python 경로와 스크립트 경로가 bash용으로 `shlex` 따옴표 처리되어 들어갑니다(공백, `$` 안전).
 
 ```sh
-<dashboard python> <플러그인 폴더>/run_tool.py load_wafer_maps --args-file yield_args_maps.json
+<dashboard python> <플러그인 폴더>/run_tool.py load_wafer_maps --args '<한 줄 JSON 인자>'
 ```
 
+- JSON 안의 작은따옴표는 `'"'"'`로 씁니다. heredoc은 쓰지 않습니다. Hermes가 `python ... <<EOF`를 승인 대상
+  ("script execution via heredoc")으로 잡아서, 승인이 없으면 작업이 시작되지 않습니다.
+- `;`, `&`, `|`, 줄바꿈이 없는 명령이 4,096자를 넘으면 Hermes가 승인 없이 바로 차단합니다
+  (`tools/approval_detection.py`). lot이 수백 개인 작업은 이 방법으로 시작되지 않습니다.
+
 - 프로세스가 끝나면 원본 Hermes가 같은 채팅 세션에 완료 알림을 넣고 새 턴을 시작합니다. 모델은 보고서의 맵
   markdown 줄을 답변에 붙입니다.
 - 결과는 채팅 호출과 같이 `<작업 폴더>/yield_results/<result_id>/`에 생기고, 짧은 보고서가
@@ -368,10 +373,14 @@ PY yield_addons/router.py --port 9141 --backend-ports 9142-9149
 - 손으로 돌릴 때: `--args-file 파일 | --args-json -(표준입력) | --args 'JSON'`, `--workdir`(기본: 현재 폴더),
   `--session-id`(기본: `HERMES_SESSION_ID`), `--oracle-call-timeout-ms`(기본 30분, 채팅 호출은 60초 그대로).
   Oracle 설정은 채팅과 같은 경로(환경변수, `YIELD_ORACLE_ENV_FILE`)로 읽습니다.
+- `--args-file`에 상대 이름을 주면 실행기의 현재 폴더와 `<HERMES_HOME>/cache/scratch`에서 찾습니다. 두 곳에 내용이
+  다른 같은 이름의 파일이 있으면 실행하지 않고 종료 코드 2로 끝납니다. 그때는 절대 경로를 줍니다. 실행기는 파일을
+  읽기만 합니다.
+- 보고서의 마지막 줄들은 `args:`(인자 출처), `applied:`(적용한 기간·검사·제품·선택), `result_dir:`입니다.
 - 스크립트로 실행하면 stdout/stderr를 UTF-8(`errors=replace`)로 바꿉니다. Windows 콘솔 기본(cp949 등)이어도
   Hermes가 UTF-8로 읽는 파이프에 한글이 깨지지 않습니다.
 - 채팅 호출이 Oracle 시간 제한(`DPY-4024`/`DPI-1067`)에 걸리면 첫 페이지면 오류 문구에, 뒤 페이지면 `partial`
-  결과의 `background_hint`에 이 명령 안내가 붙습니다.
+  결과의 `background_hint`에 그 호출의 인자를 채운 이 명령이 붙습니다.
 - `display.background_process_notifications: off`이면 상태 줄만 뜨고 새 턴이 시작되지 않습니다.
 - 채팅 탭을 닫으면: 원본 웹 채팅 탭(PTY, keep-alive)은 탭을 닫아도 30분 동안 PTY가 살아 있어 알림 poller도
   돕니다(`hermes_cli/web_server_chat.py:50-51`). 그 뒤 PTY가 닫히거나, `/api/ws` 세션이 끊긴 채 쉬어 정리되면
diff --git a/yield_addons/README.md b/yield_addons/README.md
index 2cfe0976a9..d4949c8f92 100644
--- a/yield_addons/README.md
+++ b/yield_addons/README.md
@@ -92,29 +92,36 @@ python yield_addons/router.py ...        # 3. start (start_dashboard.sh runs the
 ## Long map jobs in the background (`plugins/yield/run_tool.py`)
 
 A slow `load_wafer_maps` call does not have to block the chat. The `yield.background` system-prompt section
-tells the model to write the same JSON arguments to a file in the session working directory and start
+tells the model to start this command, which carries the tool arguments itself (no file another chat could share),
 
 ```sh
-<dashboard python> <plugin dir>/run_tool.py load_wafer_maps --args-file yield_args_maps.json
+<dashboard python> <plugin dir>/run_tool.py load_wafer_maps --args '<one-line JSON arguments>'
 ```
 
 with the original `terminal(background=true, notify=true)`. When the process exits, original Hermes posts
 the completion notice into the same chat session and starts a new turn; the model then pastes the map
 markdown from the report. The section carries the absolute python (`sys.executable`) and script paths,
-`shlex`-quoted for bash (the terminal tool's shell, Git Bash on Windows), so spaces and `$` survive.
+`shlex`-quoted for bash (the terminal tool's shell, Git Bash on Windows), so spaces and `$` survive. A single
+quote inside the JSON is written `'"'"'`. Do not use a heredoc here: Hermes holds `python ... <<EOF` for approval
+("script execution via heredoc"), and the job never starts if nobody approves it. Hermes also blocks, with no
+approval possible, a command over 4,096 characters that has no `;`, `&`, `|` or newline
+(`tools/approval_detection.py`), so a job with several hundred lots does not start this way.
 
 - Flags: `--args-file PATH | --args-json - (stdin) | --args JSON`, `--workdir` (default: cwd, which is the
   session working directory inside the terminal tool), `--session-id` (default: `HERMES_SESSION_ID`, the
   same id the chat tool call gets, so `lot_result_id` from the chat resolves),
   `--oracle-call-timeout-ms` (default 30 min; the chat call keeps 60 s).
+- A relative `--args-file` name is looked up in the runner's cwd and in `<HERMES_HOME>/cache/scratch` (where the
+  Hermes prompt sends temporary files). Two different files with that name are refused (exit 2, nothing runs); pass
+  the absolute path. The runner only reads the file.
 - It runs `YieldPlugin.invoke`, so results land in `<workdir>/yield_results/<result_id>/` like a chat call.
-  It prints a short report (status, summary, map markdown lines, tables, `result_dir` last), also saved as
-  `background_report.txt` there, because the notice carries only the last 2,000 characters of output.
-  Failures print one line and exit non-zero. Run as a script, stdout/stderr are UTF-8 (`errors=replace`)
+  It prints a short report (status, summary, map markdown lines, tables, then `args:` source, `applied:`
+  conditions and `result_dir` last), also saved as `background_report.txt` there, because the notice carries
+  only the last 2,000 characters of output. Failures print the error and `args:`, and exit non-zero. Run as a script, stdout/stderr are UTF-8 (`errors=replace`)
   whatever the console code page, because Hermes decodes the pipe as UTF-8.
-- A chat call that hits the Oracle call timeout (`DPY-4024`/`DPI-1067`) returns an error that names this
-  command; when a later page times out, the `partial` result keeps the pages read so far and carries
-  the same text in `background_hint`. `MAP_CALL_TIMEOUT = 90` is not enforced by Hermes; the real bounds are the Oracle call timeout
+- A chat call that hits the Oracle call timeout (`DPY-4024`/`DPI-1067`) returns an error with this
+  command, filled in with the arguments of that call; when a later page times out, the `partial` result keeps
+  the pages read so far and carries the same text in `background_hint`. `MAP_CALL_TIMEOUT = 90` is not enforced by Hermes; the real bounds are the Oracle call timeout
   per round trip and Hermes' generic tool deadline (`timeouts.tools.sequential_call`, default 420 s).
 - `display.background_process_notifications: off` keeps the status row but starts no turn, so the model
   does not answer by itself. Closing the chat tab: see PORTING.md §7; if the notice never arrives, read
diff --git a/yield_addons/docs/INTERNAL_BACKEND_PORTING_GUIDE.md b/yield_addons/docs/INTERNAL_BACKEND_PORTING_GUIDE.md
index 7b3a63afff..fb536c6a6b 100644
--- a/yield_addons/docs/INTERNAL_BACKEND_PORTING_GUIDE.md
+++ b/yield_addons/docs/INTERNAL_BACKEND_PORTING_GUIDE.md
@@ -1350,7 +1350,7 @@ PY yield_addons/check_multiuser.py http "$R" TEST0002 "/api/plugins/yield/result
 **할 일.**
 
 1. 백그라운드 흐름을 이해합니다.
-   - 시스템 프롬프트 구역 `yield.background`가 모델에게 알려 줍니다. 오래 걸릴 맵 요청이면 인자를 `yield_args_maps.json`에 쓰고 `terminal(background=true, notify=true)`로 `run_tool.py`를 실행하라고 합니다(`__init__.py:53-65`).
+   - 시스템 프롬프트 구역 `yield.background`가 모델에게 알려 줍니다. 오래 걸릴 맵 요청이면 `terminal(background=true, notify=true)`로 `run_tool.py load_wafer_maps --args '<JSON 인자>'` 한 줄을 실행하라고 합니다(`__init__.py`의 `background_note`). heredoc은 Hermes 승인 대상이라 쓰지 않습니다. 4,096자를 넘는 한 줄 명령은 Hermes가 차단합니다. `--args-file`에 상대 이름을 주면 현재 폴더와 `<HERMES_HOME>/cache/scratch`에서 찾고, 내용이 다른 같은 이름의 파일이 둘이면 거절합니다.
    - 명령 줄에는 dashboard Python의 절대 경로(`sys.executable`)가 들어갑니다(`__init__.py:42-44`). 샌드박스 안에서도 그 경로가 보여야 합니다. S10에서 `hermes_python`의 prefix를 읽기 목록에 넣었는지 확인합니다.
    - 채팅 호출이 Oracle 시간 제한(`DPY-4024`, `DPI-1067`)에 걸리면 오류나 `background_hint`에 같은 안내가 붙습니다(`__init__.py:180-189`).
    - 백그라운드 실행기의 Oracle 호출 시간 제한은 30분, 채팅 호출은 60초입니다(`run_tool.py:24`, `tools/load_wafer_maps.py:369`).
diff --git a/yield_addons/plugins/yield/__init__.py b/yield_addons/plugins/yield/__init__.py
index 77dad2cb38..82d23db799 100644
--- a/yield_addons/plugins/yield/__init__.py
+++ b/yield_addons/plugins/yield/__init__.py
@@ -34,21 +34,21 @@ FILES_NOTE = (
 )
 RUNNER = _HERE / "run_tool.py"
 ORACLE_TIMEOUT_MARKERS = ("DPY-4024", "DPI-1067")  # python-oracledb thin / thick call timeout
-ARGS_FILE_EXAMPLE = "yield_args_maps.json"
 INTERRUPT_POLL_SECONDS = 0.2
 STOP_WAIT_SECONDS = 5  # an interrupted tool waits this long for its Oracle threads to close
 CANCELLED_MESSAGE = ("사용자 중단으로 Oracle 조회가 취소됨. 같은 호출을 다시 하지 말고 사용자의 다음 지시를 기다린다.")
 
 
-def runner_command(tool: str, args_file: str = ARGS_FILE_EXAMPLE) -> str:
-    """One bash command line (the terminal tool runs bash, Git Bash on Windows); shlex-quoted for spaces and $."""
-    return shlex.join([sys.executable, str(RUNNER), tool, "--args-file", args_file])
+def runner_command(tool: str, args_json: str = "<JSON 인자>") -> str:
+    """One bash command line (the terminal tool runs bash, Git Bash on Windows) that carries its own arguments: a
+    file name could match a file another conversation left, and Hermes holds an interpreter heredoc for approval."""
+    return shlex.join([sys.executable, str(RUNNER), tool, "--args", args_json])
 
 
-def background_hint(tool: str) -> str:
-    return ("시간 제한으로 중단됐다. 포그라운드로 다시 호출하지 말고 같은 인자를 세션 작업 폴더의 "
-            f"{ARGS_FILE_EXAMPLE}에 write_file 한 뒤 terminal(background=true, notify=true)의 command로 "
-            f"다음 한 줄을 실행하라: {runner_command(tool)}")
+def background_hint(tool: str, args: dict) -> str:
+    return ("시간 제한으로 중단됐다. 포그라운드로 다시 호출하지 말고 terminal(background=true, notify=true)의 "
+            "command로 다음 한 줄을 그대로 실행하라. 이 호출의 인자가 모두 들어 있다:\n"
+            + runner_command(tool, json.dumps(args, ensure_ascii=False)))
 
 
 def background_note() -> str:
@@ -56,12 +56,13 @@ def background_note() -> str:
         "## 오래 걸리는 Yield 도구 호출 (백그라운드)\n"
         "load_wafer_maps 요청이 오래 걸릴 것 같거나(많은 lot·wafer, all_time·긴 기간, 큰 누적·matrix 맵) "
         "앞선 호출이 시간 제한으로 실패했다면 포그라운드로 다시 호출하지 않는다.\n"
-        f"1. 같은 JSON 인자를 세션 작업 폴더의 {ARGS_FILE_EXAMPLE}(다른 이름이면 마지막 인자만 바꾼다)로 write_file 한다.\n"
-        "2. terminal(background=true, notify=true)의 command로 다음 한 줄을 그대로 쓴다:\n"
+        "1. terminal(background=true, notify=true)의 command로 다음 한 줄을 쓴다. "
+        "<JSON 인자>만 도구 호출과 같은 인자의 한 줄 JSON으로 바꾼다. 바깥 작은따옴표는 그대로 두고, "
+        "JSON 안의 작은따옴표(')는 '\"'\"'로 쓴다:\n"
         f"{runner_command('load_wafer_maps')}\n"
-        "3. 사용자에게 백그라운드로 시작했다고 알리고 다른 메시지에 계속 답한다. "
+        "2. 사용자에게 백그라운드로 시작했다고 알리고 다른 메시지에 계속 답한다. "
         "sleep 대기, 반복 확인, 재실행은 하지 않는다.\n"
-        "4. 완료 알림이 오면 보고서의 artifacts markdown 줄(맵 PNG)을 그대로 답변에 넣고 표 핵심 수치를 설명한다. "
+        "3. 완료 알림이 오면 보고서의 artifacts markdown 줄(맵 PNG)을 그대로 답변에 넣고 표 핵심 수치를 설명한다. "
         "알림이 잘렸으면 result_dir의 background_report.txt를 read_file로 읽는다."
     )
 
@@ -148,7 +149,7 @@ class YieldPlugin:
         finally:
             TOOL.reset(tool)
         if name == "load_wafer_maps" and self.workdir is None:
-            self._add_background_hint(name, payload)
+            self._add_background_hint(name, payload, args)
         return json.dumps(payload, ensure_ascii=False, default=str)
 
     async def _run(self, name, args, ctx, interrupt_tid):
@@ -183,15 +184,15 @@ class YieldPlugin:
         return work.result()
 
     @staticmethod
-    def _add_background_hint(name: str, payload: dict) -> None:
+    def _add_background_hint(name: str, payload: dict, args: dict) -> None:
         """A foreground Oracle call timeout fails the first page, or ends a later page as a partial result."""
         if payload["status"] == "error":
             if any(marker in payload["error"] for marker in ORACLE_TIMEOUT_MARKERS):
-                payload["error"] += "\n" + background_hint(name)
+                payload["error"] += "\n" + background_hint(name, args)
             return
         scan_error = payload.get("scope", {}).get("wafer_maps", {}).get("scan_error") or ""
         if any(marker in scan_error for marker in ORACLE_TIMEOUT_MARKERS):
-            payload["background_hint"] = background_hint(name)
+            payload["background_hint"] = background_hint(name, args)
 
 
 async def _stop(calls, work):
diff --git a/yield_addons/plugins/yield/run_tool.py b/yield_addons/plugins/yield/run_tool.py
index 52b0e7e749..87043e9ea1 100644
--- a/yield_addons/plugins/yield/run_tool.py
+++ b/yield_addons/plugins/yield/run_tool.py
@@ -7,6 +7,9 @@ Same code path as the chat tool (YieldPlugin.invoke): results land where the cha
 the dashboard Files root when HERMES_DASHBOARD_FILES_ROOT is set, else <workdir>/yield_results/<result_id>/)
 and result_id references from the chat resolve with the chat's session id. Prints a short report (the
 completion notice carries only the tail of the output) and saves it as background_report.txt in the result dir.
+
+A relative --args-file is looked up in the current directory and in the Hermes scratch directory. Every
+conversation of one employee shares both, so two different files with that name are refused.
 """
 from __future__ import annotations
 
@@ -53,22 +56,47 @@ def parse_args(argv=None):
     return parser.parse_args(argv)
 
 
-def tool_arguments(options) -> dict:
+def read_args_file(given: Path) -> tuple[Path, str]:
+    """(absolute path, text) of the one file ``given`` names; ValueError when a relative name is missing or ambiguous."""
+    given = given.expanduser()
+    if given.is_absolute():
+        return given, given.read_text(encoding="utf-8")
+    bases = [Path.cwd()]
+    if home := os.environ.get("HERMES_HOME", "").strip():
+        # hermes_constants.get_scratch_dir(), which this process cannot import: the Hermes prompt sends
+        # temporary files there.
+        bases.append(Path(home).expanduser() / "cache" / "scratch")
+    candidates = [(base / given).resolve() for base in bases]
+    found = {path: path.read_bytes() for path in candidates if path.is_file()}
+    if not found:
+        raise ValueError(f"args file '{given}' not found. Checked: {', '.join(map(str, candidates))}.")
+    if len(set(found.values())) > 1:
+        raise ValueError(
+            f"args file '{given}' is ambiguous, nothing was run. Two different files have this name: "
+            f"{' and '.join(map(str, found))}. Pass the absolute path of the file you wrote (write_file returns "
+            "resolved_path), or send the arguments inline with --args '<JSON>'.")
+    path, content = next(iter(found.items()))
+    return path, content.decode("utf-8")
+
+
+def tool_arguments(options) -> tuple[dict, str]:
+    """The tool arguments and where they came from, for the report's ``args:`` line."""
     if options.args_file is not None:
-        text = options.args_file.read_text(encoding="utf-8")
+        path, text = read_args_file(options.args_file)
+        source = f"file {path}"
     elif options.args_json:
-        text = sys.stdin.read()
+        text, source = sys.stdin.read(), "stdin"
     else:
-        text = options.args_text
+        text, source = options.args_text, "inline"
     value = json.loads(text)
     if not isinstance(value, dict):
         raise ValueError("tool arguments must be a JSON object")
-    return value
+    return value, source
 
 
-def report(payload: dict) -> str:
+def report(payload: dict, source: str) -> str:
     if payload["status"] == "error":
-        return f"status: error\nerror: {payload['error_type']}: {payload['error']}"
+        return f"status: error\nerror: {payload['error_type']}: {payload['error']}\nargs: {source}"
     lines = [f"status: {payload['status']}", f"tool: {payload['tool_name']}", f"result_id: {payload['result_id']}",
              f"summary: {payload['summary'][:400]}"]
     if payload["artifact_refs"]:
@@ -81,7 +109,11 @@ def report(payload: dict) -> str:
                   for t in tables[:MAX_TABLES]]
         if len(tables) > MAX_TABLES:
             lines.append(f"- ... {len(tables) - MAX_TABLES} more tables in meta.json")
-    # Last line on purpose: a truncated notice keeps the tail, and this is where the full report is.
+    # Last lines on purpose: a truncated notice keeps the tail, so it always shows which arguments ran, the
+    # conditions they applied and where the full report is.
+    lines.append(f"args: {source}")
+    if applied := payload["scope"].get("applied_conditions"):
+        lines.append(f"applied: {applied}")
     lines.append(f"result_dir: {payload['result_dir']}")
     return "\n".join(lines)
 
@@ -89,7 +121,7 @@ def report(payload: dict) -> str:
 def main(argv=None) -> int:
     options = parse_args(argv)
     try:
-        arguments = tool_arguments(options)
+        arguments, source = tool_arguments(options)
     except (OSError, ValueError) as exc:
         print(f"status: error\nerror: invalid tool arguments: {exc}")
         return 2
@@ -97,7 +129,7 @@ def main(argv=None) -> int:
     importlib.import_module(f"{PACKAGE}.tools.load_wafer_maps").ORACLE_CALL_TIMEOUT_MS = options.oracle_call_timeout_ms
     runner = plugin.YieldPlugin(workdir=options.workdir.resolve())
     payload = json.loads(asyncio.run(runner.invoke(options.tool, arguments, session_id=options.session_id)))
-    text = report(payload)
+    text = report(payload, source)
     if payload["status"] != "error":
         (Path(payload["result_dir"]) / "background_report.txt").write_text(text + "\n", encoding="utf-8")
     print(text)
@@ -105,7 +137,7 @@ def main(argv=None) -> int:
 
 
 def utf8_streams(*streams) -> None:
-    """Hermes decodes the process pipe as UTF-8; a cp949/cp1252 console default would garble or fail on Korean."""
+    """Hermes and bash use UTF-8 on the process pipes; a cp949/cp1252 console default would garble or fail on Korean."""
     for stream in streams:
         stream.reconfigure(encoding="utf-8", errors="replace")
 
@@ -115,5 +147,5 @@ if __name__ == "__main__":
     # must not shadow installed packages.
     if sys.path and Path(sys.path[0] or ".").resolve() == HERE:
         del sys.path[0]
-    utf8_streams(sys.stdout, sys.stderr)
+    utf8_streams(sys.stdout, sys.stderr, *([sys.stdin] if sys.stdin else []))
     sys.exit(main())
diff --git a/yield_addons/plugins/yield/tools/domain_process.py b/yield_addons/plugins/yield/tools/domain_process.py
index 6f245524ef..d89b764444 100644
--- a/yield_addons/plugins/yield/tools/domain_process.py
+++ b/yield_addons/plugins/yield/tools/domain_process.py
@@ -8,13 +8,32 @@ import asyncio
 import os
 from contextlib import redirect_stdout
 
+from pydantic import ValidationError
+
+MAX_ERROR_CHARS = 1000
+RESEND_RULE = ("\nCorrect only the named arguments and resend every other argument unchanged. "
+               "Do not drop an argument to get past this error.")
+
+
+def _validation_message(exc):
+    """One '<argument>: <reason>' per error, without pydantic's URL and type tags."""
+    parts = []
+    for error in exc.errors(include_url=False, include_context=False):
+        name = ".".join(map(str, error["loc"]))
+        text = error["msg"].removeprefix("Value error, ")
+        value = error["input"]
+        if isinstance(value, (str, int, float)) and repr(value) not in text:
+            text += f" (got {value!r})"
+        parts.append(f"{name}: {text}" if name else text)
+    return "Invalid arguments, nothing was run. " + " ; ".join(parts)
+
 
 def safe_error_message(exc):
-    message = str(exc)
+    message, closing = (_validation_message(exc), RESEND_RULE) if isinstance(exc, ValidationError) else (str(exc), "")
     for key, value in os.environ.items():
         if value and any(part in key.upper() for part in ('PASSWORD', 'SECRET', 'TOKEN', 'API_KEY', 'DSN', 'MONGO_URI')):
             message = message.replace(value, '[redacted]')
-    return message[:1000]
+    return message[:MAX_ERROR_CHARS - len(closing)] + closing
 
 
 def _quiet(function, args, kwargs):
diff --git a/yield_addons/plugins/yield/tools/load_wafer_maps.py b/yield_addons/plugins/yield/tools/load_wafer_maps.py
index 6356869a35..8475fec7fc 100644
--- a/yield_addons/plugins/yield/tools/load_wafer_maps.py
+++ b/yield_addons/plugins/yield/tools/load_wafer_maps.py
@@ -20,7 +20,8 @@ from .domain_process import run_blocking
 from .types import PLANT_TIME_RULE, Contract, PlantTime, ResultTable, check_period_order
 from .map_aggregate import CummapAggregation
 from .process_names import ProcessName, canonical_process_sql, bind_slots, spelling_binds
-from .map_page_result import finalize_map_pages, map_period, map_selection, map_summary, run_map_query
+from .map_page_result import (finalize_map_pages, map_conditions, map_period, map_selection, map_summary,
+                              run_map_query)
 from .registry import ToolResult, ToolSpec
 
 
@@ -713,7 +714,7 @@ def _map_page_result(args, source_id, normalized, found, *, added_groups=None):
         ), *evidence_tables],
         artifacts=artifacts,
         summary=map_summary(args, facts),
-        scope={"wafer_maps": facts, "filters": filters,
+        scope={"applied_conditions": map_conditions(args), "wafer_maps": facts, "filters": filters,
                "map_measurements": map_measurements({None: normalized.die_rows}), "bin_value_counts": bins,
                "bin_fail_colors": fail_colors},
         status=status,
@@ -766,11 +767,12 @@ async def load_wafer_maps(args, ctx):
         if not lots:
             facts = {"period": map_period(args), "selection": map_selection(args),
                      "skipped_reason": "선정 LOT 0개라 DF_BIN_JSON 조회를 생략함"}
+            conditions = map_conditions(args)
             return ToolResult(
                 status="empty", source_result_ids=[args.lot_result_id],
-                summary=(f"기간: {facts['period']}. 검사: {args.oper or '지정 안 함'}. 선택: {facts['selection']}. "
-                         f"{facts['skipped_reason']}."),
-                scope={"wafer_maps": facts, "filters": args.model_dump(mode="json"), "selected_lot_count": 0})
+                summary=f"{conditions} {facts['skipped_reason']}.",
+                scope={"applied_conditions": conditions, "wafer_maps": facts, "filters": args.model_dump(mode="json"),
+                       "selected_lot_count": 0})
         result = await _run_maps(args.model_copy(update={"lot_ids": lots}), source_id)
         result.source_result_ids = [args.lot_result_id]
         result.scope["selected_lot_count"] = len(lots)
diff --git a/yield_addons/plugins/yield/tools/map_aggregate.py b/yield_addons/plugins/yield/tools/map_aggregate.py
index d91702714c..914c9f100d 100644
--- a/yield_addons/plugins/yield/tools/map_aggregate.py
+++ b/yield_addons/plugins/yield/tools/map_aggregate.py
@@ -174,7 +174,7 @@ def _summarize(rows, spec, patterns, source_result_id, *, lot_ids=(), wf_ids=(),
 def aggregate_wafer_maps(args, source_result_id='oracle:DF_BIN_JSON', *, spool_dir=None):
     from .load_wafer_maps import _connection, _configure_cursor, _filters, _load_symbol_patterns
     from .map_aggregate_plot import cummap_artifact
-    from .map_page_result import map_period, partial_reasons
+    from .map_page_result import map_conditions, map_period, partial_reasons
 
     with _connection() as connection, connection.cursor() as cursor:
         _configure_cursor(cursor)
@@ -193,11 +193,12 @@ def aggregate_wafer_maps(args, source_result_id='oracle:DF_BIN_JSON', *, spool_d
         result = _summarize((dict(zip(columns, values)) for values in cursor), args.aggregate, patterns,
                             source_result_id, lot_ids=args.lot_ids, wf_ids=args.wf_ids, matrix=matrix,
                             spool_dir=spool_dir)
-    period = map_period(args)
-    result.scope['map_aggregate'] = {'period': period, **result.scope['map_aggregate']}
+    conditions = map_conditions(args)
+    result.scope['applied_conditions'] = conditions
+    result.scope['map_aggregate'] = {'period': map_period(args), **result.scope['map_aggregate']}
     result.scope['filters'] = args.model_dump(mode='json', exclude={'max_measurements', 'max_dies', 'measurement_offset'})
     reasons = partial_reasons(result.scope['map_aggregate'])
-    result.summary = (f'기간: {period}. 검사: {args.oper or "지정 안 함"}. ' + result.summary
+    result.summary = (f'{conditions} {result.summary}'
                       + (' 부분 결과 이유: ' + '; '.join(reasons) + '.' if reasons else ''))
     tables = {t.table_id: t.rows for t in result.tables}
     if 'columns' not in matrix and tables['wafer_map_cells']:
diff --git a/yield_addons/plugins/yield/tools/map_page_result.py b/yield_addons/plugins/yield/tools/map_page_result.py
index 4e1426104a..66a8d08507 100644
--- a/yield_addons/plugins/yield/tools/map_page_result.py
+++ b/yield_addons/plugins/yield/tools/map_page_result.py
@@ -38,6 +38,12 @@ def map_selection(args):
     return "모집단(lot_cd·검사·기간)"
 
 
+def map_conditions(args):
+    """The filters a map call applied, in one line: every map summary starts with it."""
+    return (f"기간: {map_period(args)}. 검사: {args.oper or '지정 안 함'}. "
+            f"제품: {args.lot_cd or '지정 안 함'}. 선택: {map_selection(args)}.")
+
+
 def partial_reasons(facts):
     reasons = []
     if facts.get("scan_error"):
@@ -54,7 +60,7 @@ def partial_reasons(facts):
 
 
 def map_summary(args, facts, *, complete_scan=False, pages=1):
-    parts = [f"기간: {facts['period']}. 검사: {args.oper or '지정 안 함'}. 선택: {facts['selection']}."]
+    parts = [map_conditions(args)]
     if args.lot_result_id:
         matched = facts["matched_lot_count"]
         parts.append(f"확정 연결 키 lot_summary.lot_id = DF_BIN_JSON.LOT_ID. 전체 대상 {len(args.lot_ids)} LOT 중 "
diff --git a/yield_addons/plugins/yield/tools/types.py b/yield_addons/plugins/yield/tools/types.py
index a6917ef343..137d94dc91 100644
--- a/yield_addons/plugins/yield/tools/types.py
+++ b/yield_addons/plugins/yield/tools/types.py
@@ -5,7 +5,7 @@ from datetime import datetime, timedelta
 from typing import Annotated, Any
 from zoneinfo import ZoneInfo
 
-from pydantic import AfterValidator, BaseModel, ConfigDict, Field
+from pydantic import AfterValidator, BaseModel, ConfigDict, Field, WrapValidator
 
 
 EMPTY_RESULT_SUMMARY = "결과 0건"
@@ -13,6 +13,7 @@ WAFER_MAP_CONTRACT_VERSION = 'wafer-map-evidence/v1'
 PLANT_TIMEZONE = "Asia/Seoul"
 PLANT_TIME_RULE = ("A time without an offset is plant local time (KST, Asia/Seoul); "
                    "a time with an offset is converted to KST.")
+TIME_FORMAT_RULE = "Send ISO 8601 'YYYY-MM-DDTHH:MM:SS', e.g. '2026-12-06T07:00:00'. " + PLANT_TIME_RULE
 
 
 def plant_local(value: datetime) -> datetime:
@@ -22,7 +23,29 @@ def plant_local(value: datetime) -> datetime:
     return value.astimezone(ZoneInfo(PLANT_TIMEZONE)).replace(tzinfo=None)
 
 
-PlantTime = Annotated[datetime, AfterValidator(plant_local)]
+def _is_number(value) -> bool:
+    if isinstance(value, str):
+        try:
+            float(value)
+        except ValueError:
+            return False
+        return True
+    return isinstance(value, (int, float))
+
+
+def iso_time(value, handler):
+    """Refuse what is not an ISO time with the accepted format. pydantic reads a number such as 20261206 as a
+    unix timestamp, which silently queries 1970."""
+    if not _is_number(value):
+        try:
+            return handler(value)
+        except ValueError:
+            pass
+    raise ValueError(f"{value!r} is not a valid time. {TIME_FORMAT_RULE}")
+
+
+IsoTime = Annotated[datetime, WrapValidator(iso_time)]
+PlantTime = Annotated[IsoTime, AfterValidator(plant_local)]
 
 
 def check_period_order(start: datetime | None, end: datetime | None) -> None:
diff --git a/yield_addons/plugins/yield/tools/wads_reports.py b/yield_addons/plugins/yield/tools/wads_reports.py
index a01bae2dbf..6543872376 100644
--- a/yield_addons/plugins/yield/tools/wads_reports.py
+++ b/yield_addons/plugins/yield/tools/wads_reports.py
@@ -14,7 +14,7 @@ from pydantic import AfterValidator, Field, StringConstraints, model_validator
 
 from .query_db import _connection, _serialize
 from .registry import ToolResult, ToolSpec
-from .types import Contract, ResultTable, check_period_order, plant_local
+from .types import Contract, IsoTime, ResultTable, check_period_order, plant_local
 from .wads_html import has_content, report_text, sanitize_report_html
 
 MAX_REPORTS = 10
@@ -46,7 +46,7 @@ def _kst_wall_time(value: datetime) -> datetime:
     return plant_local(value)
 
 
-KstTime = Annotated[datetime, AfterValidator(_kst_wall_time)]
+KstTime = Annotated[IsoTime, AfterValidator(_kst_wall_time)]
 
 
 class WadsReportsInput(Contract):
diff --git a/yield_addons/tests/test_map_conditions.py b/yield_addons/tests/test_map_conditions.py
new file mode 100644
index 0000000000..4272c96f59
--- /dev/null
+++ b/yield_addons/tests/test_map_conditions.py
@@ -0,0 +1,44 @@
+"""Every load_wafer_maps path states the period, test, product and selection it applied, in one line."""
+import pytest
+
+from test_cummap_matrix import maps_db
+from test_yield_plugin import call, registered
+
+PERIOD = dict(start_time="2026-11-01T00:00:00", end_time="2026-11-03T00:00:00")
+PERIOD_TEXT = "기간: DF_BIN_JSON.END_TM [2026-11-01T00:00:00, 2026-11-03T00:00:00) KST. "
+ROWS = {"source": "legend", "field": "EQP_ID", "operation": "etch step"}
+PATHS = {
+    "raw by lot_ids": (dict(lot_ids=["LOTA"]), "lot_ids 1 LOT"),
+    "raw by wafer_groups": (dict(wafer_groups=[{"label": "g", "lot_id": "LOTA", "wf_ids": [1, 2]}]),
+                            "요청 LOT/wafer 2개"),
+    "aggregate by one axis": (dict(lot_ids=["LOTA"], aggregate={"matrix": {"rows": ROWS}}), "lot_ids 1 LOT"),
+    "two-axis matrix": (dict(lot_ids=["LOTA"], aggregate={"matrix": {
+        "rows": ROWS, "columns": {**ROWS, "field": "EQP_CH"}}}), "lot_ids 1 LOT"),
+}
+
+
+@pytest.mark.parametrize("path", PATHS)
+def test_summary_starts_with_the_applied_conditions(registered, maps_db, path):
+    selector, selection = PATHS[path]
+    out = call(registered, "load_wafer_maps", oper="PT1H TEST", lot_cd="4SS", **PERIOD, **selector)
+    assert out["status"] == "success", out
+    conditions = out["scope"]["applied_conditions"]
+    assert conditions.startswith(PERIOD_TEXT + "검사: PT1H TEST. 제품: 4SS. 선택: " + selection)
+    assert out["summary"].startswith(conditions)
+
+    out = call(registered, "load_wafer_maps", oper="PT1H TEST", **selector)
+    assert out["status"] == "success", out
+    conditions = out["scope"]["applied_conditions"]
+    assert "기간 제한 없음" in conditions and "제품: 지정 안 함" in conditions
+    assert out["summary"].startswith(conditions)
+
+
+def test_an_empty_lot_selection_states_the_conditions_too(registered, workdir):
+    history = call(registered, "query_lot_history", categories=["qtime_over"], **PERIOD)  # no such event
+    out = call(registered, "load_wafer_maps", lot_result_id=history["result_id"], oper="PT1H TEST", lot_cd="4SS",
+               **PERIOD)
+
+    assert out["status"] == "empty", out
+    conditions = out["scope"]["applied_conditions"]
+    assert conditions == PERIOD_TEXT + "검사: PT1H TEST. 제품: 4SS. 선택: LOT 이력 결과의 0 LOT (LOT 단위)."
+    assert out["summary"].startswith(conditions)
diff --git a/yield_addons/tests/test_run_tool.py b/yield_addons/tests/test_run_tool.py
index 874ca4e97a..1be0cf118d 100644
--- a/yield_addons/tests/test_run_tool.py
+++ b/yield_addons/tests/test_run_tool.py
@@ -10,8 +10,8 @@ from pathlib import Path
 
 import pytest
 
-from conftest import FakeOracle, load_plugin, plugin_module
-from test_yield_plugin import call, registered
+from conftest import FakeOracle, plugin_module
+from test_yield_plugin import RecordingContext, call, registered
 
 MAP_ARGS = {"lot_ids": ["LOTA"], "oper": "PT1H TEST", "render_maps": True}
 
@@ -45,6 +45,11 @@ def run(runner, capsys, *argv):
     return code, capsys.readouterr().out
 
 
+def command_in(text):
+    """The one-line command a model copies out of the note or the hint."""
+    return next(line for line in text.splitlines() if " --args " in line)
+
+
 def test_defaults_come_from_session_env_and_cwd(runner, registered, workdir, monkeypatch, capsys):
     history = call(registered, "query_lot_history", lot_ids=["LOTA", "LOTB"], categories=["fdc_alarm"])
     monkeypatch.chdir(workdir)
@@ -93,7 +98,7 @@ def test_failures_exit_nonzero_with_one_safe_message(runner, registered, workdir
     code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps({"lot_result_id": history["result_id"]}),
                     "--workdir", str(workdir), "--session-id", "another-session")
     assert code == 1
-    assert out == "status: error\nerror: PermissionError: result belongs to another session\n"
+    assert out == "status: error\nerror: PermissionError: result belongs to another session\nargs: inline\n"
 
     code, out = run(runner, capsys, "load_wafer_maps", "--args", "{not json", "--workdir", str(workdir))
     assert code == 2 and out.startswith("status: error\nerror: invalid tool arguments:") and "Traceback" not in out
@@ -117,41 +122,49 @@ class TimingOut(FakeOracle):
 
 
 def test_foreground_timeout_points_to_the_background_runner(runner, registered, workdir, monkeypatch, capsys):
-    plugin = load_plugin()
     monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection",
                         lambda: sqlite3.connect(":memory:", factory=TimingOut))
 
     error = call(registered, "load_wafer_maps", **MAP_ARGS)["error"]
     assert error.startswith("DPY-4024")
-    assert "background=true, notify=true" in error and plugin.runner_command("load_wafer_maps") in error
+    assert "background=true, notify=true" in error and json.loads(shlex.split(command_in(error))[-1]) == MAP_ARGS
 
     code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS), "--workdir", str(workdir))
     assert code == 1 and "DPY-4024" in out and "background=true" not in out
 
 
-def test_background_section_names_this_python_and_runner(registered):
-    section = registered.sections["yield.background"]
-    runner_path = Path(plugin_module("run_tool").__file__).resolve()
-    command = next(line for line in section.splitlines() if "--args-file" in line)
-    assert shlex.split(command) == [sys.executable, str(runner_path), "load_wafer_maps",
-                                    "--args-file", "yield_args_maps.json"]
-    assert "background=true, notify=true" in section
-    assert len(section) < 1000
-
+def test_background_command_carries_its_arguments(fake_db, workdir, tmp_path, monkeypatch):
+    """Both texts give one line that Hermes runs without an approval prompt (nobody answers it in the background)
+    and that bash hands to the runner with the exact JSON, whatever characters it holds."""
+    from tools.approval_detection import detect_dangerous_command, detect_hardline_command
 
-def test_runner_command_survives_spaces_and_shell_metacharacters(monkeypatch):
-    plugin = load_plugin()
-    python, script = "/opt/my python/$HOME/bin/python3", "/srv/yield `tools`/run_tool.py"
-    monkeypatch.setattr(sys, "executable", python)
-    monkeypatch.setattr(plugin, "RUNNER", Path(script))
-    want = [python, script, "load_wafer_maps", "--args-file", "yield_args_maps.json"]
-
-    command = plugin.runner_command("load_wafer_maps")
-    assert shlex.split(command) == want
-    assert command in plugin.background_note().splitlines()
-    # What bash (the terminal tool's shell) actually hands the program as argv.
-    echoed = subprocess.run(["bash", "-c", "printf '%s\\0' " + command], capture_output=True, check=True).stdout
-    assert echoed.decode().split("\0")[:-1] == want
+    folder = tmp_path / "my python $HOME `x`"
+    folder.mkdir()
+    program = folder / "python3"  # prints its argv
+    program.write_text("#!/bin/sh\nprintf '%s\\0' \"$0\" \"$@\"\n", encoding="utf-8")
+    program.chmod(0o755)
+    monkeypatch.setattr(sys, "executable", str(program))
+    ctx = RecordingContext()
+    fake_db.register(ctx)
+    monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection",
+                        lambda: sqlite3.connect(":memory:", factory=TimingOut))
+    args = {**MAP_ARGS, "map_label": '4SA\'s "A" $HOME `id` 저번주', "start_time": "2026-12-06T07:00:00"}
+    section, hint = ctx.sections["yield.background"], call(ctx, "load_wafer_maps", **args)["error"]
+    args_json = json.dumps(args, ensure_ascii=False)
+    # The model fills in only the JSON, with the apostrophe escape the note gives.
+    escape = "'\"'\"'"
+    assert escape in section
+    from_section = command_in(section).replace("<JSON 인자>", args_json.replace("'", escape))
+
+    want = [str(program), str(Path(plugin_module("run_tool").__file__).resolve()), "load_wafer_maps", "--args",
+            args_json]
+    for command in (from_section, command_in(hint)):
+        received = subprocess.run(["bash", "-c", command], capture_output=True, check=True).stdout.decode("utf-8")
+        assert received.split("\0")[:-1] == want
+        assert detect_dangerous_command(command) == (False, None, None)
+        assert detect_hardline_command(command) == (False, None)
+    assert "--args-file" not in section + hint
+    assert "background=true, notify=true" in section and len(section) < 1000
 
 
 def test_later_page_timeout_in_the_foreground_adds_the_background_hint(runner, registered, workdir, monkeypatch,
@@ -171,7 +184,7 @@ def test_later_page_timeout_in_the_foreground_adds_the_background_hint(runner, r
     result = call(registered, "load_wafer_maps", **MAP_ARGS)
     assert result["status"] == "partial"
     assert result["scope"]["wafer_maps"]["scan_error"].startswith("DPY-4024")
-    assert load_plugin().runner_command("load_wafer_maps") in result["background_hint"]
+    assert json.loads(shlex.split(command_in(result["background_hint"]))[-1]) == MAP_ARGS
 
     code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS), "--workdir", str(workdir))
     assert code == 0 and "status: partial" in out and "background=true" not in out
@@ -185,3 +198,118 @@ def test_script_prints_utf8_whatever_the_console_encoding(tmp_path):
                            "--args-file", str(missing)], capture_output=True, env=env, cwd=tmp_path, check=False)
     assert done.returncode == 2, done.stderr
     assert str(missing) in done.stdout.decode("utf-8")
+
+
+def test_script_reads_utf8_arguments_whatever_the_console_encoding(tmp_path):
+    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}
+    env["PYTHONIOENCODING"] = "cp1252"
+    # "없는_인자" is refused by name before any query, so the output shows how stdin was decoded.
+    done = subprocess.run([sys.executable, plugin_module("run_tool").__file__, "load_wafer_maps", "--args-json", "-"],
+                          input='{"없는_인자": 1}'.encode(), capture_output=True, env=env, cwd=tmp_path, check=False)
+    assert done.returncode == 1, done.stderr
+    assert "없는_인자" in done.stdout.decode("utf-8")
+
+
+# --- --args-file: every conversation of one employee shares the workspace and the Hermes scratch directory ---
+
+NAME = "yield_args_maps.json"
+ARGS_A = {"lot_ids": ["LOTA"], "oper": "PT1H TEST", "render_maps": True, "map_label": "JOB-A",
+          "start_time": "2026-11-01T00:00:00", "end_time": "2026-11-02T00:00:00"}
+ARGS_B = {"lot_ids": ["LOTB"], "oper": "PT1H TEST", "render_maps": True, "map_label": "JOB-B",
+          "start_time": "2026-11-02T00:00:00", "end_time": "2026-11-03T00:00:00"}
+
+
+@pytest.fixture
+def folders(runner, registered, workdir, tmp_path, monkeypatch):
+    """The runner's cwd and the scratch directory of its HERMES_HOME."""
+    scratch = tmp_path / "home" / "cache" / "scratch"
+    scratch.mkdir(parents=True)
+    monkeypatch.setenv("HERMES_HOME", str(tmp_path / "home"))
+    monkeypatch.chdir(workdir)
+    return {"cwd": workdir.resolve(), "scratch": scratch.resolve()}
+
+
+def write_args(folder, args):
+    path = folder / NAME
+    path.write_text(json.dumps(args), encoding="utf-8")
+    return path
+
+
+def test_bare_name_never_runs_the_leftover_of_another_conversation(runner, folders, connections, capsys):
+    leftover, mine = write_args(folders["cwd"], ARGS_A), write_args(folders["scratch"], ARGS_B)
+    before = leftover.read_bytes(), mine.read_bytes()
+
+    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
+    assert code == 2, out
+    assert str(leftover) in out and str(mine) in out
+    assert not (folders["cwd"] / "yield_results").exists() and connections == []
+    assert (leftover.read_bytes(), mine.read_bytes()) == before
+
+    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", str(mine))
+    assert code == 0, out
+    assert "JOB-B" in out and "JOB-A" not in out and f"args: file {mine}" in out.splitlines()
+    applied = next(line for line in out.splitlines() if line.startswith("applied: "))
+    assert "[2026-11-02T00:00:00, 2026-11-03T00:00:00)" in applied
+
+
+@pytest.mark.parametrize("place", ["cwd", "scratch"])
+def test_relative_args_file_with_one_match_runs_it(runner, folders, capsys, place):
+    path = write_args(folders[place], ARGS_B)
+    for _ in range(2):  # the file stays, so the same command can run again
+        code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
+        assert code == 0, out
+        assert "JOB-B" in out and f"args: file {path}" in out.splitlines() and path.is_file()
+
+
+def test_same_named_files_with_equal_content_run(runner, folders, capsys):
+    write_args(folders["cwd"], ARGS_B)
+    write_args(folders["scratch"], ARGS_B)
+    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
+    assert code == 0, out
+    assert "JOB-B" in out and len(list((folders["cwd"] / "yield_results").iterdir())) == 1
+
+
+def test_missing_relative_args_file_names_every_path_checked(runner, folders, monkeypatch, capsys):
+    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
+    assert code == 2 and str(folders["cwd"] / NAME) in out and str(folders["scratch"] / NAME) in out
+
+    monkeypatch.delenv("HERMES_HOME")
+    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
+    assert code == 2 and str(folders["cwd"] / NAME) in out and "scratch" not in out
+    write_args(folders["cwd"], ARGS_B)
+    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
+    assert code == 0 and "JOB-B" in out
+
+
+def test_absolute_args_file_ignores_same_named_files(runner, folders, tmp_path, capsys):
+    write_args(folders["cwd"], ARGS_A)
+    third = tmp_path / "third"
+    third.mkdir()
+    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", str(write_args(third, ARGS_B)))
+    assert code == 0 and "JOB-B" in out and "JOB-A" not in out
+
+
+def test_scratch_dir_matches_hermes(runner, folders, capsys):
+    from hermes_constants import get_scratch_dir
+
+    path = write_args(get_scratch_dir(prune=False), ARGS_B)
+    code, out = run(runner, capsys, "load_wafer_maps", "--args-file", NAME)
+    assert code == 0 and f"args: file {path.resolve()}" in out.splitlines()
+
+
+def test_report_tail_states_applied_conditions(runner, folders, capsys):
+    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps({**ARGS_B, "lot_cd": "4SS"}))
+    assert code == 0 and len(out) < 2000, out
+    args, applied, result_dir = out.splitlines()[-3:]
+    assert args == "args: inline" and result_dir.startswith("result_dir: ")
+    assert applied.startswith("applied: 기간: DF_BIN_JSON.END_TM [2026-11-02T00:00:00, 2026-11-03T00:00:00) KST. "
+                              "검사: PT1H TEST. 제품: 4SS. 선택: lot_ids 1 LOT")
+
+    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps(MAP_ARGS))
+    assert code == 0 and out.splitlines()[-2].startswith("applied: 기간: 기간 제한 없음")
+
+
+def test_invalid_time_in_background_run_is_refused_with_the_fix(runner, folders, connections, capsys):
+    code, out = run(runner, capsys, "load_wafer_maps", "--args", json.dumps({**ARGS_B, "start_time": "2026/12/06"}))
+    assert code == 1 and "start_time" in out and "YYYY-MM-DDTHH:MM:SS" in out
+    assert not (folders["cwd"] / "yield_results").exists() and connections == []
diff --git a/yield_addons/tests/test_time_arguments.py b/yield_addons/tests/test_time_arguments.py
new file mode 100644
index 0000000000..205f21c856
--- /dev/null
+++ b/yield_addons/tests/test_time_arguments.py
@@ -0,0 +1,47 @@
+"""Every start_time/end_time argument: an unreadable value is refused with the accepted format, before any query."""
+import pytest
+
+from test_run_tool import connections
+from test_yield_plugin import call, registered
+
+END = "2026-12-07T00:00:00"
+CALLS = {
+    "load_wafer_maps": dict(lot_ids=["LOTA"], oper="PT1H TEST"),
+    "query_lot_history": dict(lot_ids=["LOTA"], categories=["fdc_alarm"]),
+    "get_wads_reports": dict(lot_cd="4SS"),
+}
+
+
+# pydantic alone reads the last three as unix timestamps, i.e. a period in 1970.
+@pytest.mark.parametrize("value", ["2026/12/06", "12월 6일", 20261206, "20261206", 20261206.0])
+@pytest.mark.parametrize("tool", CALLS)
+def test_invalid_time_is_refused_with_the_accepted_format(registered, workdir, connections, tool, value):
+    out = call(registered, tool, **CALLS[tool], start_time=value, end_time=END)
+
+    assert out["status"] == "error" and out["error_type"] == "ValidationError"
+    error = out["error"]
+    assert "start_time: " in error and repr(value) in error and "YYYY-MM-DDTHH:MM:SS" in error
+    assert "end_time: " not in error and "errors.pydantic.dev" not in error
+    assert "resend every other argument unchanged" in error
+    assert connections == []
+
+
+@pytest.mark.parametrize("value, kst", [
+    ("2026-12-06", "2026-12-06T00:00:00"),
+    ("2026-12-06T07:00:00", "2026-12-06T07:00:00"),
+    ("2026-12-06 07:00:00", "2026-12-06T07:00:00"),
+    ("2026-12-06T07:00:00+09:00", "2026-12-06T07:00:00"),
+    ("2026-12-05T22:00:00Z", "2026-12-06T07:00:00"),
+])
+def test_accepted_forms_are_read_as_kst(registered, workdir, value, kst):
+    out = call(registered, "load_wafer_maps", **CALLS["load_wafer_maps"], start_time=value, end_time=END)
+
+    assert out["status"] == "empty", out
+    assert out["scope"]["filters"]["start_time"] == kst
+
+
+def test_the_resend_rule_survives_a_long_list_of_errors(registered, workdir):
+    out = call(registered, "load_wafer_maps", **{f"unknown_{i}": "x" * 100 for i in range(30)})
+
+    assert "unknown_0: " in out["error"] and len(out["error"]) <= 1000
+    assert out["error"].endswith("Do not drop an argument to get past this error.")
----- 차이 끝 -----

할 일:
1. 읽기만: 수정 12개가 원본 부모(d871624135, WK-S27 을 마친 내용)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. <클론 폴더>에 커밋이 없으면 위 차이의 '-' 줄과 앞뒤 줄이 사내 파일에 그대로 있는지로 비교합니다. 신규 2개와 같은 이름의 파일이 사내에 이미 있으면 덮어쓰지 말고 질문(WKQ)으로 올리고 멈추십시오.
   이어서 다음을 적으십시오.
   - 사내 엔진의 hermes_constants.py 에 get_scratch_dir 이 있고 <HERMES_HOME>/cache/scratch 를 돌려주는지. 다르면 실행기의 경로를 짐작해 바꾸지 말고 질문(WKQ)으로 올리십시오.
   - 사번 dashboard 를 띄우는 곳(router.py 또는 게이트웨이)이 HERMES_HOME 을 넣는지. 없으면 실행기는 현재 폴더만 찾습니다.
   - 사내에서 더한 지침, 스킬, 코드에 yield_args_maps.json 이 남아 있는지(<HERMES 루트>/yield_addons 에서 Select-String -SimpleMatch). 있으면 파일:줄을 적습니다.
2. 적용: 부모와 같은 파일은 <클론 폴더>의 23fb4c51e9 버전 내용으로 바꾸고, 신규 2개는 그대로 복사하십시오. <클론 폴더>에 커밋이 없으면 위 차이를 옮깁니다. 부모와 다른 파일은 차이만 손으로 옮기고 사내 수정은 살리십시오. 사내에서 더한 도구에 시각 인자가 있으면 고치지 말고 이름과 파일:줄을 질문(WKQ)으로 올리십시오. 위 목록 밖 파일은 고치지 않습니다.
3. 남은 참조 확인(Select-String -SimpleMatch):
   - plugins/yield/__init__.py 에 "ARGS_FILE_EXAMPLE", "yield_args_maps.json", "--args-file" 이 없고 "--args" 가 있어야 합니다.
   - run_tool.py 에 "read_args_file" 과 "applied: ", tools/types.py 에 "IsoTime", tools/map_page_result.py 에 "def map_conditions" 가 있어야 합니다.
   - plugins 아래 .py 에 "YIELD_ARGS" 가 없어야 합니다(버린 heredoc 방식).
4. 테스트(<HERMES 루트>에서):
   & $PY -m pytest yield_addons/tests/test_run_tool.py yield_addons/tests/test_map_conditions.py yield_addons/tests/test_time_arguments.py -q -p no:cacheprovider -rs   (원본 기준 44 passed)
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 414 passed, 2 skipped. 사내에서는 WK-S27 뒤 대비 새 실패 0)
   test_background_command_carries_its_arguments 는 bash 를 씁니다. Windows 에 Git Bash 가 없어 실패하면 테스트를 고치지 말고 오류 분류를 적은 뒤 질문(WKQ)으로 올리십시오. 원본은 Windows 에서 돌려 보지 않았습니다.
5. 동작 확인(라우터와 시험 사번 dashboard 를 새로 띄운 뒤 새 대화에서):
   - 대화 두 개를 열어 한쪽에 "저번주 <제품> PT1H 맵 보여줘", 다른 쪽에 "12월 27일 fabout 자재 맵 보여줘" 를 거의 동시에 묻습니다. 데이터가 없으면 날짜와 제품을 바꿉니다.
   - 백그라운드로 돌았으면 terminal 호출의 command 가 --args '<JSON>' 한 줄인지, 승인 카드 없이 시작했는지. --args "$(cat 파일)" 이면 위 한계대로 적고 파일이 이번 대화의 것인지 봅니다.
   - 완료 알림 끝의 applied: 줄과 화면에 나온 맵의 기간·검사가 각 질문과 맞는지. 두 대화의 맵이 섞이지 않는지.
   - 백그라운드로 돌지 않았으면 "대상 아님"으로 적고 더 많은 LOT 으로 다시 묻습니다.
   원본 확인 결과(2026-12-31): 두 질문을 동시에 했습니다. "저번주 4SA PT1H" 는 --args 한 줄로 시작해 요청 376장 중 351장의 맵을 그렸고, 나머지 25장은 정확히 일치하는 맵이 없었습니다. fabout 질문은 --args "$(cat <scratch 의 절대 경로>)" 로 PT1H, PT1C 를 이어 돌렸고 PT1H 는 요청 96장 중 84장을 그렸습니다. 두 작업 모두 종료 코드 0 이었고 기간이 섞이지 않았습니다.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 함께 확인합니다.
6. WEEK_PROGRESS.md 에 결과(1번 같음/다름과 확인 항목, 고친 파일, 3번 참조, 테스트 passed/failed/skipped 수, 5번 확인 결과, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

재시작:
- 라우터와 사번 dashboard 를 모두 다시 시작해야 반영됩니다. 백그라운드 안내는 시스템 프롬프트에 있어 새 대화부터 바뀝니다. 재시작 전에 시작한 대화는 옛 안내대로 파일을 쓸 수 있습니다. 그래도 상대 이름이 겹치면 새 실행기가 거절합니다. 끄는 방법과 옛 프로세스 확인은 WK-S24 의 "재시작"과 같습니다. 운영 재시작은 배포(WK-S8)에서 합니다.
하지 말 것: 백엔드 전체 갱신·교체, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, heredoc 방식으로 바꾸기, Hermes 승인·명령 길이 검사 고치거나 피하기, 사번 폴더의 인자 파일 지우기, 자정 기준 도구에 07시 기준 넣기(WK-S25 참고), 테스트 지우기·skip 조건 바꾸기, 비밀값 출력.
````

### WK-S29. 설정 화면 레이아웃과 여백 정리 (원본 fc44a7f83f, 2027-01-02 추가)

```text
WK-S29 를 하십시오. 설정 창의 배치, 여백, 색만 다시 그리는 화면 변경입니다. 원본 커밋은 fc44a7f83f(부모 bd17dbc300) 하나이고, 백엔드 변경은 없습니다. WK-S28 까지 끝나 있어야 합니다.
대상은 <사내 저장소>(내 레포)입니다. <클론 폴더>는 내가 새로 받아 둔 원본 저장소(브랜치 yield/original-plus-tools)이고 읽기 전용 참고용입니다. <클론 폴더>를 고치거나 새로 clone 하지 마십시오. dist 를 뺀 차이 전체가 아래에 있으므로 <클론 폴더>에 이 커밋이 없어도 진행할 수 있습니다.
화면 폴더(harness_console)는 WK-S26 과 같은 예외로, 이 단계에 한해 아래 목록의 src 파일 4개와 dist 만 바꿉니다. WK-S23 과 WK-S26 의 화면 쪽을 하지 않았으면(웹 화면 폴더 없음, 다른 dist 사용) 이 단계 전체를 "해당 없음"으로 적고 멈추십시오.

바뀌지 않는 것:
- 동작, 버튼과 항목의 이름, 안내 문구, 저장하는 값, API 요청은 그대로입니다. 설정 창의 크기(최대 780x560)와 분류 7개의 이름·순서도 같습니다.
- 새 패키지는 없습니다. 아이콘은 이미 쓰고 있는 lucide-react 에서 가져옵니다(원본 lock 0.468.0). package.json 과 package-lock.json 은 바뀌지 않습니다.

바뀐 모양(원본 기준):
- 색: 밝은 흑백입니다. 파란색은 쓰지 않습니다. 고른 항목은 회색 바탕이나 검은 표시로 나타냅니다. 오류 문구의 붉은색(#a3343f)은 전과 같습니다. 색 값은 .settings-dialog 의 CSS 변수(--ink, --line, --soft, --active 등)로 모았습니다.
- 머리글과 바닥글: 높이를 52px 로 줄였습니다. 왼쪽 분류 칸은 창 위에서 아래까지 옅은 회색이고, "닫기"는 오른쪽 칸 아래에 있습니다.
- 분류 메뉴: 이름 앞에 Lucide 아이콘이 붙습니다. 고른 분류는 연한 회색 바탕입니다. "학습 승인"의 대기 건수 배지는 전과 같이 검은 바탕에 흰 글자입니다.
- 말투: 항목마다 따로 있던 테두리를 없애고 목록 하나로 묶었습니다. 이름과 설명이 한 줄에 나란히 나오고, 고른 줄은 회색 바탕입니다. Choices 에 look="lines" 를 더해 그립니다.
- 묶음: 관련 설정을 테두리 하나 안에 줄로 모읍니다(SettingsGroup). 생각 과정 보기, 기본 모델(고를 모델이 하나일 때), 기억, 자동 학습 제안, 대화가 대상입니다.
- 작업 위임: 1~5 버튼이 설명 아래에서 오른쪽으로 옮겨 갔습니다.
- 개인 지침: 입력칸의 처음 높이가 6줄에서 3줄로 줄었습니다. 아래로 끌어 늘리는 것은 그대로 됩니다. 글자 수와 "저장"은 입력칸 테두리 안에 있습니다.
- 학습 승인 카드: 제안마다 카드 하나입니다. 스킬 이름이 한 줄을 차지하고, 맨 아래 한 줄에 왼쪽부터 "내용 보기", "거절", "승인"이 있습니다. 한 번 더 묻는 문구와 "취소"도 이 줄에 나옵니다. 칸이 좁으면 줄이 바뀝니다. 내용을 펼치면 아래 줄의 위쪽에 나옵니다.
- 모바일(폭 620px 이하): 분류가 가로 한 줄이 되고 아이콘은 숨깁니다. 고른 분류가 화면 밖에 있으면 보이는 곳까지 줄이 저절로 움직입니다(showTab). "웨이퍼 맵 보기" 카드는 그림이 왼쪽, 글이 오른쪽인 가로 카드입니다. 작업 위임 버튼은 설명 아래에서 폭을 채웁니다.

고치지 말 것(이미 알고 있는 데이터 상태. 이 단계의 결함이 아님):
- 작업 위임 값이 10 인 사번 홈이 있습니다. 고를 수 있는 값은 1~5 라서 아무것도 선택되지 않고 "현재 값 10. 1~5 중에서 고르면 바뀌어요."가 나옵니다. 값을 바꾸거나 선택지를 늘리지 마십시오.
- 승인 대기 제안 가운데 patch 가 지금 스킬 파일과 맞지 않아 적용에 실패하는 것이 있습니다. 제안을 고치거나 지우지 말고, 화면을 확인하려고 승인·거절하지도 마십시오.

테스트 변경 1개(Settings.test.tsx 178번째 줄):
- 전: findByText(/현재 값 10/). 후: 글 전체가 /현재 값 10/ 에 맞는 P 요소를 찾습니다.
- 이유: 숫자를 굵게 하려고 10 을 <b> 로 감쌌습니다. findByText 의 기본 방식은 요소에 바로 든 글자만 보므로, <b> 안의 10 이 빠져 <p> 를 찾지 못합니다. 화면에 보이는 문장과 검사하는 내용은 같습니다. 다른 기대값은 고치지 않았습니다.

바뀐 파일(git show --name-status --no-renames fc44a7f83f 로 확인. dist 를 빼고 4개, 모두 수정):
- <HERMES 루트>/yield_addons/yagent_frontend/harness_console/src/web/: Settings.css, Settings.test.tsx, Settings.tsx, settings-controls.tsx
- 화면 dist: harness_console/dist (다시 빌드한 결과. assets 의 해시 파일 72개가 새 이름으로 바뀌고 index.html 이 수정됨)

원본 차이(git show --no-renames fc44a7f83f --format= -- yield_addons ':(exclude)yield_addons/yagent_frontend/harness_console/dist' 의 출력 그대로. "차이 시작"과 "차이 끝" 줄은 차이가 아님. dist 는 뺌):
----- 차이 시작 -----
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/Settings.css b/yield_addons/yagent_frontend/harness_console/src/web/Settings.css
index 19e5025d52..45ab3aa21a 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/Settings.css
+++ b/yield_addons/yagent_frontend/harness_console/src/web/Settings.css
@@ -1,99 +1,143 @@
 .settings-overlay { position:fixed; inset:0; z-index:120; background:#18181b52; -webkit-app-region:no-drag; }
 .settings-dialog {
- position:fixed; inset:0; z-index:121; margin:auto; display:flex; flex-direction:column; overflow:hidden;
+ --ink:#18181b; --ink-2:#56565c; --ink-3:#6b6b72; --line:#e4e4e7; --line-strong:#c9c9ce; --rail:#f7f7f8; --soft:#f4f4f5; --active:#e9e9eb; --rail-width:184px;
+ position:fixed; inset:0; z-index:121; margin:auto; display:grid; grid-template:52px minmax(0,1fr) 52px / var(--rail-width) minmax(0,1fr); overflow:hidden;
  width:min(780px,calc(100% - 32px)); height:min(560px,calc(100% - 32px));
- border:1px solid #e6e6e6; border-radius:16px; background:#fff; color:#18181b; box-shadow:0 24px 64px #18181b2e;
- font-family:var(--hermes-system-font); font-size:var(--yagent-font-ui); line-height:1.5; letter-spacing:-.01em; word-break:keep-all; -webkit-app-region:no-drag;
+ border-radius:16px; background:linear-gradient(90deg,var(--rail) var(--rail-width),#fff 0); color:var(--ink); box-shadow:0 0 0 1px #18181b14,0 24px 64px #18181b2e;
+ font-family:var(--hermes-system-font); font-size:var(--yagent-font-ui); line-height:20px; letter-spacing:-.01em; word-break:keep-all; -webkit-app-region:no-drag;
 }
 .settings-dialog:focus { outline:none; }
-.settings-dialog :is(button,select,textarea):focus-visible, .settings-choices label:has(input:focus-visible) { outline:2px solid #18181b; outline-offset:2px; }
-.settings-dialog > header { display:flex; flex:none; align-items:center; justify-content:space-between; padding:18px 20px 18px 28px; border-bottom:1px solid #e6e6e6; }
-.settings-dialog > header h2 { margin:0; font-size:18px; font-weight:650; }
-.settings-close { display:grid; place-items:center; width:32px; height:32px; border-radius:8px; color:#3f3f46; }
-.settings-close:hover { background:#f4f4f5; }
-.settings-dialog > footer { display:flex; flex:none; justify-content:flex-end; padding:14px 28px; border-top:1px solid #e6e6e6; }
-.settings-body { display:flex; flex:1; min-height:0; }
-.settings-body > nav { display:flex; flex:none; flex-direction:column; gap:2px; width:168px; padding:16px 12px; overflow:auto; border-right:1px solid #e6e6e6; }
-.settings-body > nav button { display:flex; flex:none; align-items:center; gap:8px; padding:7px 12px; border-radius:8px; text-align:left; color:#52525b; }
-.settings-body > nav button:hover { background:#f4f4f5; }
-.settings-body > nav button[aria-current] { background:#ececee; color:#18181b; font-weight:620; }
-.settings-pane { flex:1; min-width:0; padding:8px 28px 24px; overflow:auto; }
+.settings-dialog :is(button,select,textarea,pre):focus-visible, .settings-choices label:has(input:focus-visible) { outline:2px solid var(--ink); outline-offset:2px; }
+.settings-dialog > header { grid-column:1/-1; display:flex; align-items:center; justify-content:space-between; padding:0 16px 0 20px; }
+.settings-dialog > header h2 { margin:0; font-size:16px; font-weight:600; }
+.settings-close { display:grid; place-items:center; width:32px; height:32px; border-radius:8px; color:var(--ink-2); }
+.settings-close:hover { background:var(--soft); color:var(--ink); }
+.settings-dialog > footer { grid-column:2; display:flex; align-items:center; justify-content:flex-end; padding:0 24px; border-top:1px solid var(--line); }
+.settings-body { display:contents; }
+.settings-body > nav { display:flex; flex-direction:column; gap:2px; padding:4px 8px; overflow:auto; scrollbar-width:none; }
+.settings-body > nav button { display:flex; flex:none; align-items:center; gap:8px; height:34px; padding:0 8px 0 12px; border-radius:8px; color:var(--ink-2); font-weight:500; text-align:left; white-space:nowrap; }
+.settings-body > nav svg { flex:none; color:var(--ink-3); }
+.settings-body > nav button:hover { background:#efeff1; }
+.settings-body > nav button[aria-current] { background:var(--active); }
+.settings-body > nav button[aria-current], .settings-body > nav button[aria-current] svg { color:var(--ink); }
+.settings-pane { min-width:0; padding:4px 24px 16px; overflow:auto; scrollbar-width:thin; scrollbar-color:#d4d4d8 transparent; }
 
-.settings-item { padding:18px 0; }
-.settings-item + .settings-item { border-top:1px solid #ededee; }
 .settings-item-head { display:flex; flex-wrap:wrap; align-items:center; gap:4px 8px; }
-.settings-item-head h3 { margin:0; font-size:var(--yagent-font-ui); font-weight:650; }
-.settings-timing { padding:1px 8px; border:1px solid #d4d4d8; border-radius:999px; color:#71717a; font-size:11px; white-space:nowrap; }
-.settings-timing[data-timing="now"] { border-color:#ececee; background:#ececee; color:#3f3f46; }
-.settings-hint { margin:4px 0 0; color:#71717a; font-size:var(--yagent-font-caption); }
-.settings-error { margin:8px 0 0; color:#a3343f; font-size:var(--yagent-font-caption); }
+.settings-item-head h3 { margin:0; font-size:var(--yagent-font-ui); font-weight:600; }
+.settings-timing, .settings-chip { padding:0 6px; border-radius:4px; font-size:11px; font-weight:500; line-height:18px; white-space:nowrap; }
+.settings-timing { background:var(--soft); color:var(--ink-3); }
+.settings-timing[data-timing="now"], .settings-chip { background:var(--active); color:var(--ink); }
+.settings-hint { margin:4px 0 0; color:var(--ink-2); font-size:13px; line-height:18px; text-wrap:pretty; }
+.settings-hint b { color:var(--ink); font-weight:600; }
+.settings-error { margin:4px 0 0; color:#a3343f; font-size:13px; line-height:18px; }
 .settings-error button { text-decoration:underline; }
-.settings-warning { margin:12px 0 0; padding:9px 12px; border:1px solid #18181b; border-radius:8px; font-size:var(--yagent-font-caption); }
-.settings-readonly { margin:12px 0 0; padding:10px 14px; border:1px solid #e6e6e6; border-radius:10px; overflow-wrap:anywhere; }
-.settings-readonly strong { font-weight:620; }
-.settings-readonly span { color:#71717a; font-size:var(--yagent-font-caption); }
+.settings-warning { margin:8px 0 0; padding:9px 12px; border:1px solid var(--ink); border-radius:8px; font-size:13px; line-height:18px; }
+.settings-model { margin:8px 0 0; color:var(--ink-2); font-size:13px; overflow-wrap:anywhere; }
+.settings-model strong { color:var(--ink); font-size:16px; font-weight:600; }
+.settings-pane > * + * { margin-top:24px; }
 
-.settings-toggle { display:flex; align-items:center; justify-content:space-between; gap:20px; }
-.settings-switch { position:relative; flex:none; width:38px; height:22px; border-radius:999px; background:#d4d4d8; transition:background 150ms ease; }
-.settings-switch::after { content:""; position:absolute; inset:3px auto auto 3px; width:16px; height:16px; border-radius:50%; background:#fff; transition:transform 150ms ease; }
-.settings-switch[aria-checked="true"] { background:#18181b; }
+.settings-group { border:1px solid var(--line); border-radius:12px; background:#fff; }
+.settings-group > * + * { border-top:1px solid var(--line); }
+.settings-group > .settings-item { padding:12px 16px; }
+.settings-group > p { margin:0; padding:12px 16px; }
+.settings-split { display:flex; align-items:center; justify-content:space-between; gap:24px; }
+.settings-switch { position:relative; flex:none; width:36px; height:20px; border-radius:999px; background:var(--line-strong); transition:background 150ms ease; }
+.settings-switch::after { content:""; position:absolute; inset:2px auto auto 2px; width:16px; height:16px; border-radius:50%; background:#fff; transition:transform 150ms ease; }
+.settings-switch[aria-checked="true"] { background:var(--ink); }
 .settings-switch[aria-checked="true"]::after { transform:translateX(16px); }
 
-.settings-choices { display:grid; gap:8px; margin-top:12px; }
+.settings-choices { margin-top:8px; }
 .settings-choices label { position:relative; cursor:pointer; }
 .settings-choices input { position:absolute; width:1px; height:1px; margin:0; opacity:0; }
-.settings-choice-text strong { display:block; font-weight:600; overflow-wrap:anywhere; }
-.settings-choice-text small { display:block; color:#71717a; font-size:var(--yagent-font-caption); }
-.settings-choice-mark { display:grid; flex:none; place-items:center; width:18px; height:18px; border:1px solid #d4d4d8; border-radius:50%; color:transparent; }
-:checked ~ .settings-choice-mark { border-color:#18181b; background:#18181b; color:#fff; }
-.settings-rows label, .settings-cards label { border:1px solid #e6e6e6; border-radius:10px; background:#fff; }
-:is(.settings-rows, .settings-cards) label:hover { border-color:#a1a1aa; }
-:is(.settings-rows, .settings-cards) label:has(:checked) { border-color:#18181b; box-shadow:inset 0 0 0 1px #18181b; }
-.settings-rows label { display:flex; align-items:center; justify-content:space-between; gap:12px; padding:9px 14px; }
-.settings-cards { grid-template-columns:1fr 1fr; gap:14px; }
-.settings-cards label { display:grid; grid-template-columns:1fr auto; gap:12px 8px; padding:12px 12px 14px; }
-.settings-cards svg:not(.settings-choice-mark svg) { grid-column:1/-1; display:block; width:100%; height:auto; }
-.settings-segments { display:inline-flex; gap:2px; padding:3px; border:1px solid #e6e6e6; border-radius:10px; background:#f4f4f5; }
-.settings-segments label { min-width:44px; padding:4px 12px; border-radius:7px; text-align:center; }
-.settings-segments label:has(:checked) { background:#18181b; color:#fff; }
+.settings-choice-text { display:grid; gap:2px; }
+.settings-choice-text strong { font-weight:500; overflow-wrap:anywhere; }
+.settings-choices label:has(:checked) strong { font-weight:600; }
+.settings-choice-text small { color:var(--ink-2); font-size:13px; line-height:18px; }
+.settings-choice-mark { display:grid; flex:none; place-items:center; width:18px; height:18px; border:1px solid var(--line-strong); border-radius:50%; color:transparent; }
+:checked ~ .settings-choice-mark { border-color:var(--ink); background:var(--ink); color:#fff; }
+:is(.settings-rows, .settings-lines) { border:1px solid var(--line); border-radius:12px; }
+:is(.settings-rows, .settings-lines) label { display:grid; grid-template-columns:1fr 18px; align-items:center; gap:12px; min-height:40px; padding:0 16px; }
+:is(.settings-rows, .settings-lines) label + label { border-top:1px solid var(--line); }
+:is(.settings-rows, .settings-lines) label:first-child { border-radius:11px 11px 0 0; }
+:is(.settings-rows, .settings-lines) label:last-child { border-radius:0 0 11px 11px; }
+:is(.settings-rows, .settings-lines) label:hover { background:#fafafa; }
+:is(.settings-rows, .settings-lines) label:has(:checked) { background:var(--soft); }
+:is(.settings-rows, .settings-lines) label:has(input:focus-visible) { outline-offset:-2px; }
+.settings-rows label { padding-block:12px; }
+.settings-lines .settings-choice-text { grid-template-columns:136px 1fr; align-items:baseline; gap:0; }
+.settings-cards { display:grid; grid-template-columns:1fr 1fr; gap:12px; }
+.settings-cards label { display:grid; grid-template-columns:1fr 18px; align-items:start; align-content:start; gap:12px 8px; padding:0 12px 12px; overflow:hidden; border:1px solid var(--line); border-radius:12px; }
+.settings-cards label:hover { border-color:var(--line-strong); }
+.settings-cards label:has(:checked) { border-color:var(--ink); }
+.settings-cards small { font-size:var(--yagent-font-caption); }
+.settings-choice-art { grid-column:1/-1; margin:0 -12px; border-bottom:1px solid var(--line); background:var(--soft); }
+.settings-choice-art svg { display:block; width:100%; height:auto; }
+.settings-segments { display:flex; flex:none; gap:2px; margin:0; padding:2px; border-radius:8px; background:var(--soft); }
+.settings-segments label { display:grid; place-items:center; width:36px; height:28px; border-radius:6px; color:var(--ink-2); font-variant-numeric:tabular-nums; }
+.settings-segments label:hover { background:var(--active); }
+.settings-segments label:has(:checked) { background:var(--ink); color:#fff; }
 
-.settings-dialog :is(textarea, select) { width:100%; padding:9px 12px; border:1px solid #d4d4d8; border-radius:10px; background:#fff; color:inherit; font:inherit; }
-.settings-dialog textarea { display:block; margin-top:12px; resize:vertical; }
-.settings-dialog :disabled { opacity:.5; cursor:default; }
+.settings-dialog :is(textarea, select) { width:100%; padding:9px 12px; border:1px solid var(--line-strong); border-radius:8px; background:#fff; color:inherit; font:inherit; }
+.settings-dialog textarea { display:block; margin-top:8px; resize:vertical; }
+.settings-dialog :is(textarea, select):disabled { opacity:.5; cursor:default; }
 .settings-actions { display:flex; flex-wrap:wrap; align-items:center; justify-content:flex-end; gap:8px; margin-top:8px; font-size:var(--yagent-font-caption); }
 .settings-actions > span { margin:0 auto 0 0; }
-.settings-primary, .settings-secondary { padding:6px 16px; border:1px solid #d4d4d8; border-radius:8px; background:#fff; font-size:13px; font-weight:520; }
-.settings-secondary:hover:not(:disabled) { background:#f4f4f5; }
-.settings-primary { border-color:#18181b; background:#18181b; color:#fff; }
-.settings-primary:hover:not(:disabled) { background:#3f3f46; }
-.settings-fallbacks { display:grid; gap:8px; margin:12px 0 0; padding:0; list-style:none; }
+.settings-field { margin-top:8px; border:1px solid var(--line-strong); border-radius:12px; }
+.settings-field:focus-within { border-color:var(--ink); }
+.settings-dialog .settings-field textarea { min-height:64px; margin:0; padding:12px 16px 4px; border:0; border-radius:12px; outline:0; background:none; }
+.settings-field textarea::placeholder { color:var(--ink-3); opacity:1; }
+.settings-field .settings-actions { margin:0; padding:0 8px 8px 16px; font-variant-numeric:tabular-nums; }
+.settings-field .settings-hint { font-size:var(--yagent-font-caption); }
+.settings-primary, .settings-secondary { height:32px; padding:0 12px; border-radius:8px; font-size:13px; font-weight:500; white-space:nowrap; }
+.settings-secondary { background:#fff; box-shadow:inset 0 0 0 1px var(--line-strong); }
+.settings-secondary:hover { background:var(--soft); }
+.settings-primary { background:var(--ink); color:#fff; }
+.settings-primary:hover { background:#3f3f46; }
+:is(.settings-primary, .settings-secondary):disabled { background:var(--active); box-shadow:none; color:var(--ink-3); cursor:default; }
+.settings-fallbacks { display:grid; gap:8px; margin:8px 0 0; padding:0; list-style:none; }
 .settings-fallbacks li { display:grid; grid-template-columns:44px 1fr; align-items:center; }
-.settings-fallbacks li > span { color:#71717a; font-size:var(--yagent-font-caption); }
-.settings-fallbacks .settings-readonly { margin:0; }
-.settings-memories h4 { margin:14px 0 6px; color:#71717a; font-size:var(--yagent-font-caption); font-weight:600; }
-.settings-memories ul { margin:0; padding:0; border:1px solid #e6e6e6; border-radius:10px; list-style:none; }
-.settings-memories li + li { border-top:1px solid #ededee; }
-.settings-memory { display:block; width:100%; padding:9px 14px; border-radius:10px; overflow:hidden; text-align:left; text-overflow:ellipsis; white-space:nowrap; }
-.settings-memory:hover { background:#fafafa; }
-.settings-memory-editor { padding:0 14px 12px; }
+.settings-fallbacks li > span, .settings-readonly span { color:var(--ink-2); font-size:13px; }
+.settings-readonly { margin:0; padding:9px 12px; border:1px solid var(--line); border-radius:8px; overflow-wrap:anywhere; }
+.settings-readonly strong { font-weight:600; }
+.settings-memories h4 { margin:12px 0 4px; color:var(--ink-2); font-size:var(--yagent-font-caption); font-weight:500; }
+.settings-memories ul { margin:0 -8px; padding:0; list-style:none; }
+.settings-memory { display:block; width:100%; padding:6px 8px; border-radius:8px; overflow:hidden; text-align:left; text-overflow:ellipsis; white-space:nowrap; }
+.settings-memory:hover, .settings-memory[aria-expanded="true"] { background:var(--soft); }
+.settings-memory-editor { padding:8px 8px 12px; }
 .settings-memory-editor textarea { margin-top:0; }
-.settings-memories li > .settings-hint, .settings-memories li > .settings-error { margin:0; padding:0 14px 10px; }
-.settings-count { min-width:18px; margin-left:auto; padding:0 6px; border-radius:999px; background:#18181b; color:#fff; font-size:11px; font-weight:600; line-height:18px; text-align:center; }
-.settings-pending { margin:12px 0 0; padding:0; border:1px solid #e6e6e6; border-radius:10px; list-style:none; }
-.settings-pending li { padding:12px 14px; }
-.settings-pending li + li { border-top:1px solid #ededee; }
-.settings-pending-head { display:flex; flex-wrap:wrap; align-items:center; gap:4px 8px; }
-.settings-pending-head strong { font-weight:620; overflow-wrap:anywhere; }
-.settings-pending-head time { margin-left:auto; color:#71717a; font-size:var(--yagent-font-caption); }
-.settings-chip { padding:1px 8px; border:1px solid #d4d4d8; border-radius:999px; color:#3f3f46; font-size:11px; white-space:nowrap; }
+.settings-memories li > .settings-hint, .settings-memories li > .settings-error { margin:0; padding:4px 8px 8px; }
+.settings-count { min-width:18px; margin-left:auto; padding:0 6px; border-radius:999px; background:#18181b; color:#fff; font-size:11px; font-weight:600; line-height:18px; text-align:center; font-variant-numeric:tabular-nums; }
+.settings-pending { display:grid; gap:8px; margin:8px 0 0; padding:0; list-style:none; }
+.settings-pending li { min-width:0; border:1px solid var(--line); border-radius:12px; }
+.settings-pending-body { padding:12px 16px; }
+.settings-pending-head { display:flex; flex-wrap:wrap; align-items:center; gap:4px 8px; color:var(--ink-2); font-size:13px; }
+.settings-pending-head time { margin-left:auto; font-size:var(--yagent-font-caption); font-variant-numeric:tabular-nums; }
+.settings-pending-name { display:block; margin-top:8px; font-size:16px; font-weight:600; overflow-wrap:anywhere; }
 .settings-pending .settings-hint { overflow-wrap:anywhere; }
-.settings-pending-toggle { margin-top:4px; color:#3f3f46; font-size:var(--yagent-font-caption); text-decoration:underline; }
-.settings-pending-preview { max-height:220px; margin:8px 0 0; padding:10px 12px; overflow:auto; border:1px solid #e6e6e6; border-radius:8px; background:#fafafa; font-size:12px; line-height:1.5; white-space:pre-wrap; overflow-wrap:anywhere; }
+.settings-pending-preview { max-height:220px; margin:12px 0 0; padding:12px; overflow:auto; border-radius:8px; background:var(--soft); font:12px/18px ui-monospace,Menlo,var(--hermes-system-font); white-space:pre-wrap; overflow-wrap:anywhere; }
+.settings-pending-foot { display:flex; flex-wrap:wrap; align-items:center; gap:8px; padding:8px 16px; border-top:1px solid var(--line); }
+.settings-pending-foot .settings-actions { flex:1 1 auto; margin:0; }
+.settings-pending-toggle { display:inline-flex; align-items:center; gap:4px; height:32px; margin-left:-8px; padding:0 8px; border-radius:8px; color:var(--ink-2); font-size:13px; font-weight:500; white-space:nowrap; }
+.settings-pending-toggle:hover { background:var(--soft); color:var(--ink); }
+.settings-pending-toggle svg { transition:transform 150ms ease; }
+.settings-pending-toggle[aria-expanded="true"] svg { transform:rotate(180deg); }
 @media (max-width:620px) {
- .settings-body { flex-direction:column; }
- .settings-body > nav { flex-direction:row; width:auto; padding:8px 12px; border-right:0; border-bottom:1px solid #e6e6e6; }
- .settings-body > nav button { padding:6px 10px; white-space:nowrap; }
- .settings-pane { padding:4px 16px 16px; }
- .settings-cards { grid-template-columns:1fr; }
+ .settings-dialog { grid-template:52px 48px minmax(0,1fr) 52px / minmax(0,1fr); background:#fff; }
+ .settings-dialog > header { padding:0 12px 0 16px; }
+ .settings-dialog > footer { grid-column:1; padding:0 16px; }
+ .settings-body > nav { flex-direction:row; align-items:center; gap:4px; padding:0 8px; border-bottom:1px solid var(--line); scroll-padding:0 40px; }
+ .settings-body > nav button { padding:0 10px; }
+ .settings-body > nav svg { display:none; }
+ .settings-body .settings-count { margin:0; }
+ .settings-pane { padding:16px; }
+ .settings-split { gap:16px; }
+ .settings-split:has(.settings-segments) { flex-direction:column; align-items:stretch; gap:12px; }
+ .settings-segments label { flex:1; }
+ .settings-lines label { padding-block:4px; }
+ .settings-lines .settings-choice-text { grid-template-columns:1fr; }
+ .settings-cards { grid-template-columns:1fr; gap:8px; }
+ .settings-cards label { grid-template-columns:112px 1fr 18px; align-items:center; align-content:stretch; gap:12px; padding:0 12px 0 0; }
+ .settings-cards .settings-choice-text { padding-block:8px; }
+ .settings-choice-art { grid-column:auto; display:grid; align-items:center; align-self:stretch; margin:0; border-right:1px solid var(--line); border-bottom:0; }
 }
-@media (prefers-reduced-motion:reduce) { .settings-switch, .settings-switch::after { transition:none; } }
+@media (prefers-reduced-motion:reduce) { .settings-switch, .settings-switch::after, .settings-pending-toggle svg { transition:none; } }
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/Settings.test.tsx b/yield_addons/yagent_frontend/harness_console/src/web/Settings.test.tsx
index dd902e8b1d..b970c0c55a 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/Settings.test.tsx
+++ b/yield_addons/yagent_frontend/harness_console/src/web/Settings.test.tsx
@@ -175,7 +175,7 @@ it('shows approvals that are off as neither choice, and more helpers than offere
   expect(await screen.findByText(/승인이 꺼져 있어요/)).toBeTruthy()
   expect(screen.getAllByRole<HTMLInputElement>('radio').map(choice => choice.checked)).toEqual([false, false])
   fireEvent.click(button('대화'))
-  expect(await screen.findByText(/현재 값 10/)).toBeTruthy()
+  expect(await screen.findByText((_, element) => element?.tagName === 'P' && /현재 값 10/.test(element.textContent))).toBeTruthy()
   expect(screen.getAllByRole<HTMLInputElement>('radio').some(choice => choice.checked)).toBe(false)
   expect(writes).toEqual([])
 })
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/Settings.tsx b/yield_addons/yagent_frontend/harness_console/src/web/Settings.tsx
index ff6697788b..f1809c1860 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/Settings.tsx
+++ b/yield_addons/yagent_frontend/harness_console/src/web/Settings.tsx
@@ -1,6 +1,6 @@
 import { useState, type ReactNode, type RefObject } from 'react'
 import { useStore } from '@nanostores/react'
-import { Settings, X } from 'lucide-react'
+import { Bookmark, Box, ChevronDown, GraduationCap, MessageSquareText, MessagesSquare, Monitor, Settings, ShieldCheck, X } from 'lucide-react'
 import { Dialog } from 'radix-ui'
 import type { HermesGateway } from '@/api/client'
 import { localShowReasoning } from '@/store/reasoning-disclosure'
@@ -9,7 +9,7 @@ import {
   canEditSoul, reasoningChange, useLearningDecision, useLearningPending, useMemories, useMemoryChange, useMemoryText,
   useModels, useModelSave, usePersonalSave, useSettingSave, useSettingsConfig, useSoul, type SettingsConfig,
 } from './settings-api'
-import { Choices, DrawerPreview, InlinePreview, LoadState, SettingsItem, ToggleItem } from './settings-controls'
+import { Choices, DrawerPreview, InlinePreview, LoadState, SettingsGroup, SettingsItem, ToggleItem } from './settings-controls'
 import {
   approvalMode, clampDelegation, DELEGATION_CHOICES, isOn, learningActionLabel, learningOriginLabel, learningSubsystems,
   learningTargetLabel, modelKey, PERSONAL_LIMIT, personalityChoices, readPersonal,
@@ -36,7 +36,7 @@ function ViewPane(props: PaneProps) {
     <SettingsItem title="웨이퍼 맵 보기" timing="now">
       <Choices label="웨이퍼 맵 보기" look="cards" value={useStore($galleryMode)} options={mapViews} onChange={setGalleryMode}/>
     </SettingsItem>
-    <WithConfig fetcher={props.fetcher}>{config => <ReasoningToggle {...props} config={config}/>}</WithConfig>
+    <WithConfig fetcher={props.fetcher}>{config => <SettingsGroup><ReasoningToggle {...props} config={config}/></SettingsGroup>}</WithConfig>
   </>
 }
 
@@ -66,9 +66,9 @@ function ModelPane({ fetcher }: PaneProps) {
   if (!query.data) return <LoadState query={query}/>
   const { current, choices } = query.data
   if (choices.length > 1) return <ModelPicker fetcher={fetcher} models={query.data}/>
-  return <SettingsItem title="기본 모델" timing="next-chat">
-    <p className="settings-readonly">현재 모델 · <strong>{current.label ?? (current.model || '확인할 수 없음')}</strong> <span>{current.provider}</span></p>
-  </SettingsItem>
+  return <SettingsGroup><SettingsItem title="기본 모델" timing="next-chat">
+    <p className="settings-model">현재 모델 · <strong>{current.label ?? (current.model || '확인할 수 없음')}</strong> <span>{current.provider}</span></p>
+  </SettingsItem></SettingsGroup>
 }
 
 const modelChoice = (ref: ModelRef) => ({ value: modelKey(ref), title: ref.label ?? ref.model, description: ref.provider })
@@ -115,7 +115,7 @@ function Personality({ fetcher, stored }: { fetcher: typeof fetch; stored: unkno
   const save = useSettingSave(fetcher)
   const { current, options } = personalityChoices(stored)
   return <SettingsItem title="말투" timing="next-chat" error={save.error}>
-    <Choices label="말투" look="rows" value={current} options={options}
+    <Choices label="말투" look="lines" value={current} options={options}
       onChange={personality => save.mutate({ patch: { display: { personality } } })}/>
   </SettingsItem>
 }
@@ -128,20 +128,22 @@ function PersonalInstructions({ fetcher, draft, setDraft }: Pick<PaneProps, 'fet
   const editable = !!soul.data && canEditSoul(soul.data)
   return <SettingsItem title="개인 지침" timing="next-chat" error={save.error} description="모든 대화에서 지켰으면 하는 내용을 적어 주세요. 회사 지침과 다르면 회사 지침을 따라요.">
     {soul.data ? <>
-      <textarea aria-label="개인 지침" rows={6} maxLength={PERSONAL_LIMIT} disabled={!editable || save.isPending} value={text}
-        placeholder="예: 결과는 표로 먼저 보여 주고, 설명은 짧게 해 줘" onChange={event => setDraft(event.target.value)}/>
-      {!editable && <p className="settings-hint">기본 지침 파일이 없어 지금은 편집할 수 없어요</p>}
-      <div className="settings-actions">
-        <span className="settings-hint">{text.length.toLocaleString()} / {PERSONAL_LIMIT.toLocaleString()}자</span>
-        <button type="button" className="settings-primary" disabled={!editable || save.isPending || text.trim() === saved}
-          onClick={() => save.mutate(text, { onSuccess: () => setDraft(null) })}>{save.isPending ? '저장 중…' : '저장'}</button>
+      <div className="settings-field">
+        <textarea aria-label="개인 지침" rows={3} maxLength={PERSONAL_LIMIT} disabled={!editable || save.isPending} value={text}
+          placeholder="예: 결과는 표로 먼저 보여 주고, 설명은 짧게 해 줘" onChange={event => setDraft(event.target.value)}/>
+        <div className="settings-actions">
+          <span className="settings-hint">{text.length.toLocaleString()} / {PERSONAL_LIMIT.toLocaleString()}자</span>
+          <button type="button" className="settings-primary" disabled={!editable || save.isPending || text.trim() === saved}
+            onClick={() => save.mutate(text, { onSuccess: () => setDraft(null) })}>{save.isPending ? '저장 중…' : '저장'}</button>
+        </div>
       </div>
+      {!editable && <p className="settings-hint">기본 지침 파일이 없어 지금은 편집할 수 없어요</p>}
     </> : <LoadState query={soul}/>}
   </SettingsItem>
 }
 
 function MemoryPane({ fetcher }: PaneProps) {
-  return <>
+  return <SettingsGroup>
     <WithConfig fetcher={fetcher}>{({ memory }) => <>
       <ConfigToggle fetcher={fetcher} title="기억 사용" description="대화에서 저장한 업무 기억을 다음 대화에도 써요."
         value={memory?.memory_enabled} patch={on => ({ memory: { memory_enabled: on } })}/>
@@ -149,7 +151,7 @@ function MemoryPane({ fetcher }: PaneProps) {
         value={memory?.user_profile_enabled} patch={on => ({ memory: { user_profile_enabled: on } })}/>
     </>}</WithConfig>
     <Memories fetcher={fetcher}/>
-  </>
+  </SettingsGroup>
 }
 
 const memoryGroups: { source: MemoryCard['source']; title: string }[] = [{ source: 'memory', title: '업무 기억' }, { source: 'profile', title: '내 정보' }]
@@ -197,10 +199,11 @@ function MemoryEditor({ fetcher, id, busy, onSubmit }: { fetcher: typeof fetch;
 function LearningPane({ fetcher }: PaneProps) {
   const pending = useLearningPending(fetcher)
   return <>
-    <WithConfig fetcher={fetcher}>{({ auxiliary }) =>
+    <WithConfig fetcher={fetcher}>{({ auxiliary }) => <SettingsGroup>
       <ConfigToggle fetcher={fetcher} title="자동 학습 제안" value={auxiliary?.background_review?.enabled}
         patch={on => ({ auxiliary: { background_review: { enabled: on } } })}
-        description="대화가 끝난 뒤 다음에 쓸 만한 분석 절차를 찾아 스킬로 제안해요. 승인하기 전에는 저장되지 않아요."/>}</WithConfig>
+        description="대화가 끝난 뒤 다음에 쓸 만한 분석 절차를 찾아 스킬로 제안해요. 승인하기 전에는 저장되지 않아요."/>
+    </SettingsGroup>}</WithConfig>
     {pending.data?.gates.skills === false && <GateOffWarning fetcher={fetcher} onSaved={() => void pending.refetch()}/>}
     <SettingsItem title="승인 대기" timing="next-chat" description="승인한 내용만 저장되고, 새 대화부터 쓰여요.">
       {!pending.data ? <LoadState query={pending}/>
@@ -245,34 +248,38 @@ function PendingItem({ fetcher, item }: { fetcher: typeof fetch; item: LearningI
       onClick={() => confirming ? decide('reject') : setConfirming('reject')}>{busy === 'reject' ? '거절 중…' : '거절'}</button>,
   }
   return <li>
-    <div className="settings-pending-head">
-      <span className="settings-chip">{learningSubsystems[item.subsystem]}</span>
-      <span>{learningActionLabel(item.subsystem, item.action)}</span>
-      <strong>{learningTargetLabel(item)}</strong>
-      <span className="settings-chip">{learningOriginLabel(item.origin)}</span>
-      <time dateTime={created.toISOString()}>{pendingTime.format(created)}</time>
+    <div className="settings-pending-body">
+      <div className="settings-pending-head">
+        <span className="settings-chip">{learningSubsystems[item.subsystem]}</span>
+        <span>{learningActionLabel(item.subsystem, item.action)}</span>
+        <span className="settings-chip">{learningOriginLabel(item.origin)}</span>
+        <time dateTime={created.toISOString()}>{pendingTime.format(created)}</time>
+      </div>
+      <strong className="settings-pending-name">{learningTargetLabel(item)}</strong>
+      <p className="settings-hint">{item.summary}</p>
+      {showing && <>
+        <pre className="settings-pending-preview" tabIndex={0} aria-label="제안 내용">{item.preview}</pre>
+        {item.preview_truncated && <p className="settings-hint">내용이 길어 앞부분만 보여 줘요.</p>}
+      </>}
+      {isError && <p role="alert" className="settings-error">{decisionErrors[variables.decision]}</p>}
+    </div>
+    <div className="settings-pending-foot">
+      <button type="button" className="settings-pending-toggle" aria-expanded={showing} onClick={() => setShowing(!showing)}>{showing ? '내용 접기' : '내용 보기'}<ChevronDown size={14} strokeWidth={1.5} aria-hidden="true"/></button>
+      {confirming ? <div className="settings-actions" role="group" aria-label={confirming === 'approve' ? '승인 확인' : '거절 확인'}>
+        <span>{confirmTexts[confirming]}</span>
+        <button type="button" className="settings-secondary" onClick={() => setConfirming(null)}>취소</button>
+        {buttons[confirming]}
+      </div> : <div className="settings-actions">{buttons.reject}{buttons.approve}</div>}
     </div>
-    <p className="settings-hint">{item.summary}</p>
-    <button type="button" className="settings-pending-toggle" aria-expanded={showing} onClick={() => setShowing(!showing)}>{showing ? '내용 접기' : '내용 보기'}</button>
-    {showing && <>
-      <pre className="settings-pending-preview" tabIndex={0} aria-label="제안 내용">{item.preview}</pre>
-      {item.preview_truncated && <p className="settings-hint">내용이 길어 앞부분만 보여 줘요.</p>}
-    </>}
-    {isError && <p role="alert" className="settings-error">{decisionErrors[variables.decision]}</p>}
-    {confirming ? <div className="settings-actions" role="group" aria-label={confirming === 'approve' ? '승인 확인' : '거절 확인'}>
-      <span>{confirmTexts[confirming]}</span>
-      <button type="button" className="settings-secondary" onClick={() => setConfirming(null)}>취소</button>
-      {buttons[confirming]}
-    </div> : <div className="settings-actions">{buttons.reject}{buttons.approve}</div>}
   </li>
 }
 
 function ChatPane({ fetcher }: PaneProps) {
-  return <WithConfig fetcher={fetcher}>{({ compression, delegation }) => <>
+  return <WithConfig fetcher={fetcher}>{({ compression, delegation }) => <SettingsGroup>
     <ConfigToggle fetcher={fetcher} title="긴 대화 요약" value={compression?.enabled} patch={on => ({ compression: { enabled: on } })}
       description="대화가 길어지면 앞부분을 요약해서 이어 가요. 끄면 긴 대화에서 오류가 날 수 있어요."/>
     <Delegation fetcher={fetcher} stored={Number(delegation?.max_concurrent_children)}/>
-  </>}</WithConfig>
+  </SettingsGroup>}</WithConfig>
 }
 
 const delegationChoices = DELEGATION_CHOICES.map(value => ({ value, title: String(value) }))
@@ -280,10 +287,10 @@ const delegationChoices = DELEGATION_CHOICES.map(value => ({ value, title: Strin
 function Delegation({ fetcher, stored }: { fetcher: typeof fetch; stored: number }) {
   const save = useSettingSave(fetcher)
   const listed = DELEGATION_CHOICES.includes(stored)
-  return <SettingsItem title="작업 위임" timing="next-chat" error={save.error} description="큰 작업을 나눠서 동시에 맡길 수 있는 보조 에이전트 수예요.">
-    <Choices label="작업 위임" look="segments" value={listed ? stored : null} options={delegationChoices}
-      onChange={count => save.mutate({ patch: { delegation: { max_concurrent_children: clampDelegation(count) } } })}/>
-    {!listed && Number.isFinite(stored) && <p className="settings-hint">현재 값 {stored}. 1~5 중에서 고르면 바뀌어요.</p>}
+  return <SettingsItem title="작업 위임" timing="next-chat" error={save.error} description="큰 작업을 나눠서 동시에 맡길 수 있는 보조 에이전트 수예요."
+    control={<Choices label="작업 위임" look="segments" value={listed ? stored : null} options={delegationChoices}
+      onChange={count => save.mutate({ patch: { delegation: { max_concurrent_children: clampDelegation(count) } } })}/>}>
+    {!listed && Number.isFinite(stored) && <p className="settings-hint">현재 값 <b>{stored}</b>. 1~5 중에서 고르면 바뀌어요.</p>}
   </SettingsItem>
 }
 
@@ -307,19 +314,22 @@ function Approvals({ fetcher, stored }: { fetcher: typeof fetch; stored: unknown
 }
 
 const categories = [
-  { id: 'view', title: '화면', Pane: ViewPane },
-  { id: 'model', title: '모델', Pane: ModelPane },
-  { id: 'tone', title: '말투와 지침', Pane: TonePane },
-  { id: 'memory', title: '기억', Pane: MemoryPane },
-  { id: 'learning', title: '학습 승인', Pane: LearningPane },
-  { id: 'chat', title: '대화', Pane: ChatPane },
-  { id: 'safety', title: '안전', Pane: SafetyPane },
+  { id: 'view', title: '화면', Icon: Monitor, Pane: ViewPane },
+  { id: 'model', title: '모델', Icon: Box, Pane: ModelPane },
+  { id: 'tone', title: '말투와 지침', Icon: MessageSquareText, Pane: TonePane },
+  { id: 'memory', title: '기억', Icon: Bookmark, Pane: MemoryPane },
+  { id: 'learning', title: '학습 승인', Icon: GraduationCap, Pane: LearningPane },
+  { id: 'chat', title: '대화', Icon: MessagesSquare, Pane: ChatPane },
+  { id: 'safety', title: '안전', Icon: ShieldCheck, Pane: SafetyPane },
 ] as const
 type Category = typeof categories[number]['id']
 
 const PendingCount = ({ count }: { count: number }) =>
   count > 0 && <span className="settings-count" role="img" aria-label={`승인 대기 ${count}건`}>{count}</span>
 
+/** On a narrow screen the categories are one scrolling row. */
+const showTab = (tab: HTMLButtonElement | null) => tab?.scrollIntoView?.({ block: 'nearest', inline: 'nearest' })
+
 /** The sidebar's 설정 button and its dialog. The chat stays mounted behind it. */
 export function SettingsMenu({ container, ...source }: Pick<PaneProps, 'fetcher' | 'gateway' | 'sessionId'> & { container: RefObject<HTMLElement | null> }) {
   const [category, setCategory] = useState<Category>('view')
@@ -331,10 +341,10 @@ export function SettingsMenu({ container, ...source }: Pick<PaneProps, 'fetcher'
     <Dialog.Portal container={container.current}>
       <Dialog.Overlay className="settings-overlay"/>
       <Dialog.Content className="settings-dialog" aria-describedby={undefined}>
-        <header><Dialog.Title>설정</Dialog.Title><Dialog.Close className="settings-close" aria-label="설정 닫기"><X size={18} strokeWidth={1.8}/></Dialog.Close></header>
+        <header><Dialog.Title>설정</Dialog.Title><Dialog.Close className="settings-close" aria-label="설정 닫기"><X size={18} strokeWidth={1.5}/></Dialog.Close></header>
         <div className="settings-body">
-          <nav aria-label="설정 분류">{categories.map(({ id, title }) =>
-            <button type="button" key={id} aria-current={id === category || undefined} onClick={() => setCategory(id)}>{title}{id === 'learning' && <PendingCount count={pendingCount}/>}</button>)}</nav>
+          <nav aria-label="설정 분류">{categories.map(({ id, title, Icon }) =>
+            <button type="button" key={id} ref={id === category ? showTab : undefined} aria-current={id === category || undefined} onClick={() => setCategory(id)}><Icon size={18} strokeWidth={1.5} aria-hidden="true"/>{title}{id === 'learning' && <PendingCount count={pendingCount}/>}</button>)}</nav>
           <div className="settings-pane" key={category} role="region" aria-label={title}><Pane {...source} draft={draft} setDraft={setDraft}/></div>
         </div>
         <footer><Dialog.Close className="settings-secondary">닫기</Dialog.Close></footer>
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/settings-controls.tsx b/yield_addons/yagent_frontend/harness_console/src/web/settings-controls.tsx
index 52c1c10a5e..b27c4a50a0 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/settings-controls.tsx
+++ b/yield_addons/yagent_frontend/harness_console/src/web/settings-controls.tsx
@@ -6,7 +6,10 @@ const timings: Record<ApplyTiming, string> = { now: '즉시 적용', 'next-chat'
 
 interface ItemProps { title: string; timing: ApplyTiming; description?: string; error?: unknown; children?: ReactNode }
 
-function ItemHead({ title, timing, titleId, error }: ItemProps & { titleId?: string }) {
+/** Related settings drawn as rows of one box. */
+export const SettingsGroup = ({ children }: { children: ReactNode }) => <div className="settings-group">{children}</div>
+
+function ItemHead({ title, timing, titleId, error }: Omit<ItemProps, 'children'> & { titleId?: string }) {
   return <>
     <div className="settings-item-head"><h3 id={titleId}>{title}</h3><span className="settings-timing" data-timing={timing}>{timings[timing]}</span></div>
     {Boolean(error) && <SaveError/>}
@@ -15,37 +18,35 @@ function ItemHead({ title, timing, titleId, error }: ItemProps & { titleId?: str
 
 const SaveError = () => <p role="alert" className="settings-error">저장하지 못했어요. 잠시 후 다시 시도해 주세요.</p>
 
-/** One setting. `error` is its failed save. */
-export function SettingsItem({ children, ...item }: ItemProps) {
-  return <section className="settings-item">
+/** One setting. `error` is its failed save, `control` sits beside the text instead of under it. */
+export function SettingsItem({ children, control, ...item }: ItemProps & { titleId?: string; control?: ReactNode }) {
+  const text = <>
     <ItemHead {...item}/>
     {item.description && <p className="settings-hint">{item.description}</p>}
     {children}
-  </section>
+  </>
+  return control
+    ? <section className="settings-item settings-split"><div>{text}</div>{control}</section>
+    : <section className="settings-item">{text}</section>
 }
 
 export function ToggleItem({ checked, onChange, ...item }: Omit<ItemProps, 'children'> & { checked: boolean; onChange: (next: boolean) => void }) {
   const id = useId()
-  return <section className="settings-item settings-toggle">
-    <div>
-      <ItemHead {...item} titleId={id}/>
-      {item.description && <p className="settings-hint">{item.description}</p>}
-    </div>
-    <button type="button" role="switch" className="settings-switch" aria-labelledby={id} aria-checked={checked} onClick={() => onChange(!checked)}/>
-  </section>
+  return <SettingsItem {...item} titleId={id} control={
+    <button type="button" role="switch" className="settings-switch" aria-labelledby={id} aria-checked={checked} onClick={() => onChange(!checked)}/>}/>
 }
 
 export interface Choice<T> { value: T; title: string; description?: string; art?: ReactNode }
 
-/** Radio buttons drawn as preview cards, rows or one segmented bar. `value` null selects none. */
+/** Radio buttons drawn as preview cards, rows (`lines` puts title and description side by side) or one segmented bar. `value` null selects none. */
 export function Choices<T extends string | number>({ label, look, value, options, onChange }: {
-  label: string; look: 'cards' | 'rows' | 'segments'; value: T | null; options: readonly Choice<T>[]; onChange: (value: T) => void
+  label: string; look: 'cards' | 'rows' | 'lines' | 'segments'; value: T | null; options: readonly Choice<T>[]; onChange: (value: T) => void
 }) {
   const name = useId()
   return <div role="radiogroup" aria-label={label} className={`settings-choices settings-${look}`}>
     {options.map(option => <label key={option.value}>
       <input type="radio" name={name} checked={option.value === value} onChange={() => onChange(option.value)}/>
-      {option.art}
+      {option.art && <span className="settings-choice-art">{option.art}</span>}
       <span className="settings-choice-text"><strong>{option.title}</strong>{option.description && <small>{option.description}</small>}</span>
       {look !== 'segments' && <span className="settings-choice-mark" aria-hidden="true"><Check size={12} strokeWidth={3}/></span>}
     </label>)}
----- 차이 끝 -----

할 일:
1. 읽기만: 수정 4개가 원본 부모(bd17dbc300. 이 네 파일은 WK-S26 을 마친 내용과 같음)와 같은지 비교해 파일별로 "같음/다름(어디)"을 적으십시오. <클론 폴더>에 커밋이 없으면 위 차이의 '-' 줄과 앞뒤 줄이 사내 파일에 그대로 있는지로 비교합니다.
   이어서 다음을 적으십시오.
   - 사내 node_modules 의 lucide-react 에 Bookmark, Box, ChevronDown, GraduationCap, MessageSquareText, MessagesSquare, Monitor, ShieldCheck 가 있는지. 없으면 패키지를 올리지 말고 질문(WKQ)으로 올리십시오. node_modules 가 없으면 "미확인"으로 적습니다.
   - 사내에서 더한 설정 분류나 항목이 있는지. 있으면 이름과 파일:줄을 적습니다.
2. 적용: 부모와 같은 파일은 <클론 폴더>의 fc44a7f83f 버전 내용으로 바꾸십시오. <클론 폴더>에 커밋이 없으면 위 차이를 옮깁니다. 부모와 다른 파일은 차이만 손으로 옮기고 사내 수정은 살리십시오. 사내에서 더한 분류에는 Icon 이 필요합니다. 아이콘을 짐작해 고르지 말고 질문(WKQ)으로 올리십시오. UTF-8(BOM 없음)로 저장하고, 위 목록 밖 파일은 고치지 않습니다.
3. 남은 참조 확인(Select-String -SimpleMatch -CaseSensitive, src/web 에서):
   - Settings.tsx 에 "SettingsGroup", look="lines", "rows={3}", "showTab", "settings-pending-foot" 이 있고 "rows={6}" 이 없어야 합니다.
   - settings-controls.tsx 에 "export const SettingsGroup" 과 "settings-choice-art" 가 있어야 합니다.
   - Settings.css 와 settings-controls.tsx 에 "settings-toggle" 이 없어야 합니다("settings-pending-toggle" 은 다른 이름이고 남아 있어야 함).
4. 화면 테스트와 빌드(harness_console 에서). WK-S23 6번과 같은 방법입니다.
   - npm 미러가 있으면: npm.cmd run test:protocol (원본 기준 6121 passed, 98 skipped. 사내에서는 WK-S28 뒤 대비 새 실패 0), 통과하면 npm.cmd run build (이 단계에 한해 허락).
   - 미러가 없으면: 반입본은 원본 커밋 fc44a7f83f 시점의 harness_console/dist 이고, 백업 폴더는 docs/porting/week/dist-backup-s29 입니다. 화면 소스에 사내 수정이 있으면 바꾸지 말고 질문(WKQ)으로 올리고 멈추십시오. vitest 는 "미실시(npm 미러 없음)"로 적습니다.
   - dist 확인: 새 dist/index.html 이 가리키는 /assets/ 파일이 모두 있고, assets 안 JS 와 CSS 에 각각 "settings-group" 과 "settings-pending-foot" 이 있어야 합니다. 원본에서는 이 내용이 index 가 아니라 이름이 mermaid- 로 시작하는 파일에 들어 있으니 assets 전체에서 찾으십시오. dist 는 폴더 전체를 한 번에 바꿉니다.
5. 백엔드 테스트(<HERMES 루트>에서. 백엔드 파일은 바뀌지 않았으므로 그대로인지만 봅니다):
   & $PY -m pytest yield_addons/tests -q -p no:cacheprovider -rs   (원본 macOS 기준 414 passed, 2 skipped. 사내에서는 WK-S28 뒤 대비 새 실패 0)
6. 화면 확인(가능하면 로컬 라우터로. 브라우저를 새로 고친 뒤 합니다). 시험 사번(TEST0001, TEST0002)만 씁니다. 브라우저 개발자 도구에서 화면 크기를 1440x900 으로 맞춰 한 번, 390x844 로 맞춰 한 번 봅니다. 크기마다 분류 7개(화면, 모델, 말투와 지침, 기억, 학습 승인, 대화, 안전)를 모두 열어 캡처하고, 캡처 파일 이름에 크기와 분류를 넣습니다.
   두 크기에서 모두:
   - 가로 스크롤이 생기지 않고(모바일의 분류 줄은 예외), 글자가 잘리거나 겹치지 않고, 파란색이 없는지. Tab 키로 옮길 때 초점 테두리가 검은색으로 보이는지.
   - 화면: 보기 카드 두 개와 "생각 과정 보기" 스위치가 보이는지.
   - 모델: 고를 모델이 하나면 테두리 안에 현재 모델 한 줄, 여럿이면 기본 모델 목록과 예비 모델이 나오는지.
   - 말투와 지침: 말투가 목록 하나이고 고른 줄이 회색인지. 개인 지침 입력칸이 3줄 높이로 시작하고, 오른쪽 아래를 끌면 늘어나고, 글자 수와 "저장"이 테두리 안에 있는지. 저장하지 않고 닫습니다.
   - 기억: 스위치 두 개와 기억 목록이 테두리 하나 안에 있는지. 기억 하나를 눌러 편집 칸이 목록 안에 열리는지. 고치지 않고 닫습니다.
   - 학습 승인: 대기가 있으면 배지가 검은색이고, 카드 맨 아래 한 줄에 "내용 보기", "거절", "승인"이 있는지. "내용 보기"를 눌러 내용이 펼쳐지고 접히는지. "거절"은 눌러서 확인 문구까지만 보고 "취소"를 누릅니다. "승인"은 누르지 마십시오. 스킬 삭제가 아닌 제안은 확인 없이 바로 저장합니다. 대기가 없으면 "대상 없음"으로 적습니다.
   - 대화: "긴 대화 요약"과 "작업 위임"이 테두리 하나 안에 있는지. 저장된 값이 1~5 밖이면 선택 없이 "현재 값 N" 문장이 나오는 것이 정상입니다.
   - 안전: 승인 방식 목록이 테두리 하나이고 고른 줄이 회색인지.
   1440x900 에서만: 분류가 왼쪽에 아이콘과 함께 세로로 나오고, 작업 위임 버튼이 설명 오른쪽에 있는지.
   390x844 에서만: 분류가 가로 한 줄이고 아이콘이 없는지. 오른쪽 끝에 반쯤 가린 분류를 누르면 그 분류가 다 보이게 줄이 움직이는지. "학습 승인" 대기가 있어 설정 창이 그 분류로 열릴 때도 보이는지. 보기 카드의 그림이 왼쪽, 글이 오른쪽인지.
   스위치와 선택을 눌러 보았으면 시험 사번의 값을 원래대로 돌려놓으십시오.
   로컬에서 못 하면 "미실시"로 적고, 배포(WK-S8) 뒤 WK-S9 를 할 때 함께 확인합니다.
7. WEEK_PROGRESS.md 에 결과(1번 같음/다름과 확인 항목, 고친 파일, 3번 참조, 테스트 passed/failed/skipped 수, dist 를 만든 방법, 6번의 크기·분류별 결과와 캡처 파일 이름, 올린 WKQ 번호)를 기록하고 보고한 뒤 멈추십시오. 커밋·배포는 하지 않습니다(배포는 WK-S8, 주인 승인 뒤).

재시작:
- 이 단계 때문에 라우터나 사번 dashboard 를 다시 시작할 필요는 없습니다. dist 를 바꾼 뒤 브라우저를 새로 고치면 반영됩니다. WK-S26~WK-S28 을 아직 반영하지 않았으면 그 단계의 재시작은 따로 필요합니다. 운영 반영은 배포(WK-S8)에서 합니다.
하지 말 것: 백엔드 파일 수정, third_party/hermes 통째 복사, <클론 폴더> 수정, 목록 밖 파일 수정, 동작·문구·값·API 바꾸기, 패키지 추가나 버전 올리기, 작업 위임 값 10 이나 실패하는 제안 고치기, 실제 직원의 대기 항목을 승인·거절하기, 위 선택자 1개 밖의 테스트 고치기·지우기·skip 조건 바꾸기, 비밀값 출력.
```

### WK-S8. 배포 반영 (주인 승인 뒤)

```text
WK-S8 을 하십시오. WK-S29 까지 끝나 있어야 합니다. 이 단계는 바뀐 파일이 실제 이미지에 들어가게 하는 것뿐입니다.
1. 먼저 읽기만 하십시오. 사내 저장소의 백엔드·프론트 Dockerfile, 빌드 컨텍스트, 이미지 태그, Deployment, 볼륨 연결 방식을 보고, 이번에 바뀐 것(yield_addons 안 파일, harness_console/dist, 공용 런타임, WK-S12 의 엔진 파일 agent/onboarding.py·hermes_cli/config_defaults.py, WK-S13 의 샌드박스 기본값, WK-S14 의 누적 맵 도구 파일과 다시 빌드한 dist, WK-S15 의 web_console 폴더 삭제와 router.py·yagent_ui.py 변경, WK-S16 의 yield 플러그인 파일과 새 파일 process_names.py·latest_measurement.py, WK-S17 의 config.yaml.template·router.py, WK-S18 의 results.py·report_bin_maps.py 와 다시 빌드한 dist, WK-S19 의 다시 빌드한 dist, WK-S20 의 router.py·config.yaml.template·start_dashboard.sh·yield 플러그인 파일과 새 파일 code_images.py·mpl/yield_mpl_backend.py, WK-S21 의 wafer_items.py·plugin_api.py 와 새 파일 wafer_item_maps.py, 다시 빌드한 dist, WK-S22 의 다시 빌드한 dist, WK-S23 의 yagent_ui.py·config.yaml.template·yield 플러그인 파일과 새 파일 model_choices.yaml·plugins/yield/wafer_tiles.py, 다시 빌드한 dist, WK-S24·WK-S25 의 plugins/yield/instructions/domain-notes.md, WK-S26 의 config.yaml.template·router.py·plugin_api.py·behavior.md 와 새 파일 plugins/yield/learning_guard.py, 다시 빌드한 dist, WK-S27 의 domain-notes.md·plugins/yield/__init__.py 와 새 폴더 plugins/yield/skills 의 SKILL.md 세 개, WK-S28 의 plugins/yield/run_tool.py·__init__.py·tools 파일, WK-S29 의 다시 빌드한 dist)이 이미지나 마운트 경로에 어떻게 들어가는지 적으십시오. WK-S13 3번에서 매니페스트에 YIELD_SANDBOX(또는 게이트웨이의 같은 설정)가 auto·bwrap·seatbelt 로 박혀 있다고 적었으면, 그 값을 빼거나 none 으로 바꾸는 변경을 2번 승인 요청에 함께 넣으십시오.
2. 백엔드·프론트 각각 지금 돌고 있는 이미지 태그와 되돌리는 방법(이전 태그로 롤백), 파드가 하나라 재시작하는 동안 서비스가 멈춘다는 점을 적고, 나에게 승인을 요청하고 멈추십시오.
3. 내가 승인하면 기존 배포 절차(백엔드 S17, 프론트 FW-W4·FW-W6)대로 이미지를 다시 만들고 배포하십시오.
4. 배포 뒤 두 파드에서 돌고 있는 이미지 태그가 새 태그인지 확인해 적으십시오. 백엔드 파드에서는 python -c "import hashlib,pathlib; p=pathlib.Path('<파드 안 HERMES 루트>/yield_addons/plugins/yield/fonts/NanumGothic-Regular.ttf'); print(p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest()); from matplotlib import font_manager as f; f.fontManager.addfont(p); print('addfont ok')" 로 WK-S5 4번의 크기·SHA-256 과 같고 addfont ok 가 나오는지 확인하십시오(파일 없음, 다른 해시, 읽기 권한, 등록 실패를 구분해 적음). 같은 파드에서 <파드 안 HERMES 루트> 를 현재 폴더로 두고 python -c "import pathlib; r=pathlib.Path('.'); print('wads', (r/'yield_addons/plugins/yield/tools/wads_reports.py').is_file(), 'get_wads_reports' in (r/'yield_addons/plugins/yield/plugin.yaml').read_text(encoding='utf-8')); print('first_contact', 'first_contact' in (r/'agent/onboarding.py').read_text(encoding='utf-8'))" 가 wads True True, first_contact True 를 출력하는지도 확인하십시오. 이어서 같은 파드의 python 으로 WK-S12 5번 명령을 다시 돌려 "None False True" 인지, 그리고 실제로 사번 홈을 만드는 경로(router.py 또는 WK-S12 3번에서 질문한 곳)가 쓰는 설정 템플릿에 first_contact: "off" 가 있는지를 참/거짓으로만 적고(설정 전체나 환경변수 값은 출력하지 않음) 보고하십시오. WK-S12 3번의 질문에 답이 없으면 배포 승인을 요청하지 않습니다. 마지막으로 백엔드 파드(게이트웨이가 띄우면 그 로그)의 이번 시작 로그에 "NO SANDBOX:" 경고가 있고 "employee sandbox:" 줄과 "LOCAL TEST MODE" 가 없는지, 시험 사번 하나로 dashboard 를 띄운 뒤 "without a sandbox" 줄이 남는지를 참/거짓으로 적으십시오(로그의 실제 사번은 가림). 파드에 bwrap 이 없으면 bwrap 테스트의 skip 은 WK-S13 4번대로 기록합니다.
하지 말 것: 기존 백엔드 이식 절차(F-S 단계)를 처음부터 다시 돌리기, third_party/hermes 전체 복사·교체, 회사 src/ 수정, 기존 배포 설정 덮어쓰기, 이미지·매니페스트에 비밀값 넣기.
```

### WK-S9. 화면으로 확인

```text
WK-S9 를 하십시오. 사내 주소는 https://<사내 Y-Agent 주소> 입니다. WK-S8 배포가 끝나 있어야 합니다. 아니면 멈추십시오.
화면 시험은 내가 준비한 시험 계정으로 합니다. 브라우저를 직접 쓸 수 없으면 아래 항목과 방법을 나에게 주고 멈추십시오. 나는 결과를 WEEK_PROGRESS.md 에 적습니다.
항목마다 통과 / 실패 / 검증 불가 / 정상 대체 동작 중 하나로 적습니다.
순서: 8번을 맨 먼저 하고 그다음 1~7번을 합니다. 시작 전에 TEST0001·TEST0002 중 세션 이력이 없는 사번 하나를 주인에게 확인받아, 그 사번의 첫 질문으로 8번을 봅니다. 시험을 위해 사번 홈이나 세션을 지우지 않습니다.
1. fail 이름 색: DF_BIN_SYMBOL_CD_REGEXP 에 그 LOT_CD·검사 행이 있고 fail die 가 있는 lot 하나의 PT1H 맵을 물어봅니다. 갤러리 카드의 "다운로드"에서 PNG 를 받아 봅니다(WK-S23). PNG 제목이 "... by fail name" 이고 범례에 fail 이름(die 수)이 있으면 통과. "(red = fail)" 이면 bin_fail_colors.fallback_reason 의 분류(조회 실패/행 없음)를 적고 "정상 대체 동작"으로 판정합니다.
2. 웨이퍼별 타일(WK-S23 기준): wafer 가 25장 안팎인 lot 2개 이상의 맵을 물어봅니다. "설정 > 화면"에서 "서랍으로 보기"를 고르고 입력창 위 "갤러리 열기"를 누릅니다. 카드에 웨이퍼마다 타일이 한 장씩 LOT 구분 없이 이어지고, "더 보기"로 끝까지 넘어가고, 타일을 누르면 확대되고, 답변 본문에는 그림 없이 "<제목> · 갤러리에서 보기" 버튼만 있으면 통과. 이어서 "답변 안에서 보기"로 바꾸면 같은 타일이 답변 안에 한 번만 나와야 합니다.
3. 같은 폭: 2번 화면에서 서랍을 연 채로 "더 보기"를 누른 뒤, 브라우저 개발자 도구 콘솔에 다음을 넣어 폭을 적습니다(WK-S23 기준).
   [...document.querySelectorAll('.web-session-maps .web-wafer-tile canvas')].map(i => Math.round(i.getBoundingClientRect().width))
   타일이 2개 이상일 때만 판정합니다(아니면 검증 불가). 같은 갤러리 카드 안의 표시 폭이 모두 같으면 통과입니다. 새로고침 뒤에 한 번 더 봅니다.
4. 불량 아이템과 제목: 같은 lot 의 wafer 로 불량 아이템 두 개를 이름을 달리해 등록하게 한 뒤(예: "엣지 링", "스팟"), 새 대화에서 "등록된 불량별로 PT1H 맵 각각 보여줘" 라고 묻고 갤러리를 엽니다. 답변 본문의 "<제목> · 갤러리에서 보기" 버튼 이름이 "엣지 링 · PT1H · ..." 처럼 불량마다 다르면 통과. 카드의 "다운로드"에서 받은 PNG 그림 안 제목도 같은 이름표로 시작해야 합니다(P9 글꼴 동봉). 카드 제목은 "웨이퍼 맵 N장"이라 판정에 쓰지 않습니다(WK-S23 기준). 이름표가 빠지거나 □ 가 보이면 WK-S8 4번의 글꼴 확인을 다시 돌려 파일 없음, 해시 다름, 등록 실패 중 무엇인지 적고, 셋 다 아니면 이름표 원문 문자(예: 분해형 한글 자모. P10 이 들어갔으면 고쳐졌어야 하므로 WK-S5 4-1 이 통과했는지도 적음)를 질문으로 올리십시오.
5. 사번 격리: TEST0001, TEST0002 가 서로 다른 이름의 아이템을 하나씩 등록합니다. 양쪽에서 kanban_list 호출이 성공하고, 자기 아이템은 보이고 상대 아이템은 보이지 않아야 통과입니다. 호출 자체가 실패하면 실패입니다.
6. WADS 리포트 원문: 새 대화에서 WK-S10 3번 답의 키로 "<LOTCD> <PARAMETER> WADS 리포트 보여줘. 기간은 <시작 날짜>부터 <끝 날짜> 전까지." 라고 묻습니다. 답변 본문에 리포트마다 틀(iframe)이 하나씩 보이고, 틀 안을 스크롤하거나 "원본 열기"로 열었을 때 트렌드 scatterplot, wafer list 표, 유사 parameter list 표, bad map 10개가 모두 보이면 통과입니다. 틀 높이가 고정이라 안에서 스크롤해야 하고, 넓은 scatterplot 의 오른쪽이 틀 폭에서 잘리는 것은 알려진 동작이라 실패로 보지 않습니다. 개발자 도구 Network 에서 그 artifact 응답의 content-security-policy 가 "sandbox; default-src 'none'; img-src data:" 로 시작하는지 적습니다. 그림이나 표가 빠졌으면 화면 캡처와 함께 질문으로 올리고, 정제 규칙을 고치지 마십시오.
7. 상한: WK-S10 3번에서 받은 리포트 6건 이상인 LOTCD·기간으로 원문을 묻습니다. 답의 "N건 중 M건"에서 M 이 max_reports(기본 5, 최대 10) 이하이고, 화면의 틀 수가 M 과 같으면 통과입니다. 원문이 비었거나 너무 커서 표시하지 않은 리포트는 M 에 들지 않으니, M 이 5 보다 작으면 표의 note 를 함께 적습니다.
8. 환영 안내 없음: 위 "순서"에서 확인한 세션 이력 없는 시험 사번으로 아무 질문(예: 6번 질문)을 합니다. 답 끝에 "Hermes에 처음 오신 것을 환영합니다", "/help", 사용자 프로필을 만들겠냐는 제안이 없으면 통과입니다. 그런 사번이 없으면 "검증 불가"로 적습니다. 이미 대화한 적이 있는 사번은 원래 안내가 안 나오므로 판정에 쓰지 않습니다.
항목마다 통과/실패와 근거(캡처 파일 이름 또는 출력 핵심 줄)를 적고, 결과표를 보고하십시오. 화면이나 백엔드 코드를 고쳐서 통과시키지 마십시오.
```

---

## WK-0. 이어서 하기(새 세션) 프롬프트

```text
당신은 원본 yield-hermes 의 최근 1주일 변경을 사내 저장소로 옮기는 작업을 이어받습니다.

1. <설명서 경로>/INTERNAL_PORTING_PROMPTS_WEEK_2026-12-14.md 의 "커밋 분류"와 WK-1 규칙을 다시 읽으십시오.
2. <사내 저장소>/docs/porting/ 의 WEEK_PROGRESS.md, WEEK_QUESTIONS.md 를 읽으십시오.
3. <사내 저장소>에서 git status --short 를 실행해, 기록에 없는 변경이 있으면 목록을 적으십시오.
4. 마지막으로 끝난 WK-S 단계, 진행 중이던 단계, 답이 없는 질문(WKQ 번호)을 세 줄로 보고하고 멈추십시오. 단계 순서는 WK-S1~WK-S7, WK-S10, WK-S11, WK-S12, WK-S13, WK-S14, WK-S15, WK-S16, WK-S17, WK-S18, WK-S19, WK-S20, WK-S21, WK-S22, WK-S23, WK-S24, WK-S25, WK-S26, WK-S27, WK-S28, WK-S29, WK-S8, WK-S9 입니다. 패치는 P1~P14 입니다.

작업 위치:
- 사내 저장소: <사내 저장소>
- HERMES 루트: <HERMES 루트>
- 원본 참고(읽기 전용): <클론 폴더>. 고치지 않고, 패치 비교와 글꼴 파일 복사에만 씁니다. 모든 수정은 <사내 저장소> 에만 합니다.

WK-1 의 규칙 1~11 은 그대로 지킵니다.
```

---

## 부록 P. 패치 원문

아래 블록은 원본 저장소에서 스크립트로 뽑은 그대로입니다. 블록 안(````diff 와 ```` 사이)만 파일로 저장합니다. 경로(`a/yield_addons/...`)는 HERMES 루트 기준이라, 사내 저장소 맨 위에서 `git apply --directory=third_party/hermes`로 적용합니다. 순서대로 적용해야 합니다(P3 은 P1 뒤, P4 는 P2·P3 뒤, P6 은 P5 뒤, P8 은 P2 뒤, P9 는 P4 뒤, P10 은 P9 뒤, P11·P12·P13 은 P1~P10 뒤이고 P13 은 P12 뒤, P14 는 P13 뒤). 손으로 복사하지 말고 WK-S1 1-1 의 명령으로 뽑습니다.

### P1. fail 이름 색 (WK-S2)

원본 커밋 `0d4f183418` (2026-12-09). 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/plugins/yield/results.py b/yield_addons/plugins/yield/results.py
index 59f678df11..fe3f6e4e6e 100644
--- a/yield_addons/plugins/yield/results.py
+++ b/yield_addons/plugins/yield/results.py
@@ -9,6 +9,7 @@ from __future__ import annotations
 
 import csv
 import json
+from collections import Counter
 import os
 import re
 import shutil
@@ -225,12 +226,31 @@ def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
     tables = {t.table_id for t in obs.tables if t.total_rows}
     refs = []
     if "wafer_map_dies" in tables:
+        from .tools.load_wafer_maps import OTHER_COLOR, OTHER_LABEL, PASS_COLOR, PASS_LABEL, fail_class
+
+        fail_colors = obs.scope.get("bin_fail_colors") or {}
+        applied = fail_colors.get("status") == "applied"
         panels: dict[str, list[tuple[int, int, float]]] = {}
         for row in _read_jsonl(directory / "wafer_map_dies.jsonl"):
             key = f"{row['lot_id']} / WF {row['wf_id']}"
             if key in panels or len(panels) < MAX_PNG_PANELS:
-                panels.setdefault(key, []).append((row["row"], row["col"], 0.0 if row["bin"] == PASS_BIN * 2 else 1.0))
-        refs.append(_render_panels(directory / "wafer_binmaps.png", "Wafer bin maps (red = fail)", panels))
+                value = fail_class(row, fail_colors["codes"]) if applied else (
+                    0.0 if row["bin"] == PASS_BIN * 2 else 1.0)
+                panels.setdefault(key, []).append((row["row"], row["col"], value))
+        legend = None
+        if applied:
+            # Legend (and category index) covers only what these panels draw: pass, fails by PRMT_SEQ, unclassified.
+            fails = fail_colors["fails"]
+            counts = Counter(cell[2] for cells in panels.values() for cell in cells)
+            names = sorted((n for n in counts if n in fails), key=lambda n: (fails[n]["seq"], n))
+            names = [PASS_LABEL] * (PASS_LABEL in counts) + names + [OTHER_LABEL] * (OTHER_LABEL in counts)
+            colors = {**{n: fails[n]["color"] for n in fails}, PASS_LABEL: PASS_COLOR, OTHER_LABEL: OTHER_COLOR}
+            english = {PASS_LABEL: "PASS", OTHER_LABEL: "OTHER (unclassified)"}
+            legend = [(f"{english.get(n, n)} ({counts[n]})", colors[n]) for n in names]
+            index = {n: i for i, n in enumerate(names)}
+            panels = {key: [(r, c, index[n]) for r, c, n in cells] for key, cells in panels.items()}
+        title = "Wafer bin maps by fail name" if applied else "Wafer bin maps (red = fail)"
+        refs.append(_render_panels(directory / "wafer_binmaps.png", title, panels, legend))
     if "wafer_map_cells" in tables:
         labels = {g.get("group_id"): str(g.get("label") or g.get("group_id"))
                   for g in _read_jsonl(directory / "wafer_map_groups.jsonl")} if "wafer_map_groups" in tables else {}
@@ -244,17 +264,24 @@ def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
     return refs
 
 
-def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int, float]]]) -> PublicFile:
+def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int, float]]],
+                   legend: list[tuple[str, str]] | None = None) -> PublicFile:
     import math
 
     import numpy as np
     from matplotlib.backends.backend_agg import FigureCanvasAgg
+    from matplotlib.colors import ListedColormap
     from matplotlib.figure import Figure
+    from matplotlib.patches import Patch
 
     count = max(len(panels), 1)
     cols = min(count, 6)
     rows = math.ceil(count / cols)
-    figure = Figure(figsize=(2.6 * cols, 2.8 * rows), dpi=110)
+    legend_rows = math.ceil(len(legend) / 3) if legend else 0
+    figure = Figure(figsize=(max(2.6 * cols, 7.8 if legend else 0), 2.8 * rows + 0.22 * legend_rows), dpi=110)
+    shading = dict(cmap="RdYlGn_r", vmin=0, vmax=1)
+    if legend:
+        shading = dict(cmap=ListedColormap([color for _, color in legend]), vmin=-0.5, vmax=len(legend) - 0.5)
     FigureCanvasAgg(figure)
     for index, (label, cells) in enumerate(panels.items()):
         axis = figure.add_subplot(rows, cols, index + 1)
@@ -263,12 +290,15 @@ def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int
         grid = np.full((max(r) - min(r) + 1, max(c) - min(c) + 1), np.nan)
         for row, col, value in cells:
             grid[row - min(r), col - min(c)] = value
-        axis.imshow(grid, cmap="RdYlGn_r", vmin=0, vmax=1, interpolation="nearest")
+        axis.imshow(grid, interpolation="nearest", **shading)
         axis.set_title(label, fontsize=8)
         axis.set_xticks([])
         axis.set_yticks([])
     figure.suptitle(title, fontsize=10)
-    figure.tight_layout()
+    if legend:
+        figure.legend(handles=[Patch(color=color, label=label) for label, color in legend],
+                      loc="lower center", ncol=3, fontsize=7, frameon=False)
+    figure.tight_layout(rect=(0, 0.22 * legend_rows / figure.get_figheight(), 1, 1))
     figure.savefig(path, format="png")
     return PublicFile(title, "image/png", "wafer-map", path)
 
@@ -316,6 +346,11 @@ def model_view(obs: Observation, csv_paths: dict[str, Path], entries: list[dict]
     the map/report artifact markdown. CSV downloads stay out of ``artifact_refs`` so the model pastes maps."""
     scope = dict(obs.scope)
     scope.pop("table_projections", None)
+    if "bin_fail_colors" in scope:  # the code lists are for the PNG renderer, not the model
+        colors = {k: v for k, v in scope["bin_fail_colors"].items() if k != "codes"}
+        counts = colors.get("die_counts", {})
+        colors["fails"] = {name: fail for name, fail in colors["fails"].items() if name in counts}
+        scope["bin_fail_colors"] = colors
     csv_ids = csv_artifact_ids(entries)
     tables = []
     for ref in obs.tables:
diff --git a/yield_addons/plugins/yield/tools/load_wafer_maps.py b/yield_addons/plugins/yield/tools/load_wafer_maps.py
index 03f57b8e1d..65ed51e952 100644
--- a/yield_addons/plugins/yield/tools/load_wafer_maps.py
+++ b/yield_addons/plugins/yield/tools/load_wafer_maps.py
@@ -493,6 +493,58 @@ def _load_symbol_patterns(cursor, rows: list[dict]) -> dict:
     return result
 
 
+FAIL_COLOR_SOURCE = "DF_BIN_SYMBOL_CD_REGEXP"
+FAIL_COLOR_TESTS = {"PT1H TEST": "PT1H", "PT1C TEST": "PT1C"}
+PASS_LABEL, OTHER_LABEL = "통과", "기타/미분류"
+PASS_COLOR, OTHER_COLOR = "#c7d8ce", "#9e9e9e"
+
+
+def _fail_color(rank: int) -> str:
+    # Golden-angle hues give each table-wide name rank its own color, the same in every map.
+    import colorsys
+
+    red, green, blue = colorsys.hls_to_rgb((rank * 0.381966) % 1, (0.42, 0.55, 0.32)[rank % 3], 0.7)
+    return f"#{round(red * 255):02x}{round(green * 255):02x}{round(blue * 255):02x}"
+
+
+def _load_fail_colors(cursor, pairs) -> dict:
+    """Code → fail name (lowest PRMT_SEQ wins) per (LOT_CD, test) for the bin map colors, or why it falls back."""
+    colors = dict(source=FAIL_COLOR_SOURCE, status="fallback", fallback_reason=None, fails={}, codes={})
+    try:
+        cursor.execute("SELECT DISTINCT LOT_CD, OPER_DESC, PRMT_NM, PRMT_SEQ, PRB_PRMT_SYM_CD "
+                       f"FROM {FAIL_COLOR_SOURCE}")
+        rows = cursor.fetchall()
+    except Exception as exc:
+        return dict(colors, fallback_reason=f"{FAIL_COLOR_SOURCE} 조회 실패: {str(exc).splitlines()[0][:200]}")
+    lists = {}
+    for lot_cd, oper, name, seq, codes in rows:
+        seq0, members = lists.setdefault((str(lot_cd), str(oper)), {}).get(str(name), (int(seq), set()))
+        members |= set(_text(codes).split(",")) if codes else set()
+        lists[str(lot_cd), str(oper)][str(name)] = (min(seq0, int(seq)), members)
+    ranks = {name: rank for rank, name in enumerate(sorted({str(row[2]) for row in rows}))}
+    missing = []
+    for lot_cd, test in sorted(pair for pair in pairs if all(pair)):
+        fails = lists.get((str(lot_cd), FAIL_COLOR_TESTS.get(str(test), str(test))))
+        if not fails:
+            missing.append(f"{lot_cd} {test}")
+            continue
+        by_code = colors["codes"][f"{lot_cd}|{test}"] = {}
+        for name, (seq, members) in sorted(fails.items(), key=lambda item: (item[1][0], item[0])):
+            for code in members:
+                by_code.setdefault(code, name)
+            known = colors["fails"].get(name)
+            colors["fails"][name] = dict(seq=min(seq, known["seq"]) if known else seq, color=_fail_color(ranks[name]))
+    if missing:
+        return dict(colors, fails={}, codes={}, fallback_reason=f"{FAIL_COLOR_SOURCE}에 행 없음: {', '.join(missing)}")
+    return dict(colors, status="applied") if colors["codes"] else dict(colors, fallback_reason="LOT_CD·검사 없음")
+
+
+def fail_class(die: dict, codes: dict) -> str:
+    if die["bin"] == PASS_BIN * 2:
+        return PASS_LABEL
+    return codes.get(f"{die['lot_cd']}|{die['oper']}", {}).get(die["bin"], OTHER_LABEL)
+
+
 @contextmanager
 def _open_map_source(args):
     where, binds = _filters(args)
@@ -544,6 +596,7 @@ def _open_map_source(args):
             patterns = _load_symbol_patterns(cursor, [{"lot_cd": prod, "oper": oper} for prod, oper in pairs])
         except Exception:
             patterns = {}
+        found["fail_colors"] = _load_fail_colors(cursor, pairs)
         sql = (
             "SELECT LOT_ID, WF_ID, LOT_CD, OPER_DET_DESC AS OPER, START_TM, END_TM, MAP_VAL_JSON "
             f"FROM DF_BIN_JSON WHERE {where} ORDER BY LOT_ID, WF_ID, {args.time_column.upper()}, START_TM, ROWID"
@@ -593,6 +646,11 @@ def _map_page_result(args, source_id, normalized, found, *, added_groups=None):
     }
     filters = args.model_dump(mode="json")
     artifacts, evidence_tables = [], []
+    fail_colors = found["fail_colors"]
+    if fail_colors["status"] == "applied":
+        counts = Counter(fail_class(die, fail_colors["codes"]) for die in normalized.die_rows)
+        counts.pop(PASS_LABEL, None)
+        fail_colors = dict(fail_colors, die_counts=dict(counts))
     wafer_groups = filters["wafer_groups"]
     selection, selection_rows = found.get("wafer_selection") or (None, [])
     if args.wafer_groups:
@@ -606,7 +664,7 @@ def _map_page_result(args, source_id, normalized, found, *, added_groups=None):
         from .map_bin_plot import grouped_binmaps
 
         artifact, evidence_tables = grouped_binmaps(normalized.die_rows, wafer_groups, source_id,
-                                                   added_groups=added_groups)
+                                                   added_groups=added_groups, fail_colors=fail_colors)
         artifacts.append(artifact)
     if selection is not None:
         evidence_tables.append(ResultTable(
@@ -647,7 +705,8 @@ def _map_page_result(args, source_id, normalized, found, *, added_groups=None):
         artifacts=artifacts,
         summary=map_summary(args, facts),
         scope={"wafer_maps": facts, "filters": filters,
-               "map_measurements": map_measurements({None: normalized.die_rows}), "bin_value_counts": bins},
+               "map_measurements": map_measurements({None: normalized.die_rows}), "bin_value_counts": bins,
+               "bin_fail_colors": fail_colors},
         status=status,
     )
 
diff --git a/yield_addons/plugins/yield/tools/map_bin_plot.py b/yield_addons/plugins/yield/tools/map_bin_plot.py
index 593601f329..0089f54394 100644
--- a/yield_addons/plugins/yield/tools/map_bin_plot.py
+++ b/yield_addons/plugins/yield/tools/map_bin_plot.py
@@ -1,5 +1,5 @@
 """Render individual DF_BIN_JSON measurements with their original coordinates and bin symbols."""
-from collections import defaultdict
+from collections import Counter, defaultdict
 from html import escape
 from itertools import groupby
 import json
@@ -12,9 +12,10 @@ from ..domain.bin_mapping import PASS_BIN
 from .types import WAFER_MAP_CONTRACT_VERSION
 from .types import ResultTable
 from .map_aggregate_plot import _coordinate_axis
+from .load_wafer_maps import OTHER_COLOR, OTHER_LABEL, PASS_COLOR, PASS_LABEL, fail_class
 
 
-def _trace(dies, label):
+def _trace(dies, label, classes=None):
     x = _coordinate_axis(die['col'] for die in dies)
     y = _coordinate_axis(die['row'] for die in dies)
     xi = {coordinate: i for i, coordinate in enumerate(x)}
@@ -26,13 +27,31 @@ def _trace(dies, label):
         left, right = die['left_bin'], die['right_bin']
         z[row][col] = int(left != PASS_BIN) + 2 * int(right != PASS_BIN)
         bins[row][col] = [left, right]
+        if classes is not None:
+            name = classes['name'](die)
+            z[row][col] = classes['index'][name]
+            bins[row][col].append(name)
+    hover = '좌측 BIN %{customdata[0]} · 우측 BIN %{customdata[1]}' + ('' if classes is None else '<br>%{customdata[2]}')
     meta = {k: dies[0][k] for k in ('lot_id', 'wf_id', 'oper', 'measurement_id', 'start_tm', 'end_tm')}
     return go.Heatmap(x=x, y=y, z=z, customdata=bins, meta=dict(label=label, **meta),
         coloraxis='coloraxis', hoverongaps=False,
-        hovertemplate='행 %{y} · 열 %{x}<br>좌측 BIN %{customdata[0]} · 우측 BIN %{customdata[1]}<extra></extra>')
+        hovertemplate='행 %{y} · 열 %{x}<br>' + hover + '<extra></extra>')
 
 
-def grouped_binmaps(die_rows, groups, source_id, *, added_groups=None):
+def _fail_classes(panels, fail_colors):
+    """One shared category index for the figure: pass, then the fails drawn here by PRMT_SEQ, then unclassified."""
+    if not fail_colors or fail_colors['status'] != 'applied':
+        return None
+    fails, codes = fail_colors['fails'], fail_colors['codes']
+    counts = Counter(fail_class(die, codes) for selected in panels.values() for dies in selected.values() for die in dies)
+    names = sorted((name for name in counts if name in fails), key=lambda name: (fails[name]['seq'], name))
+    names = [PASS_LABEL] * (PASS_LABEL in counts) + names + [OTHER_LABEL] * (OTHER_LABEL in counts)
+    colors = {**{name: fails[name]['color'] for name in fails}, PASS_LABEL: PASS_COLOR, OTHER_LABEL: OTHER_COLOR}
+    return dict(name=lambda die: fail_class(die, codes), index={name: i for i, name in enumerate(names)},
+                colors=[colors[name] for name in names], ticktext=[f'{name} ({counts[name]})' for name in names])
+
+
+def grouped_binmaps(die_rows, groups, source_id, *, added_groups=None, fail_colors=None):
     measurements = defaultdict(list)
     for _, rows in groupby(die_rows, key=itemgetter('measurement_id')):
         dies = list(rows)
@@ -47,6 +66,7 @@ def grouped_binmaps(die_rows, groups, source_id, *, added_groups=None):
     is_saved_item = added_groups is not None
     added = {(group['lot_id'], wf) for group in (added_groups or []) for wf in group['wf_ids']}
     columns = min(3 if is_saved_item else 2, max(len(selected) for selected in panels.values()))
+    classes = _fail_classes(panels, fail_colors)
     titles, traces, members, manifest = [], [], [], []
     for label, selected in panels.items():
         if not selected:
@@ -55,7 +75,7 @@ def grouped_binmaps(die_rows, groups, source_id, *, added_groups=None):
         for identity, dies in selected.items():
             d = dies[0]
             position = len(titles)
-            traces.append((position // columns + 1, position % columns + 1, _trace(dies, label)))
+            traces.append((position // columns + 1, position % columns + 1, _trace(dies, label, classes)))
             title = f"{escape(label)} · {escape(d['lot_id'])} #{d['wf_id']}"
             if is_saved_item:
                 title = f"{escape(d['lot_id'])} · W{int(d['wf_id']):02d}"
@@ -75,7 +95,11 @@ def grouped_binmaps(die_rows, groups, source_id, *, added_groups=None):
     for row, col, trace in traces:
         figure.add_trace(trace, row=row, col=col)
     colors = ['#c7d8ce', '#e69443', '#697bd1', '#b14559']
-    scale = [(position, color) for i, color in enumerate(colors) for position in (i/4, (i+1)/4)]
+    ticktext = ['통과', '좌측 불량', '우측 불량', '양측 불량']
+    if classes is not None:
+        colors, ticktext = classes['colors'], classes['ticktext']
+    n = len(colors)
+    scale = [(position, color) for i, color in enumerate(colors) for position in (i/n, (i+1)/n)]
     figure.update_xaxes(constrain='domain', showgrid=False, zeroline=False)
     figure.for_each_yaxis(lambda axis: axis.update(scaleanchor=axis.anchor, scaleratio=1,
         autorange='reversed', constrain='domain', showgrid=False, zeroline=False))
@@ -85,9 +109,9 @@ def grouped_binmaps(die_rows, groups, source_id, *, added_groups=None):
         wafer_count = len({(m['lot_id'], m['wf_id']) for m in members})
         title = f"{groups[0]['label']} · {title} · {wafer_count}장"
     figure.update_layout(title=escape(title), template='plotly_white', autosize=True, height=120 + rows * 320,
-        margin=dict(l=40, r=30, t=95, b=35), coloraxis=dict(cmin=-0.5, cmax=3.5, colorscale=scale,
-            colorbar=dict(tickvals=[0, 1, 2, 3], ticktext=['통과', '좌측 불량', '우측 불량', '양측 불량'],
-                          thickness=12, len=min(1, 0.9 / rows))))
+        margin=dict(l=40, r=30, t=95, b=35), coloraxis=dict(cmin=-0.5, cmax=n - 0.5, colorscale=scale,
+            colorbar=dict(tickvals=list(range(n)), ticktext=ticktext,
+                          thickness=12, len=min(1, max(0.9, n * 0.05) / rows))))
     report_height = """document.body.style.margin = '0';
         const height = document.getElementById('{plot_id}').offsetHeight;
         window.parent.postMessage({type: 'yield-table-height', height}, '*');"""
diff --git a/yield_addons/plugins/yield/tools/map_page_result.py b/yield_addons/plugins/yield/tools/map_page_result.py
index adbcf57bc3..4e1426104a 100644
--- a/yield_addons/plugins/yield/tools/map_page_result.py
+++ b/yield_addons/plugins/yield/tools/map_page_result.py
@@ -87,7 +87,7 @@ def finalize_map_pages(pages, args, *, spool_dir):
     directory = Path(spool_dir)
     die_path = directory / "dies.jsonl"
     digest = hashlib.sha256()
-    bins, measurements_by_lot = Counter(), Counter()
+    bins, measurements_by_lot, fail_counts = Counter(), Counter(), Counter()
     wafers_by_lot = defaultdict(set)
     row_range = col_range = None
     members, manifests, artifacts = [], {}, []
@@ -112,6 +112,7 @@ def finalize_map_pages(pages, args, *, spool_dir):
             duplicates += facts["duplicate_measurement_count"]
             total_dies += facts["die_count"]
             bins.update(page.scope["bin_value_counts"])
+            fail_counts.update(page.scope["bin_fail_colors"].get("die_counts", {}))
             row_range = _union_range(row_range, facts["row_range"])
             col_range = _union_range(col_range, facts["col_range"])
             measurement_preview.extend(page.scope["map_measurements"]["preview_rows"][:10-len(measurement_preview)])
@@ -159,6 +160,8 @@ def finalize_map_pages(pages, args, *, spool_dir):
         facts.update(scan_error=scan_error, truncation_reason="scan_error")
 
     scope = dict(last.scope, wafer_maps=facts, bin_value_counts=dict(sorted(bins.items())))
+    if "die_counts" in scope["bin_fail_colors"]:
+        scope["bin_fail_colors"] = dict(scope["bin_fail_colors"], die_counts=dict(fail_counts))
     observed = sum(measurements_by_lot.values())
     scope["map_measurements"] = dict(scope["map_measurements"], measurement_count=observed,
                                      preview_rows=measurement_preview, truncated=observed > len(measurement_preview))
diff --git a/yield_addons/tests/test_bin_fail_colors.py b/yield_addons/tests/test_bin_fail_colors.py
new file mode 100644
index 0000000000..2191824870
--- /dev/null
+++ b/yield_addons/tests/test_bin_fail_colors.py
@@ -0,0 +1,96 @@
+"""Wafer bin maps (HTML and PNG) color each die by the DF_BIN_SYMBOL_CD_REGEXP fail its left+right code is listed under."""
+import json
+import sqlite3
+from pathlib import Path
+
+from test_yield_plugin import call, registered  # registered is a fixture
+
+GROUPS = [{"label": "A", "lot_id": "LOTA", "wf_ids": [1, 2]}]  # fake maps: 3 fail dies, all coded 'AB'
+
+
+def _fail_table(tmp_path, rows):
+    with sqlite3.connect(tmp_path / "oracle.db") as db:
+        db.execute("CREATE TABLE DF_BIN_SYMBOL_CD_REGEXP (fab, lot_cd, oper_desc, prmt_nm, prmt_seq, prb_prmt_sym_cd)")
+        db.executemany("INSERT INTO DF_BIN_SYMBOL_CD_REGEXP VALUES (?, ?, ?, ?, ?, ?)", rows)
+
+
+def _maps(registered):
+    result = call(registered, "load_wafer_maps", oper="PT1H TEST", wafer_groups=GROUPS)
+    assert result["status"] == "success", result
+    html = next(ref for ref in result["artifact_refs"] if ref["mime"] == "text/html")
+    png = next(ref for ref in result["artifact_refs"] if ref["mime"] == "image/png")
+    directory = Path(result["result_dir"])
+    return result, (directory / html["filename"]).read_text(encoding="utf-8"), directory / png["filename"]
+
+
+def _ticktext(html):
+    start = html.index('"ticktext":') + len('"ticktext":')
+    return json.JSONDecoder().raw_decode(html[start:].lstrip())[0]
+
+
+def _png_colors(path):
+    from matplotlib.image import imread
+
+    pixels = imread(path)[..., :3].reshape(-1, 3)
+    return {"#{:02x}{:02x}{:02x}".format(*(round(v * 255) for v in pixel)) for pixel in pixels}
+
+
+def test_die_takes_the_lowest_prmt_seq_fail_listing_its_code(registered, workdir, tmp_path):
+    _fail_table(tmp_path, [
+        ("M14", "4SS", "PT1H", "LATE(A)", 9, "A?,AB"),
+        ("M16", "4SS", "PT1H", "LATE(A)", 9, "A?,AB"),
+        ("M14", "4SS", "PT1H", "EARLY(B)", 3, "?B,AB"),
+        ("M14", "4SS", "PT1H", "UNSEEN(C)", 4, None),
+    ])
+    result, html, png = _maps(registered)
+    colors = result["scope"]["bin_fail_colors"]
+    assert colors["status"] == "applied" and colors["die_counts"] == {"EARLY(B)": 3}
+    assert list(colors["fails"]) == ["EARLY(B)"] and "codes" not in colors
+    assert _ticktext(html) == ["통과 (47)", "EARLY(B) (3)"]
+    assert '"EARLY(B)"' in html  # hover carries the fail name next to the left/right bins
+    assert colors["fails"]["EARLY(B)"]["color"] in _png_colors(png)
+
+
+def test_code_on_no_list_is_gray_unclassified_and_counted(registered, workdir, tmp_path):
+    _fail_table(tmp_path, [("M14", "4SS", "PT1H", "EARLY(B)", 3, "?B,BB")])
+    result, html, png = _maps(registered)
+    assert result["scope"]["bin_fail_colors"]["die_counts"] == {"기타/미분류": 3}
+    assert _ticktext(html) == ["통과 (47)", "기타/미분류 (3)"]
+    assert "#9e9e9e" in _png_colors(png)
+
+
+def test_same_fail_name_keeps_its_color_across_lot_codes(registered, workdir, tmp_path):
+    _fail_table(tmp_path, [
+        ("M14", "4SS", "PT1H", "EARLY(B)", 3, "AB"),
+        ("M14", "5TT", "PT1H", "EARLY(B)", 40, "AB"),
+        ("M14", "5TT", "PT1H", "OTHER(Z)", 1, "AB"),
+    ])
+    first = _maps(registered)[0]["scope"]["bin_fail_colors"]["fails"]["EARLY(B)"]["color"]
+    with sqlite3.connect(tmp_path / "oracle.db") as db:
+        db.execute("UPDATE DF_BIN_JSON SET lot_cd = '5TT'")
+    second = _maps(registered)[0]["scope"]["bin_fail_colors"]
+    assert second["die_counts"] == {"OTHER(Z)": 3}  # 5TT lists 'AB' under OTHER(Z) first
+    assert first not in {fail["color"] for name, fail in second["fails"].items() if name != "EARLY(B)"}
+
+
+def test_missing_table_falls_back_to_the_left_right_colors_and_says_so(registered, workdir, tmp_path):
+    result, html, png = _maps(registered)
+    colors = result["scope"]["bin_fail_colors"]
+    assert colors["status"] == "fallback" and "DF_BIN_SYMBOL_CD_REGEXP" in colors["fallback_reason"]
+    assert _ticktext(html) == ["통과", "좌측 불량", "우측 불량", "양측 불량"]
+    assert png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
+
+
+def test_lot_code_without_rows_falls_back_and_names_it(registered, workdir, tmp_path):
+    _fail_table(tmp_path, [("M14", "5TT", "PT1H", "EARLY(B)", 3, "AB")])
+    result, html, _ = _maps(registered)
+    colors = result["scope"]["bin_fail_colors"]
+    assert colors["status"] == "fallback" and "4SS PT1H TEST" in colors["fallback_reason"]
+    assert _ticktext(html) == ["통과", "좌측 불량", "우측 불량", "양측 불량"]
+
+
+def test_paged_result_sums_fail_counts_over_every_page(registered, workdir, tmp_path):
+    _fail_table(tmp_path, [("M14", "4SS", "PT1H", "EARLY(B)", 3, "AB")])
+    result = call(registered, "load_wafer_maps", oper="PT1H TEST", wafer_groups=GROUPS, max_measurements=1)
+    assert result["scope"]["wafer_maps"]["page_count"] == 2, result["scope"]["wafer_maps"]
+    assert result["scope"]["bin_fail_colors"]["die_counts"] == {"EARLY(B)": 3}
````

### P2. wafer 아이템 (WK-S3)

원본 커밋 `c4a9283e83` (2026-12-12). 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/config.yaml.template b/yield_addons/config.yaml.template
index 49a4723f5e..51e2ea2646 100644
--- a/yield_addons/config.yaml.template
+++ b/yield_addons/config.yaml.template
@@ -13,6 +13,8 @@ model:
 plugins:
   enabled:
     - yield
+  # Saved wafer items reuse the kanban_create/kanban_comment/kanban_list names the Y-Agent screen draws a card for.
+  entries: {yield: {allow_tool_override: true}}
 
 # The CLI, the TUI and the dashboard chat all resolve tools from platform_toolsets.cli.
 # "yield" is the toolset the plugin registers its tools under.
diff --git a/yield_addons/plugins/yield/__init__.py b/yield_addons/plugins/yield/__init__.py
index efcdecb76e..d55fa99037 100644
--- a/yield_addons/plugins/yield/__init__.py
+++ b/yield_addons/plugins/yield/__init__.py
@@ -8,6 +8,7 @@ from __future__ import annotations
 
 import asyncio
 import json
+import logging
 import os
 import shlex
 import sys
@@ -222,6 +223,13 @@ def register(ctx):
         ctx.register_tool(name=schema["name"], toolset=TOOLSET, schema=schema,
                           handler=partial(_handler, plugin, schema["name"]), is_async=True,
                           description=schema["description"])
+    if ctx.has_capability("tools.override"):  # the screen's card needs the kanban_create/kanban_comment names
+        from .wafer_items import register as register_wafer_items
+
+        register_wafer_items(ctx, TOOLSET)
+    else:
+        logging.getLogger(__name__).warning(
+            "yield: saved wafer items are off; set plugins.entries.yield.allow_tool_override: true in config.yaml")
     ctx.register_hook("pre_llm_call", plugin.pre_llm_call)
     ctx.register_system_prompt_section("yield.behavior", _note("behavior.md"))
     ctx.register_system_prompt_section("yield.files", FILES_NOTE)
diff --git a/yield_addons/plugins/yield/instructions/behavior.md b/yield_addons/plugins/yield/instructions/behavior.md
index 410e5311fb..930b6cc569 100644
--- a/yield_addons/plugins/yield/instructions/behavior.md
+++ b/yield_addons/plugins/yield/instructions/behavior.md
@@ -10,6 +10,7 @@
 - 측정 기록으로 고른 wafer의 맵은 load_wafer_maps의 wafer_groups에 고른 LOT/wafer 쌍을 그대로 넣고, 고를 때 쓴 검사(oper)와 측정 기간을 함께 넘긴다. lot_ids로 넓히거나 기간을 빼지 않는다. 고를 때 ALIAS_LOT_ID도 함께 조회하고, LOT_ID와 다르면 그 값을 alias_lot_id로 넘긴다. 검사가 여럿이면 검사마다 그 검사로 조회한 결과로 wafer_groups를 따로 만들고, 목록이 같아 보여도 한 검사의 목록을 다른 검사에 쓰지 않는다.
 - wafer 수는 선정 출처(고른 결과의 distinct LOT/wafer)와 결과의 wafer_selection 비교로 답한다. 맵에 그려진 장수를 선정 수로 말하지 않는다. 일치·맵 없음·맵에만 있음·alias 후보 수를 함께 밝힌다.
 - DF_BIN_JSON은 원천 데이터 특성상 다른 LOT ID(예: 스플릿 lot의 부모 LOT)로 wafer를 저장할 수 있다. alias 후보는 근거(같은 wafer 번호, alias 관계)와 함께 후보로만 보여 주고, 합칠지는 사용자에게 묻는다. 시각만으로 wafer를 연결하지 않는다.
+- 불량(또는 사용자가 이름 붙인) wafer 묶음의 등록·조회는 kanban_create/kanban_comment/kanban_list로 하고, 다시 볼 때는 그 id를 wafer_item_id로 load_wafer_maps에 넘긴다.
 - 데이터가 왜 없는지 추측하지 않는다. 도구 결과에 근거가 없으면 모른다고 말한다.
 - 도구가 시각 오류를 돌려주면 지적된 인자만 고쳐 다시 호출하고 다른 인자(특히 기간)는 그대로 둔다.
 
diff --git a/yield_addons/plugins/yield/tools/load_wafer_maps.py b/yield_addons/plugins/yield/tools/load_wafer_maps.py
index 65ed51e952..0a41fc9e65 100644
--- a/yield_addons/plugins/yield/tools/load_wafer_maps.py
+++ b/yield_addons/plugins/yield/tools/load_wafer_maps.py
@@ -131,6 +131,9 @@ class LoadWaferMapsInput(Contract):
         "The authoritative membership key is lot_summary.lot_id = DF_BIN_JSON.LOT_ID (exact); "
         "lot_map_coverage covers the full selection regardless of the raw map page size."
     ))
+    wafer_item_id: str | None = Field(default=None, min_length=1, max_length=100, description=(
+        "Id of a saved wafer item (kanban_create/kanban_list). Reads all of its saved LOT/wafer pairs and its "
+        "oper; omit other wafer selectors."))
     wafer_groups: list[WaferGroup] = Field(default_factory=list, max_length=100, description=(
         "For individual maps of named or remembered groups, send each label and its exact LOT/wafer pairs. "
         "Repeat the label for different lots in the same group. Wafers chosen by an earlier lookup "
@@ -192,7 +195,9 @@ class LoadWaferMapsInput(Contract):
     def valid_range(self):
         if self.lot_result_id and (self.lot_ids or self.wafer_groups):
             raise ValueError("Choose only one LOT selection source.")
-        if self.aggregate is None and not (self.lot_ids or self.wafer_groups or self.lot_result_id):
+        if self.wafer_item_id and (self.lot_result_id or self.wafer_groups or self.lot_ids or self.wf_ids or self.aggregate):
+            raise ValueError("wafer_item_id is the complete wafer selection; omit other selectors and aggregate.")
+        if self.aggregate is None and not (self.lot_ids or self.wafer_groups or self.lot_result_id or self.wafer_item_id):
             raise ValueError("lot_ids or wafer_groups or a saved selection is required for raw wafer maps; use aggregate for a cumulative map.")
         if self.wafer_groups and (self.aggregate is not None or self.lot_ids or self.wf_ids):
             raise ValueError("Use wafer_groups alone to select individual LOT/wafer pairs.")
@@ -200,7 +205,7 @@ class LoadWaferMapsInput(Contract):
         if sum((self.recent_weeks is not None, self.all_time, dated)) > 1:
             raise ValueError("Choose one period: recent_weeks, start_time/end_time, or all_time.")
         if self.recent_weeks is not None and (self.time_column != "end_tm" or
-                not (self.lot_cd and self.oper)):
+                not (self.wafer_item_id or (self.lot_cd and self.oper))):
             raise ValueError("recent_weeks requires lot_cd, oper and time_column=end_tm.")
         if self.aggregate is not None and not (self.lot_ids or self.lot_result_id):
             if not self.lot_cd or not self.oper or not (self.recent_weeks or dated or self.all_time):
@@ -763,6 +768,16 @@ async def load_wafer_maps(args, ctx):
         result.source_result_ids = [args.lot_result_id]
         result.scope["selected_lot_count"] = len(lots)
         return result
+    if args.wafer_item_id:
+        from ..wafer_items import read_item
+
+        item = read_item(args.wafer_item_id)
+        args = LoadWaferMapsInput.model_validate({
+            **args.model_dump(exclude={"wafer_item_id"}), "wafer_groups": item["wafer_groups"],
+            "oper": args.oper or item["oper"]})
+        result = await _run_maps(args, source_id)
+        result.scope["wafer_item_id"] = item["id"]
+        return result
     return await _run_maps(args, source_id)
 
 
@@ -787,6 +802,7 @@ def register(registry):
         "lot_ids/wf_ids는 특정 웨이퍼를 지정할 때의 선택 필터다. 개별 binmap은 aggregate를 생략하고 lot_ids로 "
         "원본 die 표와 측정별 DF_BIN_JSON 통과 비율을 읽는다. 명명한 개별 맵은 wafer_groups에 "
         "각 label, lot_id, wf_ids를 함께 전달하면 해당 조합의 완성된 맵을 반환한다. "
+        "저장된 wafer 아이템(불량 등)의 맵은 wafer_item_id에 그 아이템 id를 넣는다. "
         "다른 조회(query_db 등)로 고른 wafer의 맵은 wafer_groups에 고른 LOT/wafer 쌍을 그대로 넣고, 고를 때 쓴 "
         "검사(oper)와 측정 기간(start_time/end_time)을 함께 넘긴다. lot_ids로 넓히거나 기간을 빼지 않는다. "
         "이 선정 계약은 스킬·메모리에 적힌 다른 요령보다 우선한다. 결과의 wafer_selection은 요청 wafer 대비 "
diff --git a/yield_addons/plugins/yield/wafer_items.py b/yield_addons/plugins/yield/wafer_items.py
new file mode 100644
index 0000000000..b0e875853d
--- /dev/null
+++ b/yield_addons/plugins/yield/wafer_items.py
@@ -0,0 +1,147 @@
+"""Saved LOT/wafer items (불량 등 사용자가 이름 붙인 wafer 묶음), ported from yield-agent's web_kanban.
+
+Each employee's dashboard runs with its own HERMES_HOME (router.py), so the store under get_hermes_home()
+is that employee's alone. The tools keep the kanban_create/kanban_comment/kanban_list names because the
+Y-Agent screen draws a wafer card from those results (yagent_frontend/.../wafer-item-card.tsx).
+"""
+from __future__ import annotations
+
+import json
+import sqlite3
+import uuid
+from contextlib import closing
+from functools import partial
+from pathlib import Path
+from typing import Annotated
+
+from pydantic import Field, ValidationError
+
+from .tools.types import Contract
+
+
+class Pair(Contract):
+    """The exact LOT/wafer pairs are the item; the product needs no saving (a LOT ID once landed there)."""
+
+    lot_id: str = Field(min_length=1, max_length=100, description="Exact DF_BIN_JSON.LOT_ID.")
+    wf_ids: list[Annotated[int, Field(strict=True, ge=0)]] = Field(min_length=1, max_length=100)
+
+
+class Create(Contract):
+    title: str = Field(min_length=1, max_length=100, description="Item name, e.g. 불량 or the name the user gave.")
+    wafer_groups: list[Pair] = Field(min_length=1, max_length=100)
+    oper: str | None = Field(default=None, min_length=1, max_length=100,
+                             description="Exact DF_BIN_JSON.OPER_DET_DESC the wafers were viewed with, if known.")
+
+
+class Comment(Contract):
+    task_id: str = Field(min_length=1, max_length=100)
+    wafer_groups: list[Pair] = Field(min_length=1, max_length=100)
+
+
+class ListItems(Contract):
+    title: str | None = Field(default=None, description="Exact item name, if known.")
+
+
+TOOLS = {
+    "kanban_create": (Create, "Save a named group of exact LOT/wafer pairs (e.g. wafers the user calls 불량) as a "
+                      "personal item that stays available in later chats. An existing item with the same title gets "
+                      "the wafers added. Pass oper when known."),
+    "kanban_comment": (Comment, "Add exact LOT/wafer pairs to a saved item by its id."),
+    "kanban_list": (ListItems, "Find saved wafer items across chats: id, title, wafer count, oper. "
+                    "Show an item's maps with load_wafer_maps(wafer_item_id=id)."),
+}
+
+
+def store_path() -> Path:
+    from hermes_constants import get_hermes_home
+
+    return get_hermes_home() / "yield" / "wafer_items.db"
+
+
+def _connect():
+    path = store_path()
+    path.parent.mkdir(parents=True, exist_ok=True)
+    conn = sqlite3.connect(path)
+    conn.row_factory = sqlite3.Row
+    conn.executescript(
+        "CREATE TABLE IF NOT EXISTS items (id TEXT PRIMARY KEY, title TEXT NOT NULL, title_key TEXT UNIQUE NOT NULL,"
+        " oper TEXT);"
+        "CREATE TABLE IF NOT EXISTS members (item_id TEXT NOT NULL, lot_id TEXT NOT NULL, wf_id INTEGER NOT NULL,"
+        " seq INTEGER PRIMARY KEY AUTOINCREMENT, UNIQUE (item_id, lot_id, wf_id));")
+    return conn
+
+
+def _groups(title, pairs):
+    by_lot: dict[str, list[int]] = {}
+    for lot, wf in pairs:
+        by_lot.setdefault(lot, []).append(wf)
+    return [dict(label=title, lot_id=lot, wf_ids=wfs) for lot, wfs in by_lot.items()]
+
+
+def _item(conn, item_id, added=()):
+    row = conn.execute("SELECT id, title, oper FROM items WHERE id=?", (item_id,)).fetchone()
+    if row is None:
+        raise LookupError(f"No saved wafer item {item_id!r}.")
+    pairs = [(r["lot_id"], r["wf_id"]) for r in
+             conn.execute("SELECT lot_id, wf_id FROM members WHERE item_id=? ORDER BY seq", (item_id,))]
+    return dict(id=row["id"], title=row["title"], oper=row["oper"], wafer_count=len(pairs),
+                wafer_groups=_groups(row["title"], pairs), added_wafer_groups=_groups(row["title"], added))
+
+
+def read_item(item_id: str) -> dict:
+    if not store_path().is_file():
+        raise LookupError(f"No saved wafer item {item_id!r}.")
+    with closing(_connect()) as conn:
+        return _item(conn, item_id)
+
+
+def _add(conn, item_id, groups):
+    added = []
+    for group in groups:
+        for wf in group.wf_ids:
+            if conn.execute("INSERT OR IGNORE INTO members (item_id, lot_id, wf_id) VALUES (?, ?, ?)",
+                            (item_id, group.lot_id, wf)).rowcount:
+                added.append((group.lot_id, wf))
+    return _item(conn, item_id, added)
+
+
+def _create(conn, cmd: Create):
+    key = cmd.title.strip().casefold()
+    row = conn.execute("SELECT id, oper FROM items WHERE title_key=?", (key,)).fetchone()
+    if row is None:
+        item_id = "t_" + uuid.uuid4().hex[:8]
+        conn.execute("INSERT INTO items VALUES (?, ?, ?, ?)", (item_id, cmd.title.strip(), key, cmd.oper))
+    else:
+        item_id = row["id"]
+        if cmd.oper is not None and row["oper"] is not None and cmd.oper != row["oper"]:
+            raise ValueError(f"Item {cmd.title!r} is saved with oper={row['oper']!r}; use another title.")
+        conn.execute("UPDATE items SET oper=COALESCE(oper, ?) WHERE id=?", (cmd.oper, item_id))
+    return _add(conn, item_id, cmd.wafer_groups)
+
+
+def _list(conn, cmd: ListItems):
+    where, binds = ("WHERE title_key=?", (cmd.title.strip().casefold(),)) if cmd.title else ("", ())
+    items = [_item(conn, row["id"]) for row in conn.execute(f"SELECT id FROM items {where} ORDER BY rowid DESC", binds)]
+    return dict(status="success", items=[{k: v for k, v in item.items() if k != "added_wafer_groups"} for item in items])
+
+
+def handle(name, args, **_):
+    model, _ = TOOLS[name]
+    try:
+        cmd = model.model_validate(args)
+        with closing(_connect()) as conn, conn:
+            if isinstance(cmd, ListItems):
+                result = _list(conn, cmd)
+            else:
+                item = _create(conn, cmd) if isinstance(cmd, Create) else _add(conn, _item(conn, cmd.task_id)["id"], cmd.wafer_groups)
+                result = dict(status="success", task_id=item["id"], wafer_item=item)
+    except (ValidationError, ValueError, LookupError) as exc:
+        result = dict(status="error", error=str(exc))
+    return json.dumps(result, ensure_ascii=False)
+
+
+def register(ctx, toolset):
+    for name, (model, description) in TOOLS.items():
+        schema = dict(name=name, description=description, parameters=model.model_json_schema())
+        ctx.register_tool(name=name, toolset=toolset, schema=schema, handler=partial(handle, name),
+                          description=description, override=True)
diff --git a/yield_addons/tests/test_wafer_items.py b/yield_addons/tests/test_wafer_items.py
new file mode 100644
index 0000000000..53158df5fa
--- /dev/null
+++ b/yield_addons/tests/test_wafer_items.py
@@ -0,0 +1,87 @@
+"""Saved wafer items: what the model registers, what the Y-Agent card reads, and the maps it brings back per employee."""
+import json
+
+import pytest
+
+from conftest import load_plugin, plugin_module
+from test_yield_plugin import RecordingContext, call, registered
+
+A, B = "E2001", "E2002"
+
+
+@pytest.fixture
+def employee(tmp_path, monkeypatch, workdir):
+    def act_as(number):
+        monkeypatch.setenv("HERMES_HOME", str(tmp_path / number / ".hermes"))
+    act_as(A)
+    return act_as
+
+
+def item_call(ctx, name, **args):
+    return json.loads(ctx.tools[name]["handler"](args, task_id=None, session_id="s1"))
+
+
+def card(result):
+    """The checks wafer-item-card.tsx savedItem() makes before it draws a card."""
+    item = result["wafer_item"]
+    assert result["status"] == "success"
+    assert isinstance(item["id"], str) and isinstance(item["title"], str)
+    assert item["wafer_count"] == sum(len(g["wf_ids"]) for g in item["wafer_groups"])
+    return {g["lot_id"]: g["wf_ids"] for g in item["wafer_groups"]}, {g["lot_id"]: g["wf_ids"] for g in item["added_wafer_groups"]}
+
+
+def test_register_then_add_gives_the_screen_card(registered, employee):
+    first = item_call(registered, "kanban_create", title="불량", oper="PT1H TEST",
+                      wafer_groups=[{"lot_id": "LOTA", "wf_ids": [1, 2]}])
+    assert card(first) == ({"LOTA": [1, 2]}, {"LOTA": [1, 2]})
+    more = item_call(registered, "kanban_comment", task_id=first["task_id"],
+                     wafer_groups=[{"lot_id": "LOTA", "wf_ids": [2]}, {"lot_id": "LOTB", "wf_ids": [1]}])
+    assert card(more) == ({"LOTA": [1, 2], "LOTB": [1]}, {"LOTB": [1]})
+    again = item_call(registered, "kanban_create", title=" 불량 ", wafer_groups=[{"lot_id": "LOTB", "wf_ids": [1]}])
+    assert again["task_id"] == first["task_id"] and card(again)[1] == {}
+
+
+def test_title_keeps_one_test_scope(registered, employee):
+    item_call(registered, "kanban_create", title="불량", oper="PT1H TEST", wafer_groups=[{"lot_id": "LOTA", "wf_ids": [1]}])
+    clash = item_call(registered, "kanban_create", title="불량", oper="OTHER", wafer_groups=[{"lot_id": "LOTA", "wf_ids": [2]}])
+    assert clash["status"] == "error" and "PT1H TEST" in clash["error"]
+
+
+def test_items_are_per_employee(registered, employee):
+    saved = item_call(registered, "kanban_create", title="불량", wafer_groups=[{"lot_id": "LOTA", "wf_ids": [1]}])
+    assert [i["id"] for i in item_call(registered, "kanban_list")["items"]] == [saved["task_id"]]
+    employee(B)
+    assert item_call(registered, "kanban_list")["items"] == []
+    assert item_call(registered, "kanban_comment", task_id=saved["task_id"],
+                     wafer_groups=[{"lot_id": "LOTA", "wf_ids": [2]}])["status"] == "error"
+    assert call(registered, "load_wafer_maps", wafer_item_id=saved["task_id"])["status"] == "error"
+
+
+def test_saved_item_brings_back_its_maps(registered, employee):
+    saved = item_call(registered, "kanban_create", title="불량", oper="PT1H TEST",
+                      wafer_groups=[{"lot_id": "LOTA", "wf_ids": [1, 2]}])
+    found = item_call(registered, "kanban_list", title="불량")["items"][0]
+    result = call(registered, "load_wafer_maps", session_id="other-chat", wafer_item_id=found["id"])
+    assert result["status"] == "success", result
+    assert result["scope"]["wafer_item_id"] == saved["task_id"]
+    assert result["scope"]["filters"]["oper"] == "PT1H TEST"
+    assert any(ref.endswith(".png") for ref in json.dumps(result["artifact_refs"]).split('"'))
+
+
+def test_wafer_item_id_is_the_whole_selection(registered, employee):
+    result = call(registered, "load_wafer_maps", wafer_item_id="t_x", lot_ids=["LOTA"])
+    assert result["status"] == "error" and "wafer_item_id" in result["error"]
+
+
+def test_without_override_consent_the_plugin_still_loads(fake_db):
+    class NoConsent(RecordingContext):
+        def has_capability(self, capability):
+            return False
+    ctx = NoConsent()
+    load_plugin().register(ctx)
+    assert "load_wafer_maps" in ctx.tools and "kanban_create" not in ctx.tools
+
+
+def test_saved_item_takes_recent_weeks_without_repeating_its_scope(fake_db):
+    maps = plugin_module("tools.load_wafer_maps")
+    assert maps.LoadWaferMapsInput(wafer_item_id="t_1", recent_weeks=2).recent_weeks == 2
diff --git a/yield_addons/tests/test_yield_plugin.py b/yield_addons/tests/test_yield_plugin.py
index a2faa313e1..5c6157238d 100644
--- a/yield_addons/tests/test_yield_plugin.py
+++ b/yield_addons/tests/test_yield_plugin.py
@@ -10,6 +10,7 @@ import pytest
 from conftest import plugin_module
 
 TOOLS = {"query_db", "list_tables", "load_wafer_maps", "render_yield_table", "query_lot_history"}
+WAFER_ITEM_TOOLS = {"kanban_create", "kanban_comment", "kanban_list"}
 
 
 class RecordingContext:
@@ -21,6 +22,9 @@ class RecordingContext:
     def register_tool(self, name, toolset, schema, handler, **kwargs):
         self.tools[name] = dict(toolset=toolset, schema=schema, handler=handler, **kwargs)
 
+    def has_capability(self, capability):
+        return capability == "tools.override"
+
     def register_hook(self, name, callback):
         self.hooks[name] = callback
 
@@ -41,8 +45,9 @@ def call(ctx, name, session_id="s1", **args):
 
 
 def test_register_uses_original_plugin_surface(registered):
-    assert set(registered.tools) == TOOLS
-    for name, entry in registered.tools.items():
+    assert set(registered.tools) == TOOLS | WAFER_ITEM_TOOLS
+    for name in TOOLS:
+        entry = registered.tools[name]
         assert entry["toolset"] == "yield" and entry["is_async"] is True
         assert entry["schema"]["name"] == name and entry["schema"]["parameters"]["type"] == "object"
     assert set(registered.hooks) == {"pre_llm_call"}
@@ -201,6 +206,6 @@ def test_original_loader_enables_plugin_and_sends_tools_to_model(tmp_path):
     report = json.loads(done.stdout[done.stdout.index("{"):])
     assert report["plugin"]["enabled"] is True and report["plugin"]["error"] is None
     assert report["plugin"]["source"] == "user"
-    assert set(report["yield_toolset_tools"]) == TOOLS
-    assert set(report["yield_tools_sent_to_model"]) == TOOLS
+    assert set(report["yield_toolset_tools"]) == TOOLS | WAFER_ITEM_TOOLS
+    assert set(report["yield_tools_sent_to_model"]) == TOOLS | WAFER_ITEM_TOOLS
     assert report["system_prompt_sections"] == ["yield.background", "yield.behavior", "yield.files"]
````

### P3. lot마다 PNG 한 장, 백엔드 (WK-S4)

원본 커밋 `aa8ed1ab34` (2026-12-14). 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/plugins/yield/results.py b/yield_addons/plugins/yield/results.py
index fe3f6e4e6e..1040ee7d47 100644
--- a/yield_addons/plugins/yield/results.py
+++ b/yield_addons/plugins/yield/results.py
@@ -25,6 +25,8 @@ from .tools.types import ResultTable, StreamedResultTable
 
 RESULTS_DIRNAME = "yield_results"
 MAX_PNG_PANELS = 24
+MAX_LOT_WAFERS = 25  # one raw bin map PNG per lot, 5x5
+MAX_LOT_PNGS = 12
 MANIFEST = "artifacts.json"
 MANIFEST_VERSION = 1
 API_PREFIX = "/api/plugins/yield"
@@ -230,27 +232,36 @@ def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
 
         fail_colors = obs.scope.get("bin_fail_colors") or {}
         applied = fail_colors.get("status") == "applied"
-        panels: dict[str, list[tuple[int, int, float]]] = {}
+        lots: dict[str, dict[int, list[tuple[int, int, Any]]]] = {}
+        all_lots = set()
         for row in _read_jsonl(directory / "wafer_map_dies.jsonl"):
-            key = f"{row['lot_id']} / WF {row['wf_id']}"
-            if key in panels or len(panels) < MAX_PNG_PANELS:
+            all_lots.add(row["lot_id"])
+            if row["lot_id"] in lots or len(lots) < MAX_LOT_PNGS:
                 value = fail_class(row, fail_colors["codes"]) if applied else (
                     0.0 if row["bin"] == PASS_BIN * 2 else 1.0)
-                panels.setdefault(key, []).append((row["row"], row["col"], value))
-        legend = None
-        if applied:
-            # Legend (and category index) covers only what these panels draw: pass, fails by PRMT_SEQ, unclassified.
-            fails = fail_colors["fails"]
-            counts = Counter(cell[2] for cells in panels.values() for cell in cells)
-            names = sorted((n for n in counts if n in fails), key=lambda n: (fails[n]["seq"], n))
-            names = [PASS_LABEL] * (PASS_LABEL in counts) + names + [OTHER_LABEL] * (OTHER_LABEL in counts)
-            colors = {**{n: fails[n]["color"] for n in fails}, PASS_LABEL: PASS_COLOR, OTHER_LABEL: OTHER_COLOR}
-            english = {PASS_LABEL: "PASS", OTHER_LABEL: "OTHER (unclassified)"}
-            legend = [(f"{english.get(n, n)} ({counts[n]})", colors[n]) for n in names]
-            index = {n: i for i, n in enumerate(names)}
-            panels = {key: [(r, c, index[n]) for r, c, n in cells] for key, cells in panels.items()}
-        title = "Wafer bin maps by fail name" if applied else "Wafer bin maps (red = fail)"
-        refs.append(_render_panels(directory / "wafer_binmaps.png", title, panels, legend))
+                lots.setdefault(row["lot_id"], {}).setdefault(row["wf_id"], []).append((row["row"], row["col"], value))
+        for number, (lot, wafers) in enumerate(lots.items(), 1):
+            shown = sorted(wafers)[:MAX_LOT_WAFERS]
+            panels = {f"{lot} / WF {wf}": wafers[wf] for wf in shown}
+            legend = None
+            if applied:
+                # Legend (and category index) covers only what these panels draw: pass, fails by PRMT_SEQ, unclassified.
+                fails = fail_colors["fails"]
+                counts = Counter(cell[2] for cells in panels.values() for cell in cells)
+                names = sorted((n for n in counts if n in fails), key=lambda n: (fails[n]["seq"], n))
+                names = [PASS_LABEL] * (PASS_LABEL in counts) + names + [OTHER_LABEL] * (OTHER_LABEL in counts)
+                colors = {**{n: fails[n]["color"] for n in fails}, PASS_LABEL: PASS_COLOR, OTHER_LABEL: OTHER_COLOR}
+                english = {PASS_LABEL: "PASS", OTHER_LABEL: "OTHER (unclassified)"}
+                legend = [(f"{english.get(n, n)} ({counts[n]})", colors[n]) for n in names]
+                index = {n: i for i, n in enumerate(names)}
+                panels = {key: [(r, c, index[n]) for r, c, n in cells] for key, cells in panels.items()}
+            title = f"{lot} wafer bin maps by fail name" if applied else f"{lot} wafer bin maps (red = fail)"
+            if len(wafers) > len(shown):
+                title += f" ({len(shown)}/{len(wafers)} wafers)"
+            if number == len(lots) and len(all_lots) > len(lots):
+                title += f" (PNG {len(lots)}/{len(all_lots)} lots)"
+            refs.append(_render_panels(directory / f"wafer_binmaps_{number:02d}_{_slug(lot)}.png", title, panels,
+                                       legend, max_cols=5))
     if "wafer_map_cells" in tables:
         labels = {g.get("group_id"): str(g.get("label") or g.get("group_id"))
                   for g in _read_jsonl(directory / "wafer_map_groups.jsonl")} if "wafer_map_groups" in tables else {}
@@ -265,7 +276,7 @@ def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
 
 
 def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int, float]]],
-                   legend: list[tuple[str, str]] | None = None) -> PublicFile:
+                   legend: list[tuple[str, str]] | None = None, max_cols: int = 6) -> PublicFile:
     import math
 
     import numpy as np
@@ -275,10 +286,11 @@ def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int
     from matplotlib.patches import Patch
 
     count = max(len(panels), 1)
-    cols = min(count, 6)
+    cols = min(count, max_cols)
     rows = math.ceil(count / cols)
     legend_rows = math.ceil(len(legend) / 3) if legend else 0
-    figure = Figure(figsize=(max(2.6 * cols, 7.8 if legend else 0), 2.8 * rows + 0.22 * legend_rows), dpi=110)
+    figure = Figure(figsize=(max(2.6 * cols, 7.8 if legend else 0, 0.1 * len(title)), 2.8 * rows + 0.22 * legend_rows),
+                    dpi=110)
     shading = dict(cmap="RdYlGn_r", vmin=0, vmax=1)
     if legend:
         shading = dict(cmap=ListedColormap([color for _, color in legend]), vmin=-0.5, vmax=len(legend) - 0.5)
@@ -298,7 +310,7 @@ def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int
     if legend:
         figure.legend(handles=[Patch(color=color, label=label) for label, color in legend],
                       loc="lower center", ncol=3, fontsize=7, frameon=False)
-    figure.tight_layout(rect=(0, 0.22 * legend_rows / figure.get_figheight(), 1, 1))
+    figure.tight_layout(rect=(0, 0.22 * legend_rows / figure.get_figheight(), 1, 1 - 0.3 / figure.get_figheight()))
     figure.savefig(path, format="png")
     return PublicFile(title, "image/png", "wafer-map", path)
 
diff --git a/yield_addons/tests/test_run_tool.py b/yield_addons/tests/test_run_tool.py
index be4b2ce9f4..741cc4925b 100644
--- a/yield_addons/tests/test_run_tool.py
+++ b/yield_addons/tests/test_run_tool.py
@@ -59,9 +59,9 @@ def test_defaults_come_from_session_env_and_cwd(runner, registered, workdir, mon
     assert meta["status"] == "success" and meta["tool"] == "load_wafer_maps"
     result_dir = Path(meta["result_dir"])
     assert result_dir == (workdir / "yield_results" / meta["result_id"]).resolve()
-    assert (result_dir / "wafer_binmaps.png").is_file()
+    assert (result_dir / "wafer_binmaps_01_LOTA.png").is_file()
     href = f"/api/plugins/yield/artifacts/{meta['result_id']}.01?session_id=s1"
-    assert f"![Wafer bin maps (red = fail)]({href})" in out.splitlines()
+    assert f"![LOTA wafer bin maps (red = fail)]({href})" in out.splitlines()
     assert "- Normalized wafer map dies (wafer_map_dies): 75 rows, wafer_map_dies.csv" in out
     assert (result_dir / "wafer_map_dies.csv").is_file()
     assert (result_dir / "background_report.txt").read_text(encoding="utf-8") == out
diff --git a/yield_addons/tests/test_wafer_png_per_lot.py b/yield_addons/tests/test_wafer_png_per_lot.py
new file mode 100644
index 0000000000..65e3b52f86
--- /dev/null
+++ b/yield_addons/tests/test_wafer_png_per_lot.py
@@ -0,0 +1,64 @@
+"""Raw die bin maps publish one 5x5 PNG per lot, so a full 25-wafer lot draws every wafer."""
+from pathlib import Path
+from types import SimpleNamespace
+
+import pytest
+
+from conftest import plugin_module
+
+
+def _dies(lots: dict[str, list[int]]) -> list[dict]:
+    return [{"measurement_id": f"{lot}-{wf}", "lot_id": lot, "wf_id": wf, "row": r, "col": c,
+             "bin": "11" if (r, c) != (0, 0) else "AB"}
+            for lot, wafers in lots.items() for wf in wafers for r in range(2) for c in range(2)]
+
+
+def _publish(tmp_path: Path, lots: dict[str, list[int]]) -> list[dict]:
+    results = plugin_module("results")
+    types = plugin_module("tools.types")
+    table = types.ResultTable(table_id="wafer_map_dies", title="dies", rows=_dies(lots), complete=True)
+    result = SimpleNamespace(status="success", summary="maps", scope={}, source_result_ids=[], tables=[table],
+                             artifacts=[])
+    view = results.publish(results.LocalResultStore(tmp_path), session_id="s1", run_id="r1",
+                           tool_name="load_wafer_maps", result=result, result_id="a" * 32)
+    pngs = [ref for ref in view["artifact_refs"] if ref["mime"] == "image/png"]
+    for ref in pngs:
+        assert (Path(view["result_dir"]) / ref["filename"]).read_bytes()[:4] == b"\x89PNG"
+        assert ref["markdown"] == f"![{ref['title']}]({ref['href']})"
+    return pngs
+
+
+def _size(tmp_path, ref):
+    from matplotlib.image import imread
+
+    return imread(Path(tmp_path) / ("a" * 32) / ref["filename"]).shape[:2]
+
+
+def test_one_lot_of_25_wafers_is_one_png_with_every_wafer(tmp_path):
+    pngs = _publish(tmp_path, {"LOTA": list(range(1, 26))})
+    assert [ref["title"] for ref in pngs] == ["LOTA wafer bin maps (red = fail)"]
+    height, width = _size(tmp_path, pngs[0])
+    assert height > width  # 5 columns x 5 rows plus the title, not 6 x 4
+
+
+def test_four_lots_are_four_pngs_in_lot_order(tmp_path):
+    lots = {lot: list(range(1, 26)) for lot in ["LOTD", "LOTA", "LOTC", "LOTB"]}
+    pngs = _publish(tmp_path, lots)
+    assert [ref["title"] for ref in pngs] == [f"{lot} wafer bin maps (red = fail)" for lot in lots]
+    assert [ref["artifact_id"] for ref in pngs] == [f"{'a' * 32}.{n:02d}" for n in range(1, 5)]
+    assert len({ref["filename"] for ref in pngs}) == 4
+
+
+def test_lot_over_25_wafers_draws_the_lowest_25_and_says_so(tmp_path):
+    pngs = _publish(tmp_path, {"LOTA": list(range(27, 0, -1))})
+    assert [ref["title"] for ref in pngs] == ["LOTA wafer bin maps (red = fail) (25/27 wafers)"]
+
+
+def test_lots_past_the_png_cap_are_named_on_the_last_png(tmp_path):
+    lots = {f"LOT{n:02d}": [1] for n in range(1, 15)}
+    pngs = _publish(tmp_path, lots)
+    assert len(pngs) == 12
+    assert pngs[-1]["title"] == "LOT12 wafer bin maps (red = fail) (PNG 12/14 lots)"
+    assert all("PNG" not in ref["title"] for ref in pngs[:-1])
+    _, width = _size(tmp_path, pngs[-1])
+    assert width >= 0.1 * len(pngs[-1]["title"]) * 110  # one panel, but wide enough for its title
diff --git a/yield_addons/tests/test_yield_plugin.py b/yield_addons/tests/test_yield_plugin.py
index 5c6157238d..72d0de3bb2 100644
--- a/yield_addons/tests/test_yield_plugin.py
+++ b/yield_addons/tests/test_yield_plugin.py
@@ -95,7 +95,8 @@ def test_lot_history_then_wafer_maps_by_result_id(registered, workdir):
     dies = next(t for t in maps["tables"] if t["table_id"] == "wafer_map_dies")
     assert dies["total_rows"] == 75  # 3 wafers x 25 dies
     pngs = [ref for ref in maps["artifact_refs"] if ref["mime"] == "image/png"]
-    assert len(pngs) == 1 and pngs[0]["artifact_id"] == f"{maps['result_id']}.01" and pngs[0]["kind"] == "wafer-map"
+    assert [ref["title"] for ref in pngs] == ["LOTA wafer bin maps (red = fail)", "LOTB wafer bin maps (red = fail)"]
+    assert pngs[0]["artifact_id"] == f"{maps['result_id']}.01" and pngs[0]["kind"] == "wafer-map"
     png = Path(maps["result_dir"]) / pngs[0]["filename"]
     assert png.is_relative_to(workdir) and png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
     assert pngs[0]["markdown"] == f"![{pngs[0]['title']}]({pngs[0]['href']})"
````

### P4. 맵 PNG 제목 이름표, 백엔드 (WK-S5)

원본 커밋 `c6b7c21486` (2026-12-14). 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/plugins/yield/instructions/behavior.md b/yield_addons/plugins/yield/instructions/behavior.md
index 930b6cc569..2753a75384 100644
--- a/yield_addons/plugins/yield/instructions/behavior.md
+++ b/yield_addons/plugins/yield/instructions/behavior.md
@@ -10,7 +10,7 @@
 - 측정 기록으로 고른 wafer의 맵은 load_wafer_maps의 wafer_groups에 고른 LOT/wafer 쌍을 그대로 넣고, 고를 때 쓴 검사(oper)와 측정 기간을 함께 넘긴다. lot_ids로 넓히거나 기간을 빼지 않는다. 고를 때 ALIAS_LOT_ID도 함께 조회하고, LOT_ID와 다르면 그 값을 alias_lot_id로 넘긴다. 검사가 여럿이면 검사마다 그 검사로 조회한 결과로 wafer_groups를 따로 만들고, 목록이 같아 보여도 한 검사의 목록을 다른 검사에 쓰지 않는다.
 - wafer 수는 선정 출처(고른 결과의 distinct LOT/wafer)와 결과의 wafer_selection 비교로 답한다. 맵에 그려진 장수를 선정 수로 말하지 않는다. 일치·맵 없음·맵에만 있음·alias 후보 수를 함께 밝힌다.
 - DF_BIN_JSON은 원천 데이터 특성상 다른 LOT ID(예: 스플릿 lot의 부모 LOT)로 wafer를 저장할 수 있다. alias 후보는 근거(같은 wafer 번호, alias 관계)와 함께 후보로만 보여 주고, 합칠지는 사용자에게 묻는다. 시각만으로 wafer를 연결하지 않는다.
-- 불량(또는 사용자가 이름 붙인) wafer 묶음의 등록·조회는 kanban_create/kanban_comment/kanban_list로 하고, 다시 볼 때는 그 id를 wafer_item_id로 load_wafer_maps에 넘긴다.
+- 불량(또는 사용자가 이름 붙인) wafer 묶음의 등록·조회는 kanban_create/kanban_comment/kanban_list로 하고, 다시 볼 때는 그 id를 wafer_item_id로 load_wafer_maps에 넘긴다. wafer_item_id 없이 같은 LOT의 맵을 불량마다 따로 부를 때는 map_label에 불량 이름을 넣는다(검사는 oper로 제목에 붙는다).
 - 데이터가 왜 없는지 추측하지 않는다. 도구 결과에 근거가 없으면 모른다고 말한다.
 - 도구가 시각 오류를 돌려주면 지적된 인자만 고쳐 다시 호출하고 다른 인자(특히 기간)는 그대로 둔다.
 
diff --git a/yield_addons/plugins/yield/results.py b/yield_addons/plugins/yield/results.py
index 1040ee7d47..c10170f762 100644
--- a/yield_addons/plugins/yield/results.py
+++ b/yield_addons/plugins/yield/results.py
@@ -15,6 +15,7 @@ import re
 import shutil
 import uuid
 from dataclasses import dataclass, field
+from functools import lru_cache
 from pathlib import Path
 from types import SimpleNamespace
 from typing import Any
@@ -27,6 +28,7 @@ RESULTS_DIRNAME = "yield_results"
 MAX_PNG_PANELS = 24
 MAX_LOT_WAFERS = 25  # one raw bin map PNG per lot, 5x5
 MAX_LOT_PNGS = 12
+MAX_TITLE_LABEL = 40
 MANIFEST = "artifacts.json"
 MANIFEST_VERSION = 1
 API_PREFIX = "/api/plugins/yield"
@@ -228,8 +230,19 @@ def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
     tables = {t.table_id for t in obs.tables if t.total_rows}
     refs = []
     if "wafer_map_dies" in tables:
-        from .tools.load_wafer_maps import OTHER_COLOR, OTHER_LABEL, PASS_COLOR, PASS_LABEL, fail_class
-
+        from .tools.load_wafer_maps import (FAIL_COLOR_TESTS, OTHER_COLOR, OTHER_LABEL, PASS_COLOR, PASS_LABEL,
+                                            fail_class)
+
+        # Maps of one lot called for different fails or tests are told apart by the call's map_label and test.
+        filters = obs.scope.get("filters") or {}
+        label, oper = filters.get("map_label"), filters.get("oper")
+        if label and len(label) > MAX_TITLE_LABEL:
+            label = label[:MAX_TITLE_LABEL - 1] + "…"
+        test = FAIL_COLOR_TESTS.get(oper, oper)
+        plain_lead = f"{test} · " if test else ""
+        named = test and label and re.search(rf"(?<![A-Za-z0-9]){re.escape(test)}(?![A-Za-z0-9])", label,
+                                   re.IGNORECASE)
+        lead = f"{label} · {'' if named else plain_lead}" if label else plain_lead
         fail_colors = obs.scope.get("bin_fail_colors") or {}
         applied = fail_colors.get("status") == "applied"
         lots: dict[str, dict[int, list[tuple[int, int, Any]]]] = {}
@@ -260,8 +273,8 @@ def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
                 title += f" ({len(shown)}/{len(wafers)} wafers)"
             if number == len(lots) and len(all_lots) > len(lots):
                 title += f" (PNG {len(lots)}/{len(all_lots)} lots)"
-            refs.append(_render_panels(directory / f"wafer_binmaps_{number:02d}_{_slug(lot)}.png", title, panels,
-                                       legend, max_cols=5))
+            refs.append(_render_panels(directory / f"wafer_binmaps_{number:02d}_{_slug(lot)}.png", lead + title,
+                                       panels, legend, max_cols=5, plain_title=plain_lead + title))
     if "wafer_map_cells" in tables:
         labels = {g.get("group_id"): str(g.get("label") or g.get("group_id"))
                   for g in _read_jsonl(directory / "wafer_map_groups.jsonl")} if "wafer_map_groups" in tables else {}
@@ -275,8 +288,27 @@ def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
     return refs
 
 
+HANGUL_FONTS = ("Malgun Gothic", "Apple SD Gothic Neo", "AppleGothic", "NanumGothic", "Nanum Gothic",
+                "Noto Sans CJK KR", "Noto Sans KR")
+
+
+def _wide(char: str) -> bool:
+    # From Hangul Jamo up: glyphs DejaVu Sans lacks, drawn about twice as wide as Latin.
+    return ord(char) >= 0x1100
+
+
+@lru_cache(maxsize=1)
+def _hangul_font() -> str | None:
+    from matplotlib import font_manager
+
+    installed = {font.name for font in font_manager.fontManager.ttflist}
+    return next((name for name in HANGUL_FONTS if name in installed), None)
+
+
 def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int, float]]],
-                   legend: list[tuple[str, str]] | None = None, max_cols: int = 6) -> PublicFile:
+                   legend: list[tuple[str, str]] | None = None, max_cols: int = 6,
+                   plain_title: str | None = None) -> PublicFile:
+    """``title`` names the file; without a Hangul font a title with Hangul is drawn as ``plain_title``, not boxes."""
     import math
 
     import numpy as np
@@ -289,7 +321,11 @@ def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int
     cols = min(count, max_cols)
     rows = math.ceil(count / cols)
     legend_rows = math.ceil(len(legend) / 3) if legend else 0
-    figure = Figure(figsize=(max(2.6 * cols, 7.8 if legend else 0, 0.1 * len(title)), 2.8 * rows + 0.22 * legend_rows),
+    wide = any(_wide(char) for char in title)
+    font = _hangul_font() if wide else None
+    drawn = title if not wide or font else (plain_title or title)
+    width = sum(2 if _wide(char) else 1 for char in drawn)
+    figure = Figure(figsize=(max(2.6 * cols, 7.8 if legend else 0, 0.1 * width), 2.8 * rows + 0.22 * legend_rows),
                     dpi=110)
     shading = dict(cmap="RdYlGn_r", vmin=0, vmax=1)
     if legend:
@@ -306,7 +342,7 @@ def _render_panels(path: Path, title: str, panels: dict[str, list[tuple[int, int
         axis.set_title(label, fontsize=8)
         axis.set_xticks([])
         axis.set_yticks([])
-    figure.suptitle(title, fontsize=10)
+    figure.suptitle(drawn, fontsize=10, parse_math=False, **({"fontfamily": ["DejaVu Sans", font]} if font else {}))
     if legend:
         figure.legend(handles=[Patch(color=color, label=label) for label, color in legend],
                       loc="lower center", ncol=3, fontsize=7, frameon=False)
diff --git a/yield_addons/plugins/yield/tools/load_wafer_maps.py b/yield_addons/plugins/yield/tools/load_wafer_maps.py
index 0a41fc9e65..8c2781504a 100644
--- a/yield_addons/plugins/yield/tools/load_wafer_maps.py
+++ b/yield_addons/plugins/yield/tools/load_wafer_maps.py
@@ -156,6 +156,9 @@ class LoadWaferMapsInput(Contract):
         "Show individual wafer charts when passing explicit lot_ids. With lot_result_id or wafer_groups "
         "charts are already included. Data-only calls can omit this."
     ))
+    map_label: str | None = Field(default=None, min_length=1, max_length=100, description=(
+        "Short name put in front of the map image titles, e.g. the fail name, so separate calls for the same "
+        "lot can be told apart. The test (oper) is added on its own; a wafer_item_id call defaults to the item title."))
     lot_cd: str | None = Field(default=None, min_length=1, max_length=100)
     wf_ids: list[int] = Field(default_factory=list, max_length=100)
     oper: str | None = Field(default=None, min_length=1, max_length=100, description=(
@@ -774,7 +777,7 @@ async def load_wafer_maps(args, ctx):
         item = read_item(args.wafer_item_id)
         args = LoadWaferMapsInput.model_validate({
             **args.model_dump(exclude={"wafer_item_id"}), "wafer_groups": item["wafer_groups"],
-            "oper": args.oper or item["oper"]})
+            "oper": args.oper or item["oper"], "map_label": args.map_label or item["title"]})
         result = await _run_maps(args, source_id)
         result.scope["wafer_item_id"] = item["id"]
         return result
diff --git a/yield_addons/tests/test_run_tool.py b/yield_addons/tests/test_run_tool.py
index 741cc4925b..1c7ab12cb0 100644
--- a/yield_addons/tests/test_run_tool.py
+++ b/yield_addons/tests/test_run_tool.py
@@ -61,7 +61,7 @@ def test_defaults_come_from_session_env_and_cwd(runner, registered, workdir, mon
     assert result_dir == (workdir / "yield_results" / meta["result_id"]).resolve()
     assert (result_dir / "wafer_binmaps_01_LOTA.png").is_file()
     href = f"/api/plugins/yield/artifacts/{meta['result_id']}.01?session_id=s1"
-    assert f"![LOTA wafer bin maps (red = fail)]({href})" in out.splitlines()
+    assert f"![PT1H · LOTA wafer bin maps (red = fail)]({href})" in out.splitlines()
     assert "- Normalized wafer map dies (wafer_map_dies): 75 rows, wafer_map_dies.csv" in out
     assert (result_dir / "wafer_map_dies.csv").is_file()
     assert (result_dir / "background_report.txt").read_text(encoding="utf-8") == out
diff --git a/yield_addons/tests/test_wafer_items.py b/yield_addons/tests/test_wafer_items.py
index 53158df5fa..19266edab4 100644
--- a/yield_addons/tests/test_wafer_items.py
+++ b/yield_addons/tests/test_wafer_items.py
@@ -85,3 +85,14 @@ def test_without_override_consent_the_plugin_still_loads(fake_db):
 def test_saved_item_takes_recent_weeks_without_repeating_its_scope(fake_db):
     maps = plugin_module("tools.load_wafer_maps")
     assert maps.LoadWaferMapsInput(wafer_item_id="t_1", recent_weeks=2).recent_weeks == 2
+
+
+def test_saved_item_maps_are_titled_by_item_and_test(registered, employee):
+    for title, wafers in (("엣지 링", [1]), ("스팟", [2])):
+        item_call(registered, "kanban_create", title=title, oper="PT1H TEST",
+                  wafer_groups=[{"lot_id": "LOTA", "wf_ids": wafers}])
+    items = {i["title"]: i["id"] for i in item_call(registered, "kanban_list")["items"]}
+    titles = [[ref["title"] for ref in call(registered, "load_wafer_maps", wafer_item_id=items[name])["artifact_refs"]
+               if ref["mime"] == "image/png"] for name in ("엣지 링", "스팟")]
+    assert titles == [["엣지 링 · PT1H · LOTA wafer bin maps (red = fail)"],
+                      ["스팟 · PT1H · LOTA wafer bin maps (red = fail)"]]
diff --git a/yield_addons/tests/test_wafer_png_titles.py b/yield_addons/tests/test_wafer_png_titles.py
new file mode 100644
index 0000000000..0c201eec07
--- /dev/null
+++ b/yield_addons/tests/test_wafer_png_titles.py
@@ -0,0 +1,69 @@
+"""Map PNGs of one lot from separate calls carry the call's map_label and test, so they can be told apart."""
+from pathlib import Path
+from types import SimpleNamespace
+
+from conftest import plugin_module
+
+
+def _titles(tmp_path: Path, filters: dict) -> list[str]:
+    results = plugin_module("results")
+    types = plugin_module("tools.types")
+    dies = [{"measurement_id": f"SYN-{wf}", "lot_id": "SYN432V", "wf_id": wf, "row": r, "col": c,
+             "bin": "11" if (r, c) != (0, 0) else "AB"} for wf in (2, 12) for r in range(2) for c in range(2)]
+    table = types.ResultTable(table_id="wafer_map_dies", title="dies", rows=dies, complete=True)
+    result = SimpleNamespace(status="success", summary="maps", scope={"filters": filters}, source_result_ids=[],
+                             tables=[table], artifacts=[])
+    view = results.publish(results.LocalResultStore(tmp_path), session_id="s1", run_id="r1",
+                           tool_name="load_wafer_maps", result=result, result_id="a" * 32)
+    pngs = [ref for ref in view["artifact_refs"] if ref["mime"] == "image/png"]
+    for ref in pngs:
+        assert ref["markdown"] == f"![{results._label(ref['title'])}]({ref['href']})"
+    return [ref["title"] for ref in pngs]
+
+
+def test_without_label_or_test_the_title_is_unchanged(tmp_path):
+    assert _titles(tmp_path, {}) == ["SYN432V wafer bin maps (red = fail)"]
+
+
+def test_the_test_of_the_call_leads_the_title(tmp_path):
+    assert _titles(tmp_path, {"oper": "PT1C TEST"}) == ["PT1C · SYN432V wafer bin maps (red = fail)"]
+    assert _titles(tmp_path / "x", {"oper": "FT2 TEST"}) == ["FT2 TEST · SYN432V wafer bin maps (red = fail)"]
+
+
+def test_label_and_test_lead_the_title(tmp_path):
+    titles = [_titles(tmp_path / name, {"map_label": name, "oper": "PT1H TEST"}) for name in ("센터 스팟", "엣지 링")]
+    assert titles == [["센터 스팟 · PT1H · SYN432V wafer bin maps (red = fail)"],
+                      ["엣지 링 · PT1H · SYN432V wafer bin maps (red = fail)"]]
+
+
+def test_a_label_that_names_the_test_does_not_repeat_it(tmp_path):
+    assert _titles(tmp_path, {"map_label": "센터 스팟 · PT1H", "oper": "PT1H TEST"}) == [
+        "센터 스팟 · PT1H · SYN432V wafer bin maps (red = fail)"]
+
+
+def test_without_a_hangul_font_the_png_draws_no_boxes(tmp_path, monkeypatch):
+    results = plugin_module("results")
+    drawn = []
+    monkeypatch.setattr(results, "_hangul_font", lambda: None)
+    monkeypatch.setattr("matplotlib.figure.Figure.suptitle", lambda self, text, **kw: drawn.append(text))
+    assert _titles(tmp_path, {"map_label": "센터 스팟", "oper": "PT1H TEST"}) == [
+        "센터 스팟 · PT1H · SYN432V wafer bin maps (red = fail)"]
+    assert drawn == ["PT1H · SYN432V wafer bin maps (red = fail)"]
+
+
+def test_without_a_hangul_font_a_latin_label_is_still_drawn(tmp_path, monkeypatch):
+    results = plugin_module("results")
+    drawn = []
+    monkeypatch.setattr(results, "_hangul_font", lambda: None)
+    monkeypatch.setattr("matplotlib.figure.Figure.suptitle", lambda self, text, **kw: drawn.append(text))
+    _titles(tmp_path, {"map_label": "EDGE RING", "oper": "PT1H TEST"})
+    assert drawn == ["EDGE RING · PT1H · SYN432V wafer bin maps (red = fail)"]
+
+
+def test_odd_labels_still_publish_a_png(tmp_path):
+    assert _titles(tmp_path, {"map_label": "$x_{ 불량", "oper": "PT1H TEST"}) == [
+        "$x_{ 불량 · PT1H · SYN432V wafer bin maps (red = fail)"]
+    assert _titles(tmp_path / "ring", {"map_label": "pt1h_RING불량", "oper": "PT1H TEST"}) == [
+        "pt1h_RING불량 · SYN432V wafer bin maps (red = fail)"]
+    long = "가" * 60
+    assert _titles(tmp_path / "long", {"map_label": long}) == ["가" * 39 + "… · SYN432V wafer bin maps (red = fail)"]
diff --git a/yield_addons/tests/test_yield_plugin.py b/yield_addons/tests/test_yield_plugin.py
index 72d0de3bb2..6a210ba865 100644
--- a/yield_addons/tests/test_yield_plugin.py
+++ b/yield_addons/tests/test_yield_plugin.py
@@ -95,7 +95,8 @@ def test_lot_history_then_wafer_maps_by_result_id(registered, workdir):
     dies = next(t for t in maps["tables"] if t["table_id"] == "wafer_map_dies")
     assert dies["total_rows"] == 75  # 3 wafers x 25 dies
     pngs = [ref for ref in maps["artifact_refs"] if ref["mime"] == "image/png"]
-    assert [ref["title"] for ref in pngs] == ["LOTA wafer bin maps (red = fail)", "LOTB wafer bin maps (red = fail)"]
+    assert [ref["title"] for ref in pngs] == ["PT1H · LOTA wafer bin maps (red = fail)",
+                                              "PT1H · LOTB wafer bin maps (red = fail)"]
     assert pngs[0]["artifact_id"] == f"{maps['result_id']}.01" and pngs[0]["kind"] == "wafer-map"
     png = Path(maps["result_dir"]) / pngs[0]["filename"]
     assert png.is_relative_to(workdir) and png.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
````

### P5. 본문에 PNG 그림, 화면 (WK-S6)

원본 커밋 `aa8ed1ab34` (2026-12-14). 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/artifact-presentation.test.tsx b/yield_addons/yagent_frontend/harness_console/src/web/artifact-presentation.test.tsx
index b97c52c0c7..05e730c9ab 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/artifact-presentation.test.tsx
+++ b/yield_addons/yagent_frontend/harness_console/src/web/artifact-presentation.test.tsx
@@ -21,7 +21,7 @@ const gateway={on:()=>()=>{}} as unknown as HermesGateway
 function wrapper(fetcher:typeof fetch,children:React.ReactNode,client=new QueryClient({defaultOptions:{queries:{retry:false}}})) {
  return <QueryClientProvider client={client}><ArtifactPresentationProvider fetcher={fetcher}><WebPresentationProvider><ThreadRuntime messages={[]}>{children}</ThreadRuntime></WebPresentationProvider></ArtifactPresentationProvider></QueryClientProvider>
 }
-it('renders one result canvas across PNG, HTML, inline chat and repeated listing, using only the injected fetcher',async()=>{
+it('draws the map PNG inline beside its gallery jump, keeps HTML a jump, and renders one result canvas across PNG, HTML, inline chat and repeated listing, using only the injected fetcher',async()=>{
  const globalFetch=vi.fn().mockRejectedValue(Error('global fetch forbidden'));vi.stubGlobal('fetch',globalFetch)
  const fetcher=vi.fn().mockImplementation(async(path:string,init?:RequestInit)=>{
   if(init?.method==='HEAD') return new Response(null,{headers:{'Content-Type':'text/html'}})
@@ -35,8 +35,10 @@ it('renders one result canvas across PNG, HTML, inline chat and repeated listing
  const view=render(tree)
  await waitFor(()=>expect(view.container.querySelectorAll('canvas')).toHaveLength(1))
  const inline=screen.getByTestId('inline')
- await waitFor(()=>expect(inline.querySelector('img,iframe,canvas')).toBeNull())
- expect(await within(inline).findByRole('button',{name:'Map PNG · 갤러리에서 보기'})).toBeTruthy()
+ const pngButton=await within(inline).findByRole('button',{name:'Map PNG · 갤러리에서 보기'})
+ expect(pngButton.parentElement!.querySelector('img')!.getAttribute('src')).toBe(href('01'))
+ expect(inline.querySelectorAll('img')).toHaveLength(1)
+ expect(inline.querySelector('iframe,canvas')).toBeNull()
  expect(within(inline).getByRole('button',{name:'Map HTML · 갤러리에서 보기'})).toBeTruthy()
  expect(within(inline).queryByText(/Partial map/)).toBeNull()
  expect(within(inline).queryByLabelText('데이터 범위')).toBeNull()
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/artifact-presentation.tsx b/yield_addons/yagent_frontend/harness_console/src/web/artifact-presentation.tsx
index 41aca48218..eee9483249 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/artifact-presentation.tsx
+++ b/yield_addons/yagent_frontend/harness_console/src/web/artifact-presentation.tsx
@@ -9,7 +9,7 @@ export function ArtifactPresentationProvider({fetcher,children}:PropsWithChildre
 }
 export const summaryKey=(sid:string,rid:string) => [employeeKey(),sid,rid,'summary'] as const
 
-/** The session gallery owns map visuals and status; transcript refs only jump to their gallery card. */
+/** Map PNGs draw in place with a jump to their gallery card; HTML maps stay a jump only (the gallery owns status, HTML and downloads). */
 export function ArtifactPresentation({src,title,children}:{src:string;title:string;children:ReactNode}) {
   const fetcher=useArtifactFetcher()
   const url=artifactUrl(src)
@@ -28,6 +28,7 @@ function OwnedArtifact({src,title,fetcher,children}:{src:string;title:string;fet
   const ref=result?.artifact_refs.find(ref => ref.artifact_id===aid && validArtifactRef(ref,result))
   if(!result?.is_wafer_map || !ref || !['wafer-map','matrix'].includes(ref.kind)) return children
   return <span className="web-inline-map-reference">
+    {ref.mime.startsWith('image/') && children}
     <button type="button" onClick={() => {
       const card=document.getElementById('yield-result-'+rid)
       card?.scrollIntoView({block:'start',behavior:'smooth'})
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/session-html-artifacts.test.tsx b/yield_addons/yagent_frontend/harness_console/src/web/session-html-artifacts.test.tsx
index 9962d8db36..c1db807326 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/session-html-artifacts.test.tsx
+++ b/yield_addons/yagent_frontend/harness_console/src/web/session-html-artifacts.test.tsx
@@ -87,6 +87,7 @@ it('attaches the existing matrix bridge to the opened frame and rejects other se
 it('scrolls and focuses the result card from the inline gallery control',async()=>{
  setup([matrix],true)
  const button=await screen.findByRole('button',{name:'Inline matrix · 갤러리에서 보기'})
+ expect(button.parentElement!.querySelector('img')!.getAttribute('alt')).toBe('Inline matrix')
  const card=document.getElementById('yield-result-'+matrixId)!
  const scroll=vi.fn()
  Object.defineProperty(card,'scrollIntoView',{configurable:true,value:scroll})
````

### P6. 본문 맵 그림 폭, 화면 (WK-S6)

원본 커밋 `c6b7c21486` (2026-12-14). 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/web-layout.test.tsx b/yield_addons/yagent_frontend/harness_console/src/web/web-layout.test.tsx
index 74977f0295..11fb2ff793 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/web-layout.test.tsx
+++ b/yield_addons/yagent_frontend/harness_console/src/web/web-layout.test.tsx
@@ -47,3 +47,15 @@ it('fits the iframe to chat and leaves horizontal scrolling inside the document'
  expect(getComputedStyle(document.querySelector('iframe')!).minWidth).not.toBe('1400px')
  expect(getComputedStyle(document.querySelector('.web-report-scroll')!).overflowX).toBe('hidden')
 })
+
+it('gives every map PNG in an answer the same width cap, whatever frame the image hook drew', () => {
+ const style=document.createElement('style');style.textContent=`.absolute { position:absolute } ${css}`;document.head.append(style)
+ const image=(frame:string) => `<span data-slot="aui_markdown-image" style="${frame}"><span data-slot="aui_zoomable-image" class="absolute"><img alt="map"/></span></span>`
+ document.body.innerHTML=`<main class="hermes-web"><span class="web-inline-map-reference">${image('aspect-ratio:1.333;width:640px')}${image('aspect-ratio:0.814;width:521px')}</span>${image('aspect-ratio:1.333;width:640px')}</main>`
+ const [cold,warm,other]=[...document.querySelectorAll('[data-slot="aui_markdown-image"]')].map(frame => getComputedStyle(frame))
+ expect([cold.width,warm.width,cold.aspectRatio,warm.aspectRatio]).toEqual(['auto','auto','auto','auto'])
+ expect(other.width).toBe('640px')
+ const boxes=[...document.querySelectorAll('.web-inline-map-reference [data-slot="aui_zoomable-image"]')].map(box => getComputedStyle(box))
+ expect(boxes.map(box => [box.position,box.maxWidth])).toEqual(Array(2).fill(['relative','min(100%, var(--image-preview-max-width))']))
+ expect(getComputedStyle(document.querySelector('.web-inline-map-reference img')!).maxHeight).toBe('none')
+})
diff --git a/yield_addons/yagent_frontend/harness_console/src/web/web.css b/yield_addons/yagent_frontend/harness_console/src/web/web.css
index c24e45af23..b4a29f4952 100644
--- a/yield_addons/yagent_frontend/harness_console/src/web/web.css
+++ b/yield_addons/yagent_frontend/harness_console/src/web/web.css
@@ -94,6 +94,10 @@ body:has(.hermes-web) ::-webkit-scrollbar-thumb:hover { background:var(--yagent-
 .hermes-web .web-tool-state { margin-left:auto; white-space:nowrap; color:#6f6f6f; }
 .hermes-web .web-tool-legacy-header { display:none; }
 .hermes-web [data-slot="aui_assistant-message-content"] img { max-width:100%; border-radius:12px; }
+/* Map PNGs in an answer share one width: drop the image frame (4:3 before the size is known, the real ratio after), so its height cap no longer decides the width. */
+.hermes-web .web-inline-map-reference [data-slot="aui_markdown-image"] { width:auto !important; aspect-ratio:auto !important; }
+.hermes-web .web-inline-map-reference [data-slot="aui_zoomable-image"] { position:relative; height:auto; max-width:min(100%, var(--image-preview-max-width)); }
+.hermes-web .web-inline-map-reference [data-slot="aui_zoomable-image"] img { max-height:none; }
 @keyframes yagent-card-enter {
   from { opacity:0; transform:translateY(6px); }
   to { opacity:1; transform:translateY(0); }
````

### P7. 공용 런타임 npm·uv (WK-S7)

원본 커밋 `dd74c3fc81` (2026-12-13)의 설치 반복문만, 사내에 없는 `3a9519541b`(TUI 빌드 제거) 이전 파일에 맞춘 것입니다. 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/prepare_runtime.py b/yield_addons/prepare_runtime.py
index c517640..1332802 100644
--- a/yield_addons/prepare_runtime.py
+++ b/yield_addons/prepare_runtime.py
@@ -59,8 +59,9 @@ def main() -> None:
     sys.path.insert(0, str(REPO))
     from pm import ensure
 
-    print(f"node -> {tools_dir}", flush=True)
-    ensure("node", explicit=True)
+    for package in ("npm", "uv"):  # npm pulls in node; employees cannot install, stdio MCP npx/uvx use these
+        print(f"{package} -> {tools_dir}", flush=True)
+        ensure(package, explicit=True)
     runtime = shared_runtime.from_args(args)
     if runtime.node is None:
         raise SystemExit(f"PM reports no node in {tools_dir} after installing it")
````

### P8. 설정 템플릿 도구 목록과 칸반 감시 끔, 사번 홈 기본 스킬 (WK-S7)

원본 커밋 `44532a136f` (2026-12-13). 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/config.yaml.template b/yield_addons/config.yaml.template
index 51e2ea2646..cfc191a4a0 100644
--- a/yield_addons/config.yaml.template
+++ b/yield_addons/config.yaml.template
@@ -16,10 +16,12 @@ plugins:
   # Saved wafer items reuse the kanban_create/kanban_comment/kanban_list names the Y-Agent screen draws a card for.
   entries: {yield: {allow_tool_override: true}}
 
-# The CLI, the TUI and the dashboard chat all resolve tools from platform_toolsets.cli.
-# "yield" is the toolset the plugin registers its tools under.
+# The CLI, the TUI and the dashboard chat resolve tools from platform_toolsets.cli; /v1/runs from
+# platform_toolsets.api_server. Only what the Y-Agent screen uses: browser, web, tts, image, memory,
+# cron and delegation tools stay off. "yield" is the toolset the plugin registers its tools under.
 platform_toolsets:
-  cli: [hermes-cli, yield]
+  cli: [terminal, file, code_execution, clarify, todo, skills, session_search, yield]
+  api_server: [terminal, file, code_execution, clarify, todo, skills, session_search, yield]
 
 # Tool Search hides every plugin tool behind tool_search/tool_describe/tool_call. "off" sends the
 # yield tools to the model directly, as the old engine did (eager tools). Quoted: bare off is a YAML boolean.
@@ -34,3 +36,9 @@ auxiliary:
     enabled: false
 curator:
   enabled: false
+
+# The original kanban board is unused (wafer items live in the yield plugin), so its gateway
+# watchers stay off. Not disabled_toolsets: [kanban], which would also drop the yield kanban_* tools.
+kanban:
+  dispatch_in_gateway: false
+  notify_in_gateway: false
diff --git a/yield_addons/router.py b/yield_addons/router.py
index 626a921137..d6967a2efa 100644
--- a/yield_addons/router.py
+++ b/yield_addons/router.py
@@ -259,6 +259,8 @@ class Router:
         home = workspace / ".hermes"
         (home / "plugins").mkdir(parents=True, exist_ok=True)
         (home / "tmp").mkdir(exist_ok=True)
+        # Bundled skills (apple, social media, ...) are not plant work; seed only the essential one.
+        (home / ".no-bundled-skills").touch(exist_ok=True)
         config = home / "config.yaml"
         fresh = not config.exists()
         if fresh:
````

### P9. 동봉 한글 글꼴, 백엔드 (WK-S5)

원본 커밋 `0a94e017e1` (2026-12-14)의 텍스트 파일만입니다. `fonts/NanumGothic-Regular.ttf`(2,054,744 B, SHA-256 `76f45ef4a6bcff344c837c95a7dcc26e017e38b5846d5ae0cdcb5b86be2e2d31`)는 이진 파일이라 빠져 있고 WK-S5 4번대로 따로 반입합니다. 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/plugins/yield/fonts/OFL.txt b/yield_addons/plugins/yield/fonts/OFL.txt
new file mode 100644
index 0000000000..69ff40157d
--- /dev/null
+++ b/yield_addons/plugins/yield/fonts/OFL.txt
@@ -0,0 +1,96 @@
+Copyright (c) 2010, NHN Corporation (http://www.nhncorp.com),
+with Reserved Font Name Nanum, Naver Nanum, NanumGothic, Naver 
+NanumGothic, NanumMyeongjo, Naver NanumMyeongjo, NanumBrush, Naver
+NanumBrush, NanumPen, Naver NanumPen.
+
+This Font Software is licensed under the SIL Open Font License, Version 1.1.
+This license is copied below, and is also available with a FAQ at:
+http://scripts.sil.org/OFL
+
+
+-----------------------------------------------------------
+SIL OPEN FONT LICENSE Version 1.1 - 26 February 2007
+-----------------------------------------------------------
+
+PREAMBLE
+The goals of the Open Font License (OFL) are to stimulate worldwide
+development of collaborative font projects, to support the font creation
+efforts of academic and linguistic communities, and to provide a free and
+open framework in which fonts may be shared and improved in partnership
+with others.
+
+The OFL allows the licensed fonts to be used, studied, modified and
+redistributed freely as long as they are not sold by themselves. The
+fonts, including any derivative works, can be bundled, embedded, 
+redistributed and/or sold with any software provided that any reserved
+names are not used by derivative works. The fonts and derivatives,
+however, cannot be released under any other type of license. The
+requirement for fonts to remain under this license does not apply
+to any document created using the fonts or their derivatives.
+
+DEFINITIONS
+"Font Software" refers to the set of files released by the Copyright
+Holder(s) under this license and clearly marked as such. This may
+include source files, build scripts and documentation.
+
+"Reserved Font Name" refers to any names specified as such after the
+copyright statement(s).
+
+"Original Version" refers to the collection of Font Software components as
+distributed by the Copyright Holder(s).
+
+"Modified Version" refers to any derivative made by adding to, deleting,
+or substituting -- in part or in whole -- any of the components of the
+Original Version, by changing formats or by porting the Font Software to a
+new environment.
+
+"Author" refers to any designer, engineer, programmer, technical
+writer or other person who contributed to the Font Software.
+
+PERMISSION & CONDITIONS
+Permission is hereby granted, free of charge, to any person obtaining
+a copy of the Font Software, to use, study, copy, merge, embed, modify,
+redistribute, and sell modified and unmodified copies of the Font
+Software, subject to the following conditions:
+
+1) Neither the Font Software nor any of its individual components,
+in Original or Modified Versions, may be sold by itself.
+
+2) Original or Modified Versions of the Font Software may be bundled,
+redistributed and/or sold with any software, provided that each copy
+contains the above copyright notice and this license. These can be
+included either as stand-alone text files, human-readable headers or
+in the appropriate machine-readable metadata fields within text or
+binary files as long as those fields can be easily viewed by the user.
+
+3) No Modified Version of the Font Software may use the Reserved Font
+Name(s) unless explicit written permission is granted by the corresponding
+Copyright Holder. This restriction only applies to the primary font name as
+presented to the users.
+
+4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font
+Software shall not be used to promote, endorse or advertise any
+Modified Version, except to acknowledge the contribution(s) of the
+Copyright Holder(s) and the Author(s) or with their explicit written
+permission.
+
+5) The Font Software, modified or unmodified, in part or in whole,
+must be distributed entirely under this license, and must not be
+distributed under any other license. The requirement for fonts to
+remain under this license does not apply to any document created
+using the Font Software.
+
+TERMINATION
+This license becomes null and void if any of the above conditions are
+not met.
+
+DISCLAIMER
+THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
+EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF
+MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT
+OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE
+COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
+INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL
+DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
+FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM
+OTHER DEALINGS IN THE FONT SOFTWARE.
diff --git a/yield_addons/plugins/yield/results.py b/yield_addons/plugins/yield/results.py
index c10170f762..937b8c3910 100644
--- a/yield_addons/plugins/yield/results.py
+++ b/yield_addons/plugins/yield/results.py
@@ -290,6 +290,8 @@ def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
 
 HANGUL_FONTS = ("Malgun Gothic", "Apple SD Gothic Neo", "AppleGothic", "NanumGothic", "Nanum Gothic",
                 "Noto Sans CJK KR", "Noto Sans KR")
+# Shipped with the plugin (OFL, see fonts/OFL.txt) because a pod may have no Hangul font installed.
+BUNDLED_HANGUL_FONT = Path(__file__).parent / "fonts" / "NanumGothic-Regular.ttf"
 
 
 def _wide(char: str) -> bool:
@@ -301,6 +303,11 @@ def _wide(char: str) -> bool:
 def _hangul_font() -> str | None:
     from matplotlib import font_manager
 
+    try:
+        font_manager.fontManager.addfont(BUNDLED_HANGUL_FONT)
+        return font_manager.FontProperties(fname=BUNDLED_HANGUL_FONT).get_name()
+    except (OSError, RuntimeError):
+        pass
     installed = {font.name for font in font_manager.fontManager.ttflist}
     return next((name for name in HANGUL_FONTS if name in installed), None)
 
diff --git a/yield_addons/tests/test_wafer_png_titles.py b/yield_addons/tests/test_wafer_png_titles.py
index 0c201eec07..9ba490b71e 100644
--- a/yield_addons/tests/test_wafer_png_titles.py
+++ b/yield_addons/tests/test_wafer_png_titles.py
@@ -67,3 +67,50 @@ def test_odd_labels_still_publish_a_png(tmp_path):
         "pt1h_RING불량 · SYN432V wafer bin maps (red = fail)"]
     long = "가" * 60
     assert _titles(tmp_path / "long", {"map_label": long}) == ["가" * 39 + "… · SYN432V wafer bin maps (red = fail)"]
+
+
+HIDE_SYSTEM_FONTS = """
+import sys, warnings
+from pathlib import Path
+import matplotlib, matplotlib.figure
+from matplotlib import font_manager
+bundled = Path(matplotlib.get_data_path()).resolve()
+font_manager.fontManager.ttflist = [f for f in font_manager.fontManager.ttflist
+                                    if Path(f.fname).resolve().is_relative_to(bundled)]
+sys.path.insert(0, sys.argv[1])
+from conftest import plugin_module
+results = plugin_module("results")
+if len(sys.argv) > 3:
+    results.BUNDLED_HANGUL_FONT = Path(sys.argv[3])
+drawn = []
+suptitle = matplotlib.figure.Figure.suptitle
+matplotlib.figure.Figure.suptitle = lambda self, text, **kw: (drawn.append(text), suptitle(self, text, **kw))[1]
+with warnings.catch_warnings(record=True) as caught:
+    warnings.simplefilter("always")
+    results._render_panels(Path(sys.argv[2]), "센터 스팟 · PT1H · SYN432V", {"W2": [(0, 0, 0.5)]},
+                           plain_title="PT1H · SYN432V")
+print(drawn[0])
+print([str(w.message) for w in caught if "missing from font" in str(w.message)])
+"""
+
+
+def _draw_without_host_fonts(tmp_path: Path, *font: str) -> list[str]:
+    import os
+    import subprocess
+    import sys
+
+    env = {**os.environ, "MPLCONFIGDIR": str(tmp_path / "mpl")}
+    done = subprocess.run([sys.executable, "-c", HIDE_SYSTEM_FONTS, str(Path(__file__).parent), str(tmp_path / "m.png"),
+                           *font], env=env, capture_output=True, text=True, timeout=120, check=False)
+    assert done.returncode == 0, done.stderr
+    return done.stdout.splitlines()
+
+
+def test_the_bundled_font_draws_a_hangul_label_where_the_host_has_no_hangul_font(tmp_path):
+    assert _draw_without_host_fonts(tmp_path) == ["센터 스팟 · PT1H · SYN432V", "[]"]
+
+
+def test_a_missing_or_broken_bundled_font_drops_the_label_instead_of_drawing_boxes(tmp_path):
+    (tmp_path / "broken.ttf").write_bytes(b"not a font")
+    for font in ("broken.ttf", "missing.ttf"):
+        assert _draw_without_host_fonts(tmp_path, str(tmp_path / font)) == ["PT1H · SYN432V", "[]"]
````

### P10. 분해형 한글 이름표를 조합형으로, 백엔드 (WK-S5)

원본 커밋 `bf8e9fc46f`(수정)와 `71a69962cd`(테스트 보강)를 합친 것입니다(2026-12-14). 경로는 HERMES 루트 기준입니다. P9 뒤에 적용합니다(테스트 파일 문맥이 P9 끝에 이어짐).

````diff
diff --git a/yield_addons/plugins/yield/results.py b/yield_addons/plugins/yield/results.py
index 937b8c3910..2d1598016e 100644
--- a/yield_addons/plugins/yield/results.py
+++ b/yield_addons/plugins/yield/results.py
@@ -13,6 +13,7 @@ from collections import Counter
 import os
 import re
 import shutil
+import unicodedata
 import uuid
 from dataclasses import dataclass, field
 from functools import lru_cache
@@ -236,6 +237,8 @@ def render_wafer_pngs(directory: Path, obs: Observation) -> list[PublicFile]:
         # Maps of one lot called for different fails or tests are told apart by the call's map_label and test.
         filters = obs.scope.get("filters") or {}
         label, oper = filters.get("map_label"), filters.get("oper")
+        # Decomposed Hangul (NFD, e.g. from a macOS file name) has jamo no font here draws: compose before cutting.
+        label = label and unicodedata.normalize("NFC", label)
         if label and len(label) > MAX_TITLE_LABEL:
             label = label[:MAX_TITLE_LABEL - 1] + "…"
         test = FAIL_COLOR_TESTS.get(oper, oper)
diff --git a/yield_addons/tests/test_wafer_png_titles.py b/yield_addons/tests/test_wafer_png_titles.py
index 9ba490b71e..b50396a720 100644
--- a/yield_addons/tests/test_wafer_png_titles.py
+++ b/yield_addons/tests/test_wafer_png_titles.py
@@ -114,3 +114,24 @@ def test_a_missing_or_broken_bundled_font_drops_the_label_instead_of_drawing_box
     (tmp_path / "broken.ttf").write_bytes(b"not a font")
     for font in ("broken.ttf", "missing.ttf"):
         assert _draw_without_host_fonts(tmp_path, str(tmp_path / font)) == ["PT1H · SYN432V", "[]"]
+
+
+def test_a_decomposed_hangul_label_is_titled_and_drawn_composed(tmp_path, monkeypatch):
+    import unicodedata
+    import warnings
+
+    import matplotlib.figure
+
+    drawn = []
+    suptitle = matplotlib.figure.Figure.suptitle
+    monkeypatch.setattr(matplotlib.figure.Figure, "suptitle",
+                        lambda self, text, **kw: (drawn.append(text), suptitle(self, text, **kw))[1])
+    decomposed = unicodedata.normalize("NFD", "센터 스팟")
+    assert decomposed != "센터 스팟"
+    with warnings.catch_warnings(record=True) as caught:
+        warnings.simplefilter("always")
+        titles = _titles(tmp_path, {"map_label": decomposed, "oper": "PT1H TEST"})
+    assert titles == drawn == ["센터 스팟 · PT1H · SYN432V wafer bin maps (red = fail)"]
+    assert [str(w.message) for w in caught if "missing from font" in str(w.message)] == []
+    long = unicodedata.normalize("NFD", "가" * 45)  # 90 code points: within map_label's 100, cut only once composed
+    assert _titles(tmp_path / "long", {"map_label": long}) == ["가" * 39 + "… · SYN432V wafer bin maps (red = fail)"]
````

### P11. WADS 리포트 원문 표시 도구 (WK-S11)

원본 커밋 `161ef6259a`(도구, 정제, CSP, 테스트), `52f124f95d`(지침 두 줄), `d9df7f7fd3`(리포트 글자 text 열), `42804822b6`(KST 시각만), `d79d522339`(good/bad·맵·요약 지침)를 합친 것입니다(2026-12-16). 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/yield_addons/plugins/yield/dashboard/plugin_api.py b/yield_addons/plugins/yield/dashboard/plugin_api.py
index 685e05799a..c240d741cc 100644
--- a/yield_addons/plugins/yield/dashboard/plugin_api.py
+++ b/yield_addons/plugins/yield/dashboard/plugin_api.py
@@ -35,6 +35,10 @@ LINE_MARK_STRIDE = 256
 INLINE_MIMES = {"text/html", "image/png"}
 HTML_CSP = ("sandbox allow-scripts; frame-ancestors 'self'; object-src 'none'; base-uri 'none'; "
             "form-action 'none'")
+# WADS report originals are static documents: no script at all, images only from data: URIs.
+SCRIPT_FREE_HTML_CSP = ("sandbox; default-src 'none'; img-src data:; style-src 'unsafe-inline'; "
+                        "frame-ancestors 'self'; base-uri 'none'; form-action 'none'")
+HTML_CSP_BY_KIND = {"wads-report": SCRIPT_FREE_HTML_CSP}
 PRIVATE = {"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"}
 
 
@@ -269,7 +273,7 @@ async def artifact(artifact_id: str, session_id: str, request: Request, download
     ref = entry["ref"]
     headers = {**PRIVATE, "Content-Disposition": _disposition(ref, bool(download))}
     if ref["mime"] == "text/html":
-        headers["Content-Security-Policy"] = HTML_CSP
+        headers["Content-Security-Policy"] = HTML_CSP_BY_KIND.get(ref.get("kind"), HTML_CSP)
     if request.method == "HEAD":
         headers["Content-Length"] = str(path.stat().st_size)
         return Response(b"", media_type=ref["mime"], headers=headers)
diff --git a/yield_addons/plugins/yield/instructions/behavior.md b/yield_addons/plugins/yield/instructions/behavior.md
index 2753a75384..00dfa494d8 100644
--- a/yield_addons/plugins/yield/instructions/behavior.md
+++ b/yield_addons/plugins/yield/instructions/behavior.md
@@ -13,6 +13,13 @@
 - 불량(또는 사용자가 이름 붙인) wafer 묶음의 등록·조회는 kanban_create/kanban_comment/kanban_list로 하고, 다시 볼 때는 그 id를 wafer_item_id로 load_wafer_maps에 넘긴다. wafer_item_id 없이 같은 LOT의 맵을 불량마다 따로 부를 때는 map_label에 불량 이름을 넣는다(검사는 oper로 제목에 붙는다).
 - 데이터가 왜 없는지 추측하지 않는다. 도구 결과에 근거가 없으면 모른다고 말한다.
 - 도구가 시각 오류를 돌려주면 지적된 인자만 고쳐 다시 호출하고 다른 인자(특히 기간)는 그대로 둔다.
+- WADS 리포트의 건수·목록·추이는 query_db(DF_WADS_REPORT, HTML 컬럼 제외)로, 리포트 원문을 보여 달라는 요청은 get_wads_reports로 처리하고 그 artifact_refs markdown 줄을 그대로 답변에 넣는다. 리포트 END_TM 기간을 맵 측정 기간으로 쓰지 않는다.
+- WADS 리포트의 good/bad wafer는 DF_GOOD_BAD_WF를 리포트와 조인해 가져온다. 먼저 query_db로 DF_WADS_REPORT(HTML 컬럼 제외)에서 그 리포트의 LOTCD·CATEGORY·PARAMETER·END_TM을 찾고, DF_GOOD_BAD_WF를 LOT_CD=LOTCD, OPER_PARA=CATEGORY||'_'||PARAMETER, END_TM=같은 END_TM으로 조회한다. 리포트가 여러 건이면 END_TM별로 따로 답한다.
+- GOOD_WF·BAD_WF 목록의 맵은 목록을 ', '로 쪼개 마지막 '.' 앞을 LOT_ID, 뒤를 wafer 번호(정수)로 하고 같은 LOT_ID끼리 묶어 load_wafer_maps를 직접 호출한다. good과 bad는 따로 한 번씩 부르고(map_label에 good/bad, oper는 리포트 CATEGORY의 검사, 기간 없음), 목록 120장 이하는 백그라운드 대상이 아니므로 execute_code·write_file·terminal(run_tool.py)을 쓰지 않는다. 예: BAD_WF 'SYN4SA006.18, SYN4SA006.21, 4SA0LTT.20' → wafer_groups=[{"label":"bad","lot_id":"SYN4SA006","wf_ids":[18,21]},{"label":"bad","lot_id":"4SA0LTT","wf_ids":[20]}]. 목록 개수와 넘긴 wafer 수가 같은지 밝힌다.
+- 맵 PNG 제목에 'PNG N/M lots'가 있으면 lot별 그림은 M lot 중 N lot만 그려진 것이다. '전부 그렸다'고 하지 말고 'M lot 중 N lot'이라고 말한다. 답변 본문에 csv_path·result_dir 같은 서버 경로를 쓰지 않는다.
+- '이번 달'·'최근 3개월' 같은 WADS 기간 표현은 반드시 DF_WADS_REPORT.END_TM 조건(시작 ge, 끝 lt)으로 query_db filters와 get_wads_reports 기간에 넣는다. 기간 조건 없이 센 값을 그 기간의 값이라고 답하지 않는다.
+- WADS 리포트 요약·내용 질문은 get_wads_reports 결과 표의 text에 있는 값만 쓰고 근거 없는 해석을 덧붙이지 않는다. 그림(scatterplot, 맵)의 모양은 text에 없으므로 단정하지 않는다. text가 잘렸거나 생략됐으면 그렇다고 밝힌다. 도구 시각 인자는 KST 그대로 넘기고 Z(UTC)를 붙이지 않는다.
+- get_wads_reports가 0건이면 query_db로 기간 없이 그 LOTCD·PARAMETER의 리포트 유무와 END_TM 범위를 확인하기 전에는 리포트가 없다고 단정하지 않는다.
 
 ## 저수율과 그룹 기준
 
diff --git a/yield_addons/plugins/yield/instructions/domain-notes.md b/yield_addons/plugins/yield/instructions/domain-notes.md
index 775a1debe8..777be971d6 100644
--- a/yield_addons/plugins/yield/instructions/domain-notes.md
+++ b/yield_addons/plugins/yield/instructions/domain-notes.md
@@ -8,6 +8,8 @@
 
 - 데이터 단위(사용자 확인, 2026-11-06): DF_BIN_JSON은 die level data이고, DF_WF_ALL_PRB_V2는 wafer level data다. wafer 수율·파라미터 조회(일별 포함)에는 DF_WF_ALL_PRB_V2만, die 위치·심볼·map 분석에는 DF_BIN_JSON을 사용한다. DF_BIN_JSON 행 수를 wafer 수로 세거나 wafer 수율 조회를 die 데이터 조회로 대체하지 않는다. DF_DIE_TO_WF_YLD는 더 이상 사용하지 않으므로 조회하지 않는다.
 - 시각 대응(사용자 확인, 2026-11-06): 동일한 대응 테스트의 DF_BIN_JSON.END_TM과 DF_WF_ALL_PRB_V2.MEASURETIME_START는 같은 값이다. DF_BIN_JSON의 날짜를 사용했다는 이유만으로 날짜가 틀렸다고 판단하지 않는다. 두 테이블의 데이터 단위 차이와 시각 값의 동일성은 구분한다. 대응 키나 재검사 간 매칭 규칙은 이 설명만으로 추정하지 않는다.
+- WADS 리포트(사용자 정의, 2026-12-16): DF_WADS_REPORT는 LOTCD(제품 코드), CATEGORY('PT1H_TEST'), PARAMETER(fail 파라미터 이름, 예 'IGATE(P)'), END_TM(KST), HTML(리포트 원문 CLOB: 트렌드 scatterplot, wafer list, 유사 parameter list, bad map)이다. HTML 원문은 query_db로 읽지 않는다.
+- WADS good/bad wafer(사용자 정의, 2026-12-16): DF_GOOD_BAD_WF는 리포트 1건당 1행이며 OPER_PARA(리포트 CATEGORY||'_'||PARAMETER, 예 'PT1H_TEST_IGATE(P)'), END_TM(리포트 END_TM과 같은 값, KST), LOT_CD(리포트 LOTCD), GOOD_WF·BAD_WF('LOT_ID.두 자리 wafer 번호'를 ', '로 이은 목록, 예 'TSSK226.15, TSSK545.03')다. 리포트와는 LOTCD=LOT_CD, CATEGORY||'_'||PARAMETER=OPER_PARA, END_TM=END_TM으로 조인한다. LOT_ID가 SYN으로 시작해도 같은 제품의 lot이다. DF_WADS_GOOD_BAD_LOT·DF_WADS_WF_LIST·DF_WADS_MAIN_OPER·WADS_TABLE은 쓰지 않는다.
 - 데이터 단위만으로 테이블의 한 행이 고유 wafer 하나 또는 고유 die 하나라고 단정하지 않는다. 상세 컬럼, 식별 키, 집계·재검사 규칙은 실제 schema와 확인된 업무 정의를 따른다.
 - 검사 단계가 명시되지 않은 “수율”은 PT1H를 뜻한다. 다른 test가 명시되면 해당 test를 따른다. 이 기본값은 검사를 명시한 질문의 자재(lot/wafer) 선정에 쓰지 않는다.
 - 자재 선정은 검사(공정)별로 독립이다. 여러 검사를 함께 요청하면 검사마다 그 검사의 측정 기록으로 따로 고르며 검사별 lot/wafer 목록이 달라도 된다. 한 검사로 고른 목록을 다른 검사에 쓰지 않는다.
diff --git a/yield_addons/plugins/yield/plugin.yaml b/yield_addons/plugins/yield/plugin.yaml
index 65b7b057bd..c51c3dd79c 100644
--- a/yield_addons/plugins/yield/plugin.yaml
+++ b/yield_addons/plugins/yield/plugin.yaml
@@ -9,5 +9,6 @@ provides_tools:
   - load_wafer_maps
   - render_yield_table
   - query_lot_history
+  - get_wads_reports
 provides_hooks:
   - pre_llm_call
diff --git a/yield_addons/plugins/yield/tools/registry.py b/yield_addons/plugins/yield/tools/registry.py
index ae005419e0..e6b88380c1 100644
--- a/yield_addons/plugins/yield/tools/registry.py
+++ b/yield_addons/plugins/yield/tools/registry.py
@@ -96,8 +96,9 @@ def yield_registry():
     from .load_wafer_maps import register as load_wafer_maps
     from .table_artifact import register as table_artifact
     from .lot_history import register as lot_history
+    from .wads_reports import register as wads_reports
 
     registry = ToolRegistry()
-    for register in (query_db, list_tables, load_wafer_maps, table_artifact, lot_history):
+    for register in (query_db, list_tables, load_wafer_maps, table_artifact, lot_history, wads_reports):
         register(registry)
     return registry
diff --git a/yield_addons/plugins/yield/tools/wads_html.py b/yield_addons/plugins/yield/tools/wads_html.py
new file mode 100644
index 0000000000..98603c2100
--- /dev/null
+++ b/yield_addons/plugins/yield/tools/wads_html.py
@@ -0,0 +1,181 @@
+"""Allow-list sanitizer for WADS report HTML (standard library only).
+
+The reports are static documents: headings, tables, inline CSS and images (base64 ``<img>``, SVG only as a
+``data:image/svg+xml`` image, where it cannot run script). Inline ``<svg>`` is dropped with its content.
+Everything else is removed: scripts and other active elements with their content, event-handler
+attributes, links, and any URL that is not a ``data:image`` URI. The dashboard serves the result under a
+script-free CSP as a second line of defence.
+"""
+from __future__ import annotations
+
+import re
+from html import escape
+from html.parser import HTMLParser
+
+DOCUMENT_TAGS = {
+    "html", "body", "div", "span", "p", "br", "hr", "h1", "h2", "h3", "h4", "h5", "h6", "b", "i", "u", "s",
+    "strong", "em", "small", "sub", "sup", "pre", "code", "blockquote", "ul", "ol", "li", "dl", "dt", "dd",
+    "table", "caption", "colgroup", "col", "thead", "tbody", "tfoot", "tr", "th", "td", "figure", "figcaption",
+    "img", "section", "header", "footer", "center", "font", "label",
+}
+# Dropped together with everything inside them.
+CONTENT_DROPPED = {
+    "script", "noscript", "template", "iframe", "frameset", "object", "applet", "title",
+    "textarea", "select", "option", "button", "math", "svg", "audio", "video", "canvas", "xmp", "plaintext", "noembed",
+    "noframes",
+}
+VOID = {"br", "hr", "img", "col"}
+# Void elements that are dropped: they have no content and no end tag to wait for.
+VOID_DROPPED = {"embed", "frame", "source", "track", "param", "base", "link", "meta", "input", "keygen"}
+ATTRIBUTES = {
+    "class", "id", "title", "alt", "width", "height", "align", "valign", "border", "cellpadding", "cellspacing",
+    "colspan", "rowspan", "span", "scope", "bgcolor", "color", "face", "size", "style", "dir", "lang",
+}
+DATA_IMAGE = re.compile(r"data:image/(?:png|jpeg|gif|webp|svg\+xml);base64,[A-Za-z0-9+/=\s]+", re.IGNORECASE)
+UNSAFE_CSS = re.compile(r"url\s*\(|@import|expression\s*\(|javascript:|behavior\s*:|-moz-binding|<", re.IGNORECASE)
+
+
+def _safe_value(name: str, value: str) -> bool:
+    if name == "style":
+        return not UNSAFE_CSS.search(value)
+    return "javascript:" not in value.lower()
+
+
+class _Sanitizer(HTMLParser):
+    def __init__(self):
+        super().__init__(convert_charrefs=True)
+        self.out: list[str] = []
+        self.dropping: list[str] = []  # open content-dropped elements
+        self.open: list[str] = []      # open allowed elements, for balanced closing
+        self.style: list[str] | None = None
+
+    def _attrs(self, tag, attrs):
+        parts = []
+        for name, value in attrs:
+            name = name.lower()
+            value = value or ""
+            if tag == "img" and name == "src":
+                if DATA_IMAGE.fullmatch(value.strip()):
+                    parts.append(f' src="{escape(value.strip())}"')
+                continue
+            if name in ATTRIBUTES and _safe_value(name, value):
+                parts.append(f' {name}="{escape(value)}"')
+        return "".join(parts)
+
+    def handle_starttag(self, tag, attrs):
+        if self.dropping:
+            if tag in CONTENT_DROPPED and tag not in VOID:
+                self.dropping.append(tag)
+            return
+        if tag in VOID_DROPPED:
+            return
+        if tag in CONTENT_DROPPED:
+            self.dropping.append(tag)
+            return
+        if tag == "style":
+            self.style = []
+            return
+        if tag in DOCUMENT_TAGS:
+            if tag == "img" and not any(n.lower() == "src" and DATA_IMAGE.fullmatch((v or "").strip())
+                                        for n, v in attrs):
+                return
+            self.out.append(f"<{tag}{self._attrs(tag, attrs)}>")
+            if tag not in VOID:
+                self.open.append(tag)
+
+    def handle_startendtag(self, tag, attrs):
+        self.handle_starttag(tag, attrs)
+        if tag in CONTENT_DROPPED and self.dropping and self.dropping[-1] == tag:
+            self.dropping.pop()
+
+    def handle_endtag(self, tag):
+        if self.dropping:
+            if tag in self.dropping:
+                del self.dropping[len(self.dropping) - 1 - self.dropping[::-1].index(tag):]
+            return
+        if tag == "style" and self.style is not None:
+            css = "".join(self.style)
+            if not UNSAFE_CSS.search(css):
+                self.out.append(f"<style>{css}</style>")
+            self.style = None
+            return
+        if tag in self.open:
+            while self.open:
+                last = self.open.pop()
+                self.out.append(f"</{last}>")
+                if last == tag:
+                    break
+
+    def handle_data(self, data):
+        if self.dropping:
+            return
+        if self.style is not None:
+            self.style.append(data)
+            return
+        self.out.append(escape(data, quote=False))
+
+    def result(self) -> str:
+        self.close()
+        return "".join(self.out) + "".join(f"</{tag}>" for tag in reversed(self.open))
+
+
+def has_content(document: str) -> bool:
+    """Whether a sanitized document shows anything: text outside tags and styles, or an image."""
+    body = re.sub(r"<style>.*?</style>", "", document, flags=re.DOTALL)
+    return "<img " in body or bool(re.sub(r"<[^>]*>", "", body).strip())
+
+
+class _Text(HTMLParser):
+    """Visible text of a sanitized report: one line per heading, paragraph, caption or table row (cells joined
+    by " | "); images become "[그림: alt]" without their data; styles are skipped."""
+    BLOCK = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "figcaption", "caption", "br", "table",
+             "figure", "section", "pre", "blockquote", "dt", "dd"}
+
+    def __init__(self):
+        super().__init__(convert_charrefs=True)
+        self.lines: list[str] = []
+        self.line: list[str] = []
+        self.skip = 0
+
+    def _flush(self):
+        text = re.sub(r"\s+", " ", "".join(self.line)).strip(" |")
+        if text:
+            self.lines.append(text)
+        self.line = []
+
+    def handle_starttag(self, tag, attrs):
+        if tag in ("style", "script"):
+            self.skip += 1
+        elif tag == "img":
+            alt = next((v for n, v in attrs if n == "alt" and v), "")
+            self.line.append(f" [그림: {alt}] " if alt else " [그림] ")
+        elif tag in ("td", "th") and self.line:
+            self.line.append(" | ")
+        elif tag in self.BLOCK:
+            self._flush()
+
+    def handle_endtag(self, tag):
+        if tag in ("style", "script"):
+            self.skip = max(0, self.skip - 1)
+        elif tag in self.BLOCK:
+            self._flush()
+
+    def handle_data(self, data):
+        if not self.skip:
+            self.line.append(data)
+
+
+def report_text(document: str) -> str:
+    """The text a reader sees in a sanitized report, without images, styles or markup."""
+    parser = _Text()
+    parser.feed(document)
+    parser.close()
+    parser._flush()
+    return "\n".join(parser.lines)
+
+
+def sanitize_report_html(text: str) -> str:
+    """A self-contained, script-free HTML document holding only the allowed parts of ``text``."""
+    parser = _Sanitizer()
+    parser.feed(text)
+    return '<!DOCTYPE html><meta charset="utf-8">' + parser.result()
diff --git a/yield_addons/plugins/yield/tools/wads_reports.py b/yield_addons/plugins/yield/tools/wads_reports.py
new file mode 100644
index 0000000000..a01bae2dbf
--- /dev/null
+++ b/yield_addons/plugins/yield/tools/wads_reports.py
@@ -0,0 +1,138 @@
+"""Show WADS report originals (DF_WADS_REPORT.HTML) on screen as sanitized HTML artifacts.
+
+The model sees the report keys and, for each shown report, its text (headings, table rows, captions; no images,
+styles or markup), capped per report and per call. The HTML goes to artifact files only. Counts, lists and
+trends of reports stay with query_db.
+"""
+from __future__ import annotations
+
+import asyncio
+from datetime import datetime, timedelta
+from typing import Annotated
+
+from pydantic import AfterValidator, Field, StringConstraints, model_validator
+
+from .query_db import _connection, _serialize
+from .registry import ToolResult, ToolSpec
+from .types import Contract, ResultTable, check_period_order, plant_local
+from .wads_html import has_content, report_text, sanitize_report_html
+
+MAX_REPORTS = 10
+MAX_HTML_CHARS = 4 * 1024 * 1024  # a larger original is listed but not read or shown
+KIND = "wads-report"  # the dashboard serves this kind under a script-free CSP
+TEXT_CHARS = 3000         # per report; real reports are about 2,000 characters of text
+TOTAL_TEXT_CHARS = 15000  # per call
+COLUMNS = ["lotcd", "category", "parameter", "end_tm", "displayed", "html_bytes", "note", "text"]
+SELECT = ("SELECT LOTCD, CATEGORY, PARAMETER, END_TM, HTML FROM DF_WADS_REPORT "
+          "WHERE LOTCD = :lot_cd AND END_TM >= :start_time AND END_TM < :end_time{parameters} "
+          "ORDER BY END_TM DESC, PARAMETER, CATEGORY")
+
+LotCode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=10)]
+Parameter = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]
+KST_OFFSET = timedelta(hours=9)
+KST_RULE = ("KST wall time without an offset, e.g. 2026-11-01T00:00:00 (+09:00 is also accepted). "
+            "Z, +00:00 or any other offset is refused.")
+
+
+def _kst_wall_time(value: datetime) -> datetime:
+    """Report END_TM is KST wall time. A model that appends Z to a KST time would shift the period by nine hours,
+    so only naive or +09:00 bounds are accepted; the shared PlantTime conversion stays for the other tools."""
+    offset = value.utcoffset()
+    if offset is not None and offset != KST_OFFSET:
+        wall = value.replace(tzinfo=None).isoformat()
+        raise ValueError(f"start_time/end_time must be KST wall time without an offset; got offset {offset}. "
+                         f"Resend the same KST wall time without Z or offset, e.g. '{wall}', and keep every other "
+                         "argument unchanged.")
+    return plant_local(value)
+
+
+KstTime = Annotated[datetime, AfterValidator(_kst_wall_time)]
+
+
+class WadsReportsInput(Contract):
+    lot_cd: LotCode = Field(description="Product LOT code (DF_WADS_REPORT.LOTCD), exact, e.g. 4SS.")
+    start_time: KstTime = Field(description="Inclusive report END_TM. " + KST_RULE)
+    end_time: KstTime = Field(description="Exclusive report END_TM. " + KST_RULE)
+    parameters: list[Parameter] = Field(default_factory=list, max_length=20, description=(
+        "Exact PARAMETER names as stored, e.g. 'IGATE(P)'. Omit for every parameter."))
+    max_reports: int = Field(default=5, ge=1, le=MAX_REPORTS, description=(
+        f"Reports to show, newest END_TM first (default 5, at most {MAX_REPORTS})."))
+
+    @model_validator(mode="after")
+    def validate_period(self):
+        check_period_order(self.start_time, self.end_time)
+        return self
+
+
+def _read(args):
+    """(rows for the key table, [(title, sanitized html)]) for the newest ``max_reports`` matching reports."""
+    binds = {"lot_cd": args.lot_cd, "start_time": args.start_time, "end_time": args.end_time}
+    names = list(dict.fromkeys(args.parameters))
+    binds.update({f"p{index}": name for index, name in enumerate(names)})
+    in_list = (" AND PARAMETER IN (" + ", ".join(f":p{index}" for index in range(len(names))) + ")") if names else ""
+    rows, shown = [], []
+    with _connection() as connection, connection.cursor() as cursor:
+        cursor.execute("SET TRANSACTION READ ONLY")
+        cursor.execute(SELECT.format(parameters=in_list), binds)
+        for lotcd, category, parameter, end_tm, html in cursor:
+            row = {"lotcd": lotcd, "category": category, "parameter": parameter, "end_tm": _serialize(end_tm),
+                   "displayed": False, "html_bytes": None, "note": "", "text": ""}
+            if len(shown) < args.max_reports:
+                # A CLOB locator knows its length: check it before reading the whole original.
+                size = html.size() if callable(getattr(html, "size", None)) else len(html or "")
+                if size > MAX_HTML_CHARS:
+                    row["note"] = f"원문이 {MAX_HTML_CHARS // 1024 // 1024}M자를 넘어 표시하지 않음"
+                else:
+                    text = _serialize(html) or ""
+                    row["html_bytes"] = len(text.encode("utf-8"))
+                    document = sanitize_report_html(text)
+                    if has_content(document):
+                        row["displayed"] = True
+                        row["text"] = report_text(document)
+                        shown.append((f"WADS {lotcd} {parameter} {row['end_tm']}", document))
+                    else:
+                        row["note"] = "원문이 비어 있거나 정제 후 남은 내용이 없어 표시하지 않음"
+            rows.append(row)
+    _cap_texts(rows)
+    return rows, shown
+
+
+def _cap_texts(rows):
+    left = TOTAL_TEXT_CHARS
+    for row in rows:
+        text = row["text"]
+        if not text:
+            continue
+        if left <= 0:
+            row["text"] = f"[생략: 호출당 텍스트 상한 {TOTAL_TEXT_CHARS}자. max_reports를 줄이거나 parameters로 좁혀 다시 조회]"
+            continue
+        keep = min(len(text), TEXT_CHARS, left)
+        if keep < len(text):
+            row["text"] = text[:keep] + f"…[잘림: 전체 {len(text)}자 중 앞 {keep}자]"
+        left -= keep
+
+
+async def get_wads_reports(args, ctx):
+    rows, shown = await asyncio.to_thread(_read, args)
+    total = len(rows)
+    summary = (f"WADS 리포트 {total}건 중 {len(shown)}건 표시(END_TM 최신순)." if total
+               else "조건에 맞는 WADS 리포트 0건.")
+    return ToolResult(
+        tables=[ResultTable(table_id="wads_reports", title="WADS 리포트 키", columns=COLUMNS, rows=rows, complete=True)],
+        artifacts=[{"title": title, "data": html, "kind": KIND} for title, html in shown],
+        summary=summary, status="success" if total else "empty",
+        scope={"get_wads_reports": {"lot_cd": args.lot_cd, "start_time": args.start_time.isoformat(sep=" "),
+                                    "end_time": args.end_time.isoformat(sep=" "), "parameters": args.parameters,
+                                    "matched": total, "displayed": len(shown)}})
+
+
+def register(registry):
+    registry.add(ToolSpec("get_wads_reports",
+        "WADS 리포트(DF_WADS_REPORT) 원문을 화면에 보여 주는 전용 도구다. LOTCD와 리포트 END_TM 기간 [start, end)로 "
+        "찾고 parameters로 PARAMETER를 정확히 거른다. END_TM 최신순 max_reports건(기본 5, 최대 10)의 원문을 "
+        "정제한 HTML artifact로 저장하고, 표의 text 열에 리포트마다 원문의 글자 부분(제목, 표 행, 그림 설명. 그림 자체는 없음)을 "
+        f"담는다(리포트당 {TEXT_CHARS}자, 호출당 {TOTAL_TEXT_CHARS}자 상한, 넘으면 잘림 표시). 리포트 요약·내용 질문은 이 text로 답한다. "
+        "답변에는 artifact_refs의 markdown 줄을 그대로 넣는다. "
+        "리포트 건수·목록·추이 같은 통계는 이 도구가 아니라 query_db로 조회한다. "
+        "리포트 END_TM 기간은 맵 측정 기간이 아니다.",
+        WadsReportsInput, get_wads_reports, read_only=True, effect="artifact"))
diff --git a/yield_addons/tests/test_wads_reports.py b/yield_addons/tests/test_wads_reports.py
new file mode 100644
index 0000000000..3379518735
--- /dev/null
+++ b/yield_addons/tests/test_wads_reports.py
@@ -0,0 +1,192 @@
+"""get_wads_reports: WADS report originals shown as sanitized, script-free HTML artifacts (fake Oracle, no secrets)."""
+import json
+import sqlite3
+from pathlib import Path
+
+import pytest
+
+from conftest import plugin_module
+from test_plugin_api import A, client, employees, get, publish
+from test_yield_plugin import call, registered
+
+PNG = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
+HOSTILE = (
+    "<html><body><h2>WADS IGATE(P)</h2><script>alert('x')</script>"
+    "<img src=\"x\" onerror=\"alert(1)\"><img src=\"https://evil.example/t.png\" alt=\"external\">"
+    f"<img src=\"{PNG}\" alt=\"trend\" onload=\"alert(2)\">"
+    "<table><tr><th>LOT_ID</th></tr><tr><td onclick=\"alert(3)\">4SSABCD</td></tr></table>"
+    "<a href=\"javascript:alert(4)\">link text</a><iframe src=\"https://evil.example\"><p>inner</p></iframe>"
+    "<style>body{background:url(https://evil.example/b.png)}</style><style>td{color:red}</style>"
+    "<p style=\"background:url(https://evil.example/c.png)\">styled</p><svg><script>alert(5)</script></svg>"
+    "<p>SECRET_BODY_MARKER</p></body></html>")
+
+
+@pytest.fixture
+def wads(fake_db, tmp_path):
+    """DF_WADS_REPORT in the fake Oracle: 12 IGATE(P) reports a day apart plus one other parameter."""
+    with sqlite3.connect(tmp_path / "oracle.db") as db:
+        db.execute("CREATE TABLE DF_WADS_REPORT (LOTCD, CATEGORY, PARAMETER, END_TM, HTML)")
+        rows = [("4SS", "PT1H_TEST", "IGATE(P)", f"2026-11-{day:02d} 10:00:00",
+                 HOSTILE.replace("WADS IGATE(P)", f"WADS IGATE(P) day {day}")) for day in range(1, 13)]
+        rows.append(("4SS", "PT1H_TEST", "GATE_OX(G)", "2026-11-05 09:00:00", "<html><body><p>gate</p></body></html>"))
+        rows.append(("4SA", "PT1H_TEST", "IGATE(P)", "2026-11-05 09:00:00", "<html><body><p>other lot</p></body></html>"))
+        db.executemany("INSERT INTO DF_WADS_REPORT VALUES (?, ?, ?, ?, ?)", rows)
+    return fake_db
+
+
+PERIOD = dict(start_time="2026-11-01T00:00:00", end_time="2026-12-01T00:00:00")
+
+
+def artifact_texts(out):
+    directory = Path(out["result_dir"])
+    return [(directory / ref["filename"]).read_text(encoding="utf-8") for ref in out["artifact_refs"]]
+
+
+@pytest.mark.parametrize("args", [
+    dict(start_time="2026-11-01T00:00:00", end_time="2026-12-01T00:00:00"),      # no lot_cd
+    dict(lot_cd="4SS", start_time="2026-11-01T00:00:00"),                        # no end_time
+    dict(lot_cd="4SS", start_time="2026-12-01T00:00:00", end_time="2026-11-01T00:00:00"),
+    dict(lot_cd="4SS", max_reports=11, **PERIOD),
+    dict(lot_cd="4SS", max_reports=0, **PERIOD),
+    dict(lot_cd="4SS", html=True, **PERIOD),
+])
+def test_invalid_input_is_refused(registered, wads, workdir, args):
+    out = call(registered, "get_wads_reports", **args)
+    assert out["status"] == "error" and out["error_type"] == "ValidationError"
+
+
+def test_newest_reports_up_to_the_cap_with_n_of_m(registered, wads, workdir):
+    out = call(registered, "get_wads_reports", lot_cd="4SS", parameters=["IGATE(P)"], **PERIOD)
+    assert out["summary"].startswith("WADS 리포트 12건 중 5건 표시")
+    table = out["tables"][0]
+    assert table["table_id"] == "wads_reports" and table["total_rows"] == 12
+    shown = [row for row in table["preview_rows"] if row["displayed"]]
+    assert [row["end_tm"][:10] for row in shown] == [f"2026-11-{day:02d}" for day in (12, 11, 10, 9, 8)]
+    assert [ref["title"][:24] for ref in out["artifact_refs"]] == ["WADS 4SS IGATE(P) 2026-1"] * 5
+    assert [f"day {day}<" in text for text, day in zip(artifact_texts(out), (12, 11, 10, 9, 8))] == [True] * 5
+
+    out = call(registered, "get_wads_reports", lot_cd="4SS", max_reports=10, **PERIOD)
+    assert out["summary"].startswith("WADS 리포트 13건 중 10건 표시") and len(out["artifact_refs"]) == 10
+
+
+def test_parameters_and_period_match_exactly(registered, wads, workdir):
+    assert call(registered, "get_wads_reports", lot_cd="4SS", parameters=["IGATE"], **PERIOD)["status"] == "empty"
+    out = call(registered, "get_wads_reports", lot_cd="4SS", parameters=["GATE_OX(G)"],
+               start_time="2026-11-05T09:00:00", end_time="2026-11-05T09:00:01")
+    assert out["summary"].startswith("WADS 리포트 1건 중 1건") and "<p>gate</p>" in artifact_texts(out)[0]
+    # end_time is exclusive.
+    assert call(registered, "get_wads_reports", lot_cd="4SS", parameters=["GATE_OX(G)"],
+                start_time="2026-11-05T00:00:00", end_time="2026-11-05T09:00:00")["status"] == "empty"
+
+
+def test_model_gets_report_text_but_no_markup_images_or_script(registered, wads, workdir):
+    out = call(registered, "get_wads_reports", lot_cd="4SS", max_reports=1, **PERIOD)
+    text = out["tables"][0]["preview_rows"][0]["text"]
+    assert text.splitlines()[0] == "WADS IGATE(P) day 12"
+    assert "LOT_ID" in text and "4SSABCD" in text and "SECRET_BODY_MARKER" in text and "[그림: trend]" in text
+    model = json.dumps(out, ensure_ascii=False)
+    for banned in ("base64", "iVBORw0KGgo", "alert(", "<script", "<table", "<td", "inner", "color:red", "evil.example"):
+        assert banned not in model, banned
+    csv = Path(out["tables"][0]["csv_path"]).read_text(encoding="utf-8")
+    assert "base64" not in csv and "<td" not in csv
+    assert all(row["text"] == "" for row in out["tables"][0]["preview_rows"] if not row["displayed"])
+
+
+def test_report_text_keeps_table_rows_and_numbers():
+    text = plugin_module("tools.wads_html").report_text(plugin_module("tools.wads_html").sanitize_report_html(
+        "<html><body><style>td{color:red}</style><h3>2. Wafer list</h3>"
+        "<table><tr><th>#</th><th>LOT_ID</th><th>fail rate (%)</th></tr><tr><td>1</td><td>4SSTQXD</td><td>1.77</td></tr></table>"
+        f"<figure><img alt=\"bad map 1\" src=\"{PNG}\"><figcaption>#1 4SSTQXD.22 IGATE(P) 50/2821 chip</figcaption></figure>"
+        "<script>document.write('INJECTED')</script></body></html>"))
+    assert text.splitlines() == ["2. Wafer list", "# | LOT_ID | fail rate (%)", "1 | 4SSTQXD | 1.77",
+                                 "[그림: bad map 1]", "#1 4SSTQXD.22 IGATE(P) 50/2821 chip"]
+
+
+def test_text_is_capped_per_report_and_per_call(registered, fake_db, tmp_path, workdir):
+    module = plugin_module("tools.wads_reports")
+    long_html = "<html><body>" + "".join(f"<p>{i:05d} " + "x" * 94 + "</p>" for i in range(60)) + "</body></html>"
+    with sqlite3.connect(tmp_path / "oracle.db") as db:
+        db.execute("CREATE TABLE DF_WADS_REPORT (LOTCD, CATEGORY, PARAMETER, END_TM, HTML)")
+        db.executemany("INSERT INTO DF_WADS_REPORT VALUES (?, ?, ?, ?, ?)",
+                       [("4SC", "PT1H_TEST", f"P{day}", f"2026-11-{day:02d} 10:00:00", long_html) for day in range(1, 11)])
+    out = call(registered, "get_wads_reports", lot_cd="4SC", max_reports=10, **PERIOD)
+    texts = [row["text"] for row in out["tables"][0]["preview_rows"]]
+    full = len(module.report_text(module.sanitize_report_html(long_html)))
+    assert full > module.TEXT_CHARS
+    kept = module.TOTAL_TEXT_CHARS // module.TEXT_CHARS
+    assert all(t.endswith(f"…[잘림: 전체 {full}자 중 앞 {module.TEXT_CHARS}자]") for t in texts[:kept])
+    assert all(t.startswith("[생략: 호출당 텍스트 상한") for t in texts[kept:]) and len(texts[kept:]) == 10 - kept
+    assert len(out["artifact_refs"]) == 10
+
+
+def test_sanitized_artifact_keeps_data_images_and_drops_active_content(registered, wads, workdir):
+    text = artifact_texts(call(registered, "get_wads_reports", lot_cd="4SS", max_reports=1, **PERIOD))[0]
+    lowered = text.lower()
+    for banned in ("<script", "alert(", "onerror", "onload", "onclick", "evil.example", "javascript:", "<iframe",
+                   "<svg", "href=", "url("):
+        assert banned not in lowered, banned
+    assert f'<img src="{PNG}" alt="trend">' in text
+    assert "<td>4SSABCD</td>" in text and "link text" in text and "<style>td{color:red}</style>" in text
+    assert "<p>styled</p>" in text and "inner" not in text
+
+
+def test_sanitizer_passes_a_real_report_shape_through():
+    sanitize = plugin_module("tools.wads_html").sanitize_report_html
+    report = (f"<html><body><style>.maps{{display:flex}}</style><h2>WADS 4SS</h2><figure><img alt=\"m\" src=\"{PNG}\">"
+              "<figcaption>#1 &lt;LOT&gt;</figcaption></figure><table border=\"1\"><tr><td colspan=\"2\">1.5</td></tr>"
+              "</table></body></html>")
+    assert sanitize(report) == '<!DOCTYPE html><meta charset="utf-8">' + report
+
+
+def test_wads_artifact_is_served_script_free_and_other_html_keeps_its_csp(client, employees, registered, wads,
+                                                                           tmp_path):
+    employees.session(A, "s1")
+    employees.act_as(A)
+    out = call(registered, "get_wads_reports", lot_cd="4SS", max_reports=1, **PERIOD)
+    ref = out["artifact_refs"][0]
+    assert ref["kind"] == "wads-report" and ref["mime"] == "text/html"
+    for method in ("GET", "HEAD"):
+        page = get(client, f"/artifacts/{ref['artifact_id']}", method, session_id="s1")
+        assert page.status_code == 200 and page.headers["content-type"].startswith("text/html")
+        policy = [part.strip() for part in page.headers["content-security-policy"].split(";")]
+        assert policy[0] == "sandbox" and "default-src 'none'" in policy and "img-src data:" in policy
+        assert not any("script" in part for part in policy)
+    other = publish(employees, A, "s1", tmp_path)["artifact_refs"][1]
+    page = get(client, f"/artifacts/{other['artifact_id']}", session_id="s1")
+    assert page.headers["content-security-policy"].startswith("sandbox allow-scripts;")
+
+
+def test_head_styles_and_void_embeds_do_not_swallow_the_report():
+    sanitize = plugin_module("tools.wads_html").sanitize_report_html
+    text = sanitize("<html><head><title>t</title><style>td{color:red}</style></head><body>"
+                    "<embed src=\"https://evil.example/x\"><p>after embed</p><frame><p>after frame</p></body></html>")
+    assert "<style>td{color:red}</style>" in text and "<p>after embed</p>" in text and "<p>after frame</p>" in text
+    assert "evil.example" not in text and ">t<" not in text
+
+
+def test_empty_original_is_listed_but_not_counted_as_shown(registered, wads, tmp_path, workdir):
+    with sqlite3.connect(tmp_path / "oracle.db") as db:
+        db.executemany("INSERT INTO DF_WADS_REPORT VALUES (?, ?, ?, ?, ?)", [
+            ("4SB", "PT1H_TEST", "IGATE(P)", "2026-11-03 10:00:00", None),
+            ("4SB", "PT1H_TEST", "IGATE(P)", "2026-11-02 10:00:00", "<html><body><script>x()</script></body></html>"),
+            ("4SB", "PT1H_TEST", "IGATE(P)", "2026-11-01 10:00:00", "<html><body><p>ok</p></body></html>")])
+    out = call(registered, "get_wads_reports", lot_cd="4SB", **PERIOD)
+    assert out["summary"].startswith("WADS 리포트 3건 중 1건 표시") and len(out["artifact_refs"]) == 1
+    rows = out["tables"][0]["preview_rows"]
+    assert [row["displayed"] for row in rows] == [False, False, True] and rows[0]["note"] and rows[1]["note"]
+
+
+@pytest.mark.parametrize("suffix", ["Z", "+00:00", "-05:00"])
+def test_offset_other_than_kst_is_refused_with_the_wall_time_to_resend(registered, wads, workdir, suffix):
+    out = call(registered, "get_wads_reports", lot_cd="4SS", parameters=["GATE_OX(G)"],
+               start_time="2026-11-05T09:00:00" + suffix, end_time="2026-11-05T09:00:01" + suffix)
+    assert out["status"] == "error" and out["error_type"] == "ValidationError"
+    assert "without an offset" in out["error"] and "'2026-11-05T09:00:00'" in out["error"]
+
+
+@pytest.mark.parametrize("suffix", ["", "+09:00"])
+def test_kst_wall_time_with_or_without_plus_nine_reads_the_same_report(registered, wads, workdir, suffix):
+    out = call(registered, "get_wads_reports", lot_cd="4SS", parameters=["GATE_OX(G)"],
+               start_time="2026-11-05T09:00:00" + suffix, end_time="2026-11-05T09:00:01" + suffix)
+    assert out["summary"].startswith("WADS 리포트 1건 중 1건")
+    assert out["scope"]["get_wads_reports"]["start_time"] == "2026-11-05 09:00:00"
diff --git a/yield_addons/tests/test_yield_plugin.py b/yield_addons/tests/test_yield_plugin.py
index 6a210ba865..f00246840b 100644
--- a/yield_addons/tests/test_yield_plugin.py
+++ b/yield_addons/tests/test_yield_plugin.py
@@ -9,7 +9,7 @@ import pytest
 
 from conftest import plugin_module
 
-TOOLS = {"query_db", "list_tables", "load_wafer_maps", "render_yield_table", "query_lot_history"}
+TOOLS = {"query_db", "list_tables", "load_wafer_maps", "render_yield_table", "query_lot_history", "get_wads_reports"}
 WAFER_ITEM_TOOLS = {"kanban_create", "kanban_comment", "kanban_list"}
 
 
````

### P12. 첫 메시지 안내 끄는 엔진 설정 (WK-S12)

원본 커밋 `bb3340c5dc`(2026-12-16)에서 엔진 파일 두 개만 뽑은 것입니다(엔진 테스트 `tests/agent/test_onboarding.py` 변경은 뺌). 경로는 HERMES 루트 기준입니다.

````diff
diff --git a/agent/onboarding.py b/agent/onboarding.py
index 9724666610..bc1f8b74dd 100644
--- a/agent/onboarding.py
+++ b/agent/onboarding.py
@@ -159,9 +159,12 @@ def first_contact_turn_note(
     return the plain intro note. Returns ``None`` when this is not the first
     contact (non-empty session history or prior sessions exist on the install).
     ``onboarding_run_active``: the chat is running first-run onboarding, whose opening replaces this note.
+    ``onboarding.first_contact: off`` returns ``None``: no intro and no offer (a managed deployment's own UI).
     """
     if not session_history_empty or install_has_prior_sessions or onboarding_run_active:
         return None
+    if str(_onboarding_section(config).get("first_contact", "")).strip().lower() == "off":
+        return None
     try:
         if (
             profile_build_mode(config) == "ask"
diff --git a/hermes_cli/config_defaults.py b/hermes_cli/config_defaults.py
index 69f5eefc2f..6935e111f9 100644
--- a/hermes_cli/config_defaults.py
+++ b/hermes_cli/config_defaults.py
@@ -2318,6 +2318,7 @@ DEFAULT_CONFIG = {
     "onboarding": {
         "seen": {},
         "profile_build": "ask",  # first-ever message: ask = offer; off = plain intro only
+        "first_contact": "on",  # off = no first-ever-message note at all (no intro, no offer)
         # Desktop first run, root profile only (onboarding_run.py): None = fresh install; true = next launch; false = done
         "run": None,
     },
````

### P13. 사번 홈에 첫 대화 안내 끔 (WK-S12)

원본 커밋 `47cb2dcf93`(2026-12-16). 경로는 HERMES 루트 기준입니다. P12 뒤에 적용합니다(테스트가 P12 의 엔진 설정을 씁니다).

````diff
diff --git a/yield_addons/config.yaml.template b/yield_addons/config.yaml.template
index cfc191a4a0..7fb8ffbb2c 100644
--- a/yield_addons/config.yaml.template
+++ b/yield_addons/config.yaml.template
@@ -37,6 +37,10 @@ auxiliary:
 curator:
   enabled: false
 
+# Y-Agent has its own welcome: no Hermes self-introduction or profile offer on the first message.
+onboarding:
+  first_contact: "off"
+
 # The original kanban board is unused (wafer items live in the yield plugin), so its gateway
 # watchers stay off. Not disabled_toolsets: [kanban], which would also drop the yield kanban_* tools.
 kanban:
diff --git a/yield_addons/router.py b/yield_addons/router.py
index 7bb51a4381..845c44f86e 100644
--- a/yield_addons/router.py
+++ b/yield_addons/router.py
@@ -275,9 +275,11 @@ class Router:
 
         # Homes made before automatic learning was switched off get the same switches.
         learning = (section(section(settings, "auxiliary"), "background_review"), section(settings, "curator"))
-        if fresh or any(block.get("enabled") is not False for block in learning):
+        onboarding = section(settings, "onboarding")  # and no Hermes intro/profile offer on a first message
+        if fresh or any(block.get("enabled") is not False for block in learning) or onboarding.get("first_contact") != "off":
             for block in learning:
                 block["enabled"] = False
+            onboarding["first_contact"] = "off"
             temp = home / "config.yaml.tmp"
             temp.write_text(yaml.safe_dump(settings, allow_unicode=True, sort_keys=False), encoding="utf-8")
             os.replace(temp, config)
diff --git a/yield_addons/tests/test_first_contact_off.py b/yield_addons/tests/test_first_contact_off.py
new file mode 100644
index 0000000000..df726c334d
--- /dev/null
+++ b/yield_addons/tests/test_first_contact_off.py
@@ -0,0 +1,34 @@
+"""Y-Agent homes get no Hermes first-message intro or profile offer, new homes and existing ones alike."""
+import os
+import subprocess
+import sys
+
+from conftest import REPO
+
+PROBE = ("from agent.onboarding import first_contact_turn_note\n"
+         "from hermes_cli.config import load_config\n"
+         "from hermes_constants import get_hermes_home\n"
+         "print(repr(first_contact_turn_note(load_config(), get_hermes_home() / 'config.yaml', "
+         "session_history_empty=True, install_has_prior_sessions=False)))")
+
+
+def _first_message_note(home):
+    env = {key: value for key, value in os.environ.items() if not key.startswith(("ORACLE_", "HERMES_"))}
+    env["HERMES_HOME"] = str(home)
+    done = subprocess.run([sys.executable, "-c", PROBE], cwd=REPO, env=env,
+                          capture_output=True, text=True, timeout=120, check=True)
+    return done.stdout.strip().splitlines()[-1]
+
+
+def test_existing_and_new_homes_send_no_first_contact_note(tmp_path):
+    from test_router import _router
+
+    proxy = _router(tmp_path, "none")
+    old = proxy.workspace("T9000001") / ".hermes"
+    old.mkdir(parents=True)
+    (old / "config.yaml").write_text("model:\n  default: kept/model\n", encoding="utf-8")
+    assert "first message ever" in _first_message_note(old)
+
+    for employee in ("T9000001", "T9000002"):
+        _, home = proxy._prepare_home(employee)
+        assert _first_message_note(home) == "None"
````

### P14. 사번 dashboard 샌드박스 기본 끔 (WK-S13)

원본 커밋 `988c7aa948`(2026-12-18)에서 `router.py`와 `tests/test_router.py`만 뽑은 것입니다(README·PORTING·설명서 문장 수정은 뺌). 경로는 HERMES 루트 기준입니다. P13 뒤에 적용합니다.

````diff
diff --git a/yield_addons/router.py b/yield_addons/router.py
index 845c44f86e..8e16101a36 100644
--- a/yield_addons/router.py
+++ b/yield_addons/router.py
@@ -7,8 +7,8 @@ and WebSocket traffic to it unchanged except for the dashboard's own session tok
 
 Hermes is a single-owner agent: its chat socket grants the owner shell.exec, cli.exec and config
 writes. Isolation between employees is therefore one process per employee, confined by the OS:
-Seatbelt on macOS, pasta + bubblewrap on Linux. Windows has no sandbox here; it runs only as an
-explicit, unconfined local test (``--sandbox none``).
+Seatbelt on macOS, pasta + bubblewrap on Linux, when asked for with ``--sandbox``. The default is
+``none``: in-house deployments need no isolation between employees, and a pod may have no bwrap.
 
     python yield_addons/router.py --port 9141 --backend-ports 9142-9149 [--allowed-origin URL ...]
                                   [--sandbox auto|seatbelt|bwrap|none] [--ui yagent|console]
@@ -61,10 +61,11 @@ REPO = ADDONS.parent
 COOKIE = "lastuser"
 EMPLOYEE_ID = re.compile(r"[A-Za-z0-9_-]{1,32}")
 SANDBOX_EXEC = "/usr/bin/sandbox-exec"
-# Sandbox -> the executables it needs. "none" is the unconfined local-test mode (Windows).
+# Sandbox -> the executables it needs. "none", the default, runs every dashboard unconfined.
 SANDBOX_TOOLS = {"seatbelt": [SANDBOX_EXEC], "bwrap": ["bwrap", "pasta"], "none": []}
 AUTO_SANDBOX = {"darwin": "seatbelt", "linux": "bwrap"}
-NO_SANDBOX_WARNING = "NO SANDBOX, LOCAL TEST MODE: every employee's dashboard runs unconfined as this OS user"
+NO_SANDBOX_WARNING = ("NO SANDBOX: every employee's dashboard runs unconfined as this OS user and can read "
+                      "every other employee's folder")
 # What a Linux dashboard sees of the host besides the code, the Python install and its workspace.
 LINUX_SYSTEM = ["/usr", "/bin", "/sbin", "/lib", "/lib64", "/etc/alternatives", "/etc/ssl", "/etc/pki",
                 "/etc/ca-certificates", "/etc/resolv.conf", "/etc/hosts", "/etc/nsswitch.conf", "/etc/passwd",
@@ -529,9 +530,9 @@ def main() -> None:
     parser.add_argument("--backend-ports", type=_port_range, default=_port_range("9142-9149"))
     parser.add_argument("--allowed-origin", action="append", default=[],
                         help="Extra browser Origin allowed besides same-origin (repeatable)")
-    parser.add_argument("--sandbox", default=os.environ.get("YIELD_SANDBOX", "auto"),
-                        help="auto (Seatbelt on macOS, bwrap on Linux), seatbelt, bwrap, or none: an unconfined "
-                             "local test, the only way to start on Windows (env YIELD_SANDBOX)")
+    parser.add_argument("--sandbox", default=os.environ.get("YIELD_SANDBOX", "none"),
+                        help="none (the default: every dashboard unconfined), auto (Seatbelt on macOS, bwrap on "
+                             "Linux), seatbelt, or bwrap (env YIELD_SANDBOX)")
     parser.add_argument("--ui", choices=UI_CHOICES, default=os.environ.get("YIELD_UI", "yagent"),
                         help="screen at /: yagent (yagent_frontend) or console (web_console, also always at "
                              "/legacy/) (env YIELD_UI)")
diff --git a/yield_addons/tests/test_router.py b/yield_addons/tests/test_router.py
index 900ec38ca5..e65dca8092 100644
--- a/yield_addons/tests/test_router.py
+++ b/yield_addons/tests/test_router.py
@@ -340,6 +340,29 @@ def test_router_startup_without_sandbox_says_so(monkeypatch, caplog, fake_runtim
     assert any(router.NO_SANDBOX_WARNING in r.message for r in caplog.records)
 
 
+@pytest.mark.parametrize("flag, environ, expected", [
+    ([], None, "none"), (["--sandbox", "bwrap"], None, "bwrap"), ([], "bwrap", "bwrap"),
+    (["--sandbox", "seatbelt"], None, "seatbelt"), (["--sandbox", "none"], "bwrap", "none"),
+])
+def test_router_starts_unconfined_unless_a_sandbox_is_named(flag, environ, expected, monkeypatch, caplog,
+                                                            fake_runtime):
+    started = []
+    monkeypatch.delenv("YIELD_SANDBOX", raising=False)
+    if environ:
+        monkeypatch.setenv("YIELD_SANDBOX", environ)
+    monkeypatch.setattr(sys, "argv", ["router.py", *flag, "--backend-ports", "9151",
+                                      "--tools-dir", str(fake_runtime["tools_dir"]),
+                                      "--node", str(fake_runtime["node"])])
+    monkeypatch.setattr(router, "oracle_env", dict)
+    monkeypatch.setattr(router.shutil, "which", lambda tool: f"/usr/bin/{tool}")
+    monkeypatch.setattr(router.web, "run_app", lambda app, **kw: started.append(app["router"]))
+    with caplog.at_level(logging.INFO, logger="yield.router"):
+        router.main()
+    assert started[0].sandbox == expected
+    warned = any(router.NO_SANDBOX_WARNING in r.message for r in caplog.records)
+    assert warned == (expected == "none")
+
+
 def _pairs(command, flag):
     return [tuple(command[i + 1:i + 3]) for i, part in enumerate(command) if part == flag]
 
````
