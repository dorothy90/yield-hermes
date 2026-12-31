---
name: lot-history-legend
description: "LOT 이벤트 이력(FDC 알람·Q-TIME·트러블 등, query_lot_history)과 이벤트 LOT 후속 맵, DF_WF_LEGEND 공정 이력, 장비·챔버·레시피·레티클별 수율 비교 규칙. 이 조회나 비교를 하기 전에 읽는다."
version: 1.0.0
author: Yield team
---

# LOT 이벤트 이력과 공정 레전드 (수율 업무 지식의 일부)

매 턴 지침(용어집, 미확인 사항)과 함께 적용한다.

## 테이블 설명 (사용자 확인, 2026-11-10)

### LOT 이벤트 이력

- LOT 이벤트 이력의 키는 LOT_ID다. `query_lot_history`는 FDC 알람 등 지정한 이벤트 종류의 상세 행과 LOT별 건수를 반환한다. 전체 LOT 이력은 FDC, Q-TIME, 트러블, 예정 조치, 샘플 분할 다섯 종류다.
- FDC 알람 기간은 DF_FDC_ALARM.TRANSFER_TM에 적용한다. 이벤트 LOT와 DF_BIN_JSON의 연결 키는 두 테이블의 LOT_ID다. 후속 맵의 lot_result_id는 해당 조회의 전체 LOT 집합을 가리킨다. 이벤트 LOT로 그리는 이 후속 맵에서만, 맵 측정 시점 제한은 별도 요청이 있을 때 적용한다. 측정 기록으로 고른 자재의 맵에는 고를 때 쓴 측정 기간을 그대로 적용한다. lot_map_coverage는 요청한 검사·LOT의 전체 매칭 결과이며, 0건이면 그 검사에 표시할 맵이 없다는 뜻이다. 다른 검사나 연관 LOT는 별도의 조회 범위다.

### DF_WF_LEGEND (wafer별 공정 이력·레전드, 사용자 확인, 2026-11-15)

- 한 wafer는 여러 OPER_ID 행을 가진다. 행은 공정 순서이며 OPER_DET_DESC는 공정 설명이다.
- 식별 키는 LOT_ID, WF_ID, ALIAS_LOT_ID, LOT_CD, PROD_ID다. 수율 테이블 DF_WF_ALL_PRB_V2와는 LOT_ID와 WF_ID=WFID로 조인한다. WF_ID는 선행 0 없는 문자다(예: '7').
- 레전드 열: EQP_ID(장비), EQP_CH(챔버), RECIPE_ID, RETICLE_ID·STEPPER_ID·STEPPER_RECIPE_ID·CHUCK_ID·START_CHUCK_ID(포토 공정에만 값), ZONE_ID, EQP_MODEL_CD, FLOW_ID, PORT_NO, BATCH_ID, WF_CNT, RWK_CNT(리워크 횟수), HOT_TYP, TRBL_LOT_YN, DELAY_TIME, END_TM(공정 종료 시각 'YYYY-MM-DD HH24:MI:SS').
- 장비·챔버·레시피·레티클 등 레전드별 수율 비교는 이 테이블과 DF_WF_ALL_PRB_V2를 LOT_ID 및 WF_ID=WFID로 조인해 query_db와 Python으로 멤버십을 조회·구성한다. OPER_ID별 EQP_ID 그룹을 포함한 모든 공식 그룹 수율 표는 render_yield_table로 렌더링하며 직접 만들지 않는다. 같은 OPER_ID에서 한 wafer에 여러 EQP 행이 매칭되면 임의 중복 제거 없이 clarify로 분류 기준을 확인한다. 기간(최근 N주)은 기존 규칙대로 수율 측정일 기준이다. 사용자가 OPER_ID나 공정 설명을 주면 이 테이블에서 찾는다.
- 장비 이력 조회에는 DF_WF_LEGEND를 사용한다. DF_LEGEND_LONG과 DF_FDC_ALARM은 장비 이력 용도로 쓰지 않는다.
