---
name: prb-yield-data
description: "DF_WF_ALL_PRB_V2·DF_ALL_PARA_PRB·DF_GMS_YIELD_* 조회, 수율·bin·item 파라미터·cummap 수치, lot/wafer 수 세기, 재검사 선택, 최근 N주/월/일, 기간·그룹 리포트 규칙. 이 테이블을 조회하거나 수율 수치를 설명하기 전에 읽는다."
version: 1.0.0
author: Yield team
---

# 웨이퍼 수율·파라미터 데이터 (수율 업무 지식의 일부)

매 턴 지침(용어집, 미확인 사항)과 함께 적용한다.

## 사용자가 확인한 사내 업무 정의

- 시각 대응(사용자 확인, 2026-11-06): 동일한 대응 테스트의 DF_BIN_JSON.END_TM과 DF_WF_ALL_PRB_V2.MEASURETIME_START는 같은 값이다. DF_BIN_JSON의 날짜를 사용했다는 이유만으로 날짜가 틀렸다고 판단하지 않는다. 두 테이블의 데이터 단위 차이와 시각 값의 동일성은 구분한다. 대응 키나 재검사 간 매칭 규칙은 이 설명만으로 추정하지 않는다.
- 데이터 단위만으로 테이블의 한 행이 고유 wafer 하나 또는 고유 die 하나라고 단정하지 않는다. 상세 컬럼, 식별 키, 집계·재검사 규칙은 실제 schema와 확인된 업무 정의를 따른다.
- 검사 순서와 pass die(사용자 확인, 2026-12-27): FABOUT 이후 PT1H TEST → PT1C TEST → PT2H TEST 순이다. 모든 자재의 필수 검사 여부는 확정하지 않는다. PT1H TEST에서 bin category(PARAM_NM)가 PT1H인 die가 pass die이며 “수율”은 보통 이 비율이다(PT1C, PT2H 동일).
- 공정명 표기(사용자 확인, 2026-12-27): 공정명(PROCESS, OPER_DET_DESC 등)은 테이블·행에 따라 'PT1H TEST' 또는 'PT1H'이며 같은 검사다(PT1C, PT2H 동일). PARAM_NM은 항상 'PT1H'다. 도구는 두 표기를 함께 찾아 'PT1H TEST'로 보여 주나 query_db 결과·group_by에는 저장 표기가 그대로 나온다.
- WFID는 LOT 안의 웨이퍼 번호다. 다른 LOT에 같은 번호가 있을 수 있다. 자재 목록의 전체 웨이퍼 수는 같은 조회 범위의 LOT별 고유 웨이퍼 수를 합산한 값이다.
- test별 bin rate를 모두 합치면 1이 된다. die 검사 이후 left와 right SDA symbol을 부여하며, 예를 들어 `??`는 pass이고 각 심볼별 fail이 지정된다. 전체 심볼별 매핑은 아직 제공되지 않았다.
- test별 item parameter도 있다. 이는 screen 값이 아니라 품질을 의미할 수도 있으며, die 수율 분석 업무에서 중요하다. item parameter를 bin rate와 동일하게 취급하거나 합이 1이라고 가정하지 않는다.

## 기존 구현 참고 — 사용자 확인 정의와 구분

사용자 확인 정의나 공개 표준으로 승격하지 않고 실제 schema·도구 계약과 대조하며, 매 턴 지침의 “아직 확인되지 않은 사항”을 해소한 것으로 취급하지 않는다.

- 웨이퍼 PT1H/PT1C 수율은 DF_WF_ALL_PRB_V2의 PARAM_NM='PT1H'/'PT1C'이고 PROCESS가 그 검사인 값이며 0–1 비율이다.
- 오늘·일별 수율 조회는 DF_WF_ALL_PRB_V2에서 PROCESS와 `MEASURETIME_START >= :start_dt AND MEASURETIME_START < :end_dt`를 함께 필터링하고 PARAM_NM별로 집계한다(PT1H만 물으면 PARAM_NM='PT1H'). DF_BIN_JSON에서 고른 lot만으로 날짜 조건 없이 수율을 조회하면 요청한 테스트 범위를 보존했다고 보장할 수 없다.
- 수율·불량 수치는
  DF_WF_YLD 계열 웨이퍼 테이블에서 가져오며 맵으로 계산하지 않는다.
- bin은 왼쪽 문자와 오른쪽 문자를 결합한 두 글자다.
  결합한 쌍이 DF_SYMBOL_BIN.REGEX_PATTERN에 매칭될 때만 fail이다.
- cummap은 선택된 wafer·measurement의 공통 좌표별
  `fail_rate = fail_count / observation_count`다. 좌표에 유효 관측이 없으면
  NaN이며 missing die는 pass가 아니다. 단일 wafer도 분모 1의 0/1 rate다.
- 특정 bin cummap은 지정 bin 집합만 분자에 포함하고 좌표별 유효 관측
  분모는 바꾸지 않는다. binmap은 cummap과 다른 지표다.
- 재측정은 measurement_id로 구분하며 어떤 측정을 포함했는지 정책과
  `(lot_id, wf_id, measurement_id)` 구성으로 남긴다.
- DF_WF_ALL_PRB_V2에서 한 웨이퍼(GORUPKEY)·PROCESS의 bin PARAM_NM(X(Y) 형태)과 pass PARAM_NM(PT1H/PT1C, '??' 비율)의 합은 1이다. CFTA는 bin(B)이지만 이 합에 포함하지 않는다. item PARAM(VTH, FMAX 등)은 테스트 측정값이며 bin이 아니므로 합이 1일 필요가 없다.

## 테이블 설명 (사용자 확인, 2026-11-10)

### DF_ALL_PARA_PRB (제품·공정별 파라미터 목록)

- 제품(LOT_CD)과 검사공정(PROC_GBN_CD: PT1H, PT1C)마다 어떤 파라미터(PARAM_NM)가 있는지 담은 목록이다.
- PARAM_KIND_CD: I는 item(VTH, FMAX 같은 측정값), B는 bin(X(Y) 모양, pass bin PT1H·PT1C, CFTA)이다.
- PARAM_SEQNO: 공정 안에서의 표시 순서다.
- YIELD_TABLE: 렌더러가 DF_ALL_PARA_PRB에서 해당 LOT_CD의 TRIM(YIELD_TABLE)='o' 파라미터를 직접 조회한다. PT1H, PT1C, PT2H(해당 항목이 있는 제품만) 차례로 각각 PARAM_SEQNO 순서에 따라 정확한 PARAM_NM을 표시하며 x는 제외한다. 주차·그룹 보고서 파라미터는 x100 소수 1자리, % 없이 표시한다. GMS는 원값 소수 1자리, lot/wafer 수는 정수다. 답변에는 전체 파라미터가 아니라 YIELD_TABLE='o' 파라미터라고 설명한다.

### DF_WF_ALL_PRB_V2 (wafer별 수율·파라미터 값)

- 한 행은 wafer 하나·검사공정(PROCESS) 하나·파라미터(PARAM_NM) 하나의 값(VALUE)이다.
- LOT_CD(PRODUCT와 같은 값)는 제품 코드다.
- ALIAS_LOT_ID는 원래 lot이다. LOT_ID는 ALIAS_LOT_ID와 같거나, 스플릿된 lot이면 다른 ID다(예: 4SS7T9A → 4SS7T9AA, 4SSOYR2 → 4SSZ11TA). 원래 lot은 ID 모양으로 짐작하지 말고 ALIAS_LOT_ID 컬럼으로 확인한다. lot은 LOT_ID를 뜻하고 lot 수는 distinct LOT_ID로 센다(스플릿 lot도 별도 lot).
- WFID는 wafer 번호이며 한 자리 번호는 앞에 0 없이 적힌다(예: '7'). ALIAS_LOT_ID_N은 ALIAS_LOT_ID.두 자리 wafer 번호(예: 4SSTQXD.05)이고, GORUPKEY는 LOT_ID.두 자리 wafer 번호(예: 4SS7T9AA.10)다. wafer 수는 distinct GORUPKEY로 센다. 키를 직접 만들 때 WFID를 그대로 붙이지 말고 GORUPKEY·ALIAS_LOT_ID_N 컬럼을 사용한다.
- PARAM_NM과 PARAM_SEQNO는 DF_ALL_PARA_PRB의 PARAM_NM·PARAM_SEQNO와 같다. BINITEM은 I=item, B=bin이며 DF_ALL_PARA_PRB.PARAM_KIND_CD와 같은 구분이다.
- WEEK_HYNIX는 ISO 주차 'YYYY-WW'(월요일 시작, Oracle IYYY-IW)로 측정 날짜의 ISO 주차와 같다. YEAR·MONTH·DAY는 측정 날짜이며 TRUNC(MEASURETIME_START)와 일치한다. 최근 N주/월/일은 LOT_CD의 PT1H 검사에서 MAX(MEASURETIME_START)의 날짜를 기준으로 하고 이 값은 get_latest_measurement로 조회하며 LAST_UPDATE나 호스트 시계를 사용하지 않는다. 해당 행이 없으면 기간을 만들지 않는다.
- MEASURETIME_START·MEASURETIME_END는 테스트 측정 시작·종료 시각이다. 동일 LOT_CD 안에서 (LOT_ID, WFID, PROCESS, MEASURETIME_START, MEASURETIME_END)가 같은 행들을 한 테스트로 본다. 제품 전체에서 (LOT_CD, LOT_ID, WFID, PROCESS)별 START가 가장 최신인 테스트만 사용하고, START 동률이면 END가 최신인 테스트를 선택한다. START·END가 모두 같으면 모든 행을 유지해 기존 SUM/COUNT로 집계한다. LOT_ID 또는 WFID가 NULL이면 제거하지 않는다. 이 선택 후 START 기준 측정일로 기간·버킷을 필터링하므로 재시험은 최신 버킷으로 이동하며 최신 테스트가 기간 밖이면 제외된다. 기간·lot·wafer 리포트와 기준일 조회에 같은 규칙을 적용한다.
- GMS 테이블은 DF_GMS_YIELD_WEEKLY / DF_GMS_YIELD_MONTHLY / DF_GMS_YIELD_DAILY이며 PERIOD_DATE는 각각 YYYYWW / YYYYMM / YYYYMMDD다(버킷의 대시 제거). 모두 LOTCODE, FAB_YIELD, PRB_YIELD, CUM0_YIELD를 제공하며 CUM2/PNT 원천 컬럼은 없다.
- 최근 N은 기준 측정일의 버킷까지 연속 ISO 주/달력 월/날짜를 포함한다. 최근 N개월의 주별 결합은 첫 달 1일~기준 측정일에 겹치는 모든 ISO 주를 포함하며, 집계 날짜는 그 닫힌 구간으로 제한한다.
- 리포트 구현 계약(업무 정의와 구분): 기간 리포트가 보존한 lot_population의 pt1h_mean은 해당 기간 lot의 PT1H 값에 대한 평균이며 pt1h_value_count는 그 평균의 관측 건수다. 이 통계는 그룹 구성·순위 판단의 근거이며 wafer 수와 동일하지 않다. 그룹 파라미터 집계는 저장된 value_sum/value_count를 합쳐 계산하고 lot 평균을 단순 평균하지 않는다. 그룹은 lot 멤버십(group_id,lot_id) 또는 wafer 멤버십(member_grain:"wafer", group_id,lot_id,wf_id)으로 정의한다. wf_id는 PRB WFID 원문 문자열이며 표시 이름만으로 구성원을 추정하지 않는다.
- 그 밖의 컬럼(T_ET~E1_E2 영역 값, AREA_STATUS, REPAIR_VAL, REJ_YN, TESTER_MODEL 등)의 업무 의미는 아직 확인되지 않았으므로 추정해서 쓰지 않는다.

### DF_GMS_YIELD_WEEKLY (제품별 주차 GMS)

- 한 행은 제품(LOTCODE) 하나·주차(PERIOD_DATE) 하나의 FAB_YIELD, PRB_YIELD, CUM0_YIELD다.
- PERIOD_DATE는 대시 없는 'YYYYWW' 문자열(예: '202646')이다. 문자열이라 '>= 2026-46' 같은 대시 형식 비교는 모든 주차에 맞아 버리므로, 필요한 주차를 'YYYYWW'로 바꿔 IN으로 조회한다.
