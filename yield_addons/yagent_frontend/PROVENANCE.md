# yagent_frontend 출처와 우리가 고친 점

## 출처

- 저장소: taeuk8 `y-agent-yield-hermes`, 브랜치 `yield/yagent-integrated`, 커밋 `d12b3f09f0`
  ("Add Y-Agent frontend, Pretendard font bundle, Workflow Studio, Windows Electron config, and internal migration guide")
- 가져온 것: `yagent_frontend/harness_console`(소스, `public/`, `dist/`)과 `yagent_frontend/desktop`(Electron).
  작업 트리가 아니라 커밋 내용(`git archive d12b3f09f0 yagent_frontend`)을 풀었습니다.
- 가져오지 않은 것
  - `harness_console`의 옛 이식 기록 문서 9개(`PLAN.md`, `PORTING_BASELINE.md`, `PR8_PORTING.md`, `PR9_PORTING.md`,
    `PR9B_RUNBOOK.md`, `PR10_COMMIT_PLAN.md`, `PR10_LIMITS.md`, `PR10_ROLLBACK.md`, `PR31_EVAL_REPORT.md`).
    현재 진입 경로 안내가 아닌 역사 문서입니다(그쪽 README가 그렇게 밝힘).
  - `yield_addons/yagent_server.py`. 필요한 기능만 `yield_addons/yagent_ui.py`로 다시 썼습니다(아래).
- 공통 조상: 두 화면 모두 yield-agent `aab7c6eb`의 `08-YieldAgent/harness_console`에서 갈라졌습니다
  (`web_console/PROVENANCE.json`과 같은 출처). 아래 병합의 기준점입니다.

## 빠져 있던 소스 복원

taeuk8 커밋에는 `src/hermes/app/capabilities/connectors/data/`(6개 파일)가 없습니다. 루트 `.gitignore`의 `data/` 규칙이
이 소스 폴더까지 삼켰고, taeuk8 작업 트리에도 없습니다. 이 폴더는 두 화면이 손대지 않은 공통 조상 그대로이므로
`web_console`의 같은 폴더(공통 조상과 바이트 단위로 같음)를 복사했습니다. `harness_console/.gitignore`에
`!/src/hermes/app/capabilities/connectors/data/**`와 `!dist/**`를 넣어 다시 빠지지 않게 했습니다.

## 우리가 고친 점

원칙: 화면 모양은 taeuk8 것, 백엔드 계약은 우리 `web_console` 것. 파일마다 공통 조상 / web_console / taeuk8의
3방향 병합(`git merge-file`)을 했습니다.

| 파일 | 바꾼 것 | 이유 |
| --- | --- | --- |
| `src/platform/*` (`web-host.ts`, `capability-gate.ts`, `yield-manifest.generated.json`과 테스트) | `web_console` 것으로 교체 | taeuk8은 이 폴더를 고치지 않았습니다. 원본 Hermes 규약(`rpcMode:'legacy'`), `/gateway-m1` 접두어 제거, 다운로드를 소유권 확인 아티팩트 API로 |
| `src/web/HermesWebApp.tsx` | `rpcMode:'legacy'`, `withWebGatewayCompat` 제거, `ArtifactPresentationProvider`와 `SessionWaferGallery`(세션 맵 갤러리) 연결 | 원본 Hermes는 `session.create`의 `request_id`를 `code 4000`으로 거부 |
| `src/web/gateway-compat.ts`(+테스트) | 삭제 | authority 규약 호환층. legacy에서는 쓰지 않음 |
| `src/web/entry.tsx` | `web_console` 것으로 교체 | 사번이 바뀌면 브라우저 저장소 비우기(`meta yield-employee`). taeuk8의 같은 출처 연결 기본값은 이미 들어 있음 |
| `src/web/yield-api.ts`, `wafer-map-data.ts`, `artifact-presentation.tsx`, `session-wafer-gallery.tsx`, `matrix-panel-bridge.ts`(+테스트) | `web_console`에서 복사 | 결과·아티팩트 API(`/api/plugins/yield/*`) 클라이언트, 세션 맵 갤러리, 결과 요약 캐시 |
| `src/hermes/lib/media.ts`, `components/assistant-ui/markdown-text.tsx`, `components/chat/preview-attachment.tsx` | `web_console` 것 | taeuk8은 이 파일을 고치지 않았음. 우리 도구가 내는 `/api/plugins/yield/artifacts/...` 링크를 받음 |
| `src/hermes/components/assistant-ui/embeds/frame-embed.tsx` | 병합: 우리 정규화 경로(`matrixArtifactPath`) + taeuk8 `OpenOriginalLink` | taeuk8의 `?embedded=true`는 우리 아티팩트 API가 받지 않는 쿼리 |
| `src/web/ProductPicker.tsx`, `wafer-map-gallery.tsx`, `web.css` | 자동 병합(갈등 부분은 둘 다 또는 taeuk8 모양) | 제품 목록은 `/api/plugins/yield/products` |
| `src/web/Workflows.tsx`, `Workflows.css` | "모의 화면" 표시 띠 추가 | 워크플로 스튜디오 백엔드는 모의 응답뿐 |
| `.env.production` | `VITE_YAGENT_WORKFLOWS=1` | 이 값이 없으면 빌드에 워크플로 메뉴가 빠짐. `npm run build`만으로 같은 dist가 나오게 |
| 테스트 몇 개 | legacy 규약·우리 경로에 맞춤, 위치 의존 경로 수정 | `HermesWebApp.test.tsx`, `presentation.test.tsx`, `wafer-map-matrix.test.tsx`, `web-layout.test.tsx`, `busy-composer.test.tsx` |

그대로 둔 것: 스킬·MCP 화면은 taeuk8의 `/harness/skills`, `/harness/mcp/servers*` 모양을 씁니다. 서버
(`yield_addons/yagent_ui.py`)가 원본 `/api/*`로 옮겨 줍니다. 워크플로 스튜디오 번들(`public/workflow-studio/`)은
소스가 없어 빌드 결과 그대로입니다. `desktop/`은 고치지 않았습니다.

## 알려진 한계

- `busy-composer.test.tsx`의 "interrupt-and-send" 1건이 실패합니다. taeuk8 커밋에서도 실패하는 것으로, 새 컴포저가
  서버 설정의 바쁠 때 전송 방식(`interrupt`)을 읽지 않고 `steer`로 보냅니다. 화면 동작이 바뀐 것이라 테스트만
  고치지 않았습니다.
- 워크플로 스튜디오는 모의입니다. `/harness/workflows/agents`, `/harness/workflows/execute-step`은 고정 답을 주고
  `/harness/workflows/hooks/*`, `/harness/workflow-demo/mock-yield`는 501입니다.
