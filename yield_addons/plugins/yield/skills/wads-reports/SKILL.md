---
name: wads-reports
description: "WADS 리포트(DF_WADS_REPORT)와 good/bad wafer(DF_GOOD_BAD_WF) 테이블의 컬럼 뜻과 키. WADS 질문에 조회하거나 답하기 전에 읽는다."
version: 1.0.0
author: Yield team
---

# WADS 리포트 데이터 (수율 업무 지식의 일부)

매 턴 지침(용어집, 미확인 사항)과 함께 적용한다.

## 사용자가 확인한 사내 업무 정의

- WADS 리포트(사용자 정의, 2026-12-16): DF_WADS_REPORT는 LOTCD(제품 코드), CATEGORY('PT1H_TEST'), PARAMETER(fail 파라미터 이름, 예 'IGATE(P)'), END_TM(KST), HTML(리포트 원문 CLOB: 트렌드 scatterplot, wafer list, 유사 parameter list, bad map)이다.
- WADS good/bad wafer(사용자 정의, 2026-12-16): DF_GOOD_BAD_WF는 리포트 1건당 1행이며 OPER_PARA(리포트 CATEGORY||'_'||PARAMETER, 예 'PT1H_TEST_IGATE(P)'), END_TM(리포트 END_TM과 같은 값, KST), LOT_CD(리포트 LOTCD), GOOD_WF·BAD_WF('LOT_ID.두 자리 wafer 번호'를 ', '로 이은 목록, 예 'TSSK226.15, TSSK545.03')다. LOT_ID가 SYN으로 시작해도 같은 제품의 lot이다. DF_WADS_GOOD_BAD_LOT·DF_WADS_WF_LIST·DF_WADS_MAIN_OPER·WADS_TABLE은 쓰지 않는다.
