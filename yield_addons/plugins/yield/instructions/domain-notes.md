# 수율 업무 지식 — 사용자 편집 문서

## 출처와 적용 범위

아래 사내 업무 정의는 사용자가 직접 설명한 내용(2026-11-06)이다. 공개된 반도체 일반 설명과 구분하며, 다른 회사·공정에도 같은 의미라고 일반화하지 않는다. 사용자 최신 정정과 실제 데이터의 명시적 정의를 우선한다. 이 문서는 업무 배경이지 DB 조회 결과나 저수율 판정 정책 자체가 아니다.

## 사용자가 확인한 사내 업무 정의

- 데이터 단위(사용자 확인, 2026-11-06): DF_BIN_JSON은 die level data이고, DF_WF_ALL_PRB_V2는 wafer level data다. wafer 수율·파라미터 조회(일별 포함)에는 DF_WF_ALL_PRB_V2만, die 위치·심볼·map 분석에는 DF_BIN_JSON을 사용한다. DF_BIN_JSON 행 수를 wafer 수로 세거나 wafer 수율 조회를 die 데이터 조회로 대체하지 않는다. DF_DIE_TO_WF_YLD는 더 이상 사용하지 않으므로 조회하지 않는다.
- 시각 대응(사용자 확인, 2026-11-06): 동일한 대응 테스트의 DF_BIN_JSON.END_TM과 DF_WF_ALL_PRB_V2.MEASURETIME_START는 같은 값이다. DF_BIN_JSON의 날짜를 사용했다는 이유만으로 날짜가 틀렸다고 판단하지 않는다. 두 테이블의 데이터 단위 차이와 시각 값의 동일성은 구분한다. 대응 키나 재검사 간 매칭 규칙은 이 설명만으로 추정하지 않는다.
- WADS 리포트(사용자 정의, 2026-12-16): DF_WADS_REPORT는 LOTCD(제품 코드), CATEGORY('PT1H_TEST'), PARAMETER(fail 파라미터 이름, 예 'IGATE(P)'), END_TM(KST), HTML(리포트 원문 CLOB: 트렌드 scatterplot, wafer list, 유사 parameter list, bad map)이다. HTML 원문은 query_db로 읽지 않는다.
- WADS good/bad wafer(사용자 정의, 2026-12-16): DF_GOOD_BAD_WF는 리포트 1건당 1행이며 OPER_PARA(리포트 CATEGORY||'_'||PARAMETER, 예 'PT1H_TEST_IGATE(P)'), END_TM(리포트 END_TM과 같은 값, KST), LOT_CD(리포트 LOTCD), GOOD_WF·BAD_WF('LOT_ID.두 자리 wafer 번호'를 ', '로 이은 목록, 예 'TSSK226.15, TSSK545.03')다. 리포트와는 LOTCD=LOT_CD, CATEGORY||'_'||PARAMETER=OPER_PARA, END_TM=END_TM으로 조인한다. LOT_ID가 SYN으로 시작해도 같은 제품의 lot이다. DF_WADS_GOOD_BAD_LOT·DF_WADS_WF_LIST·DF_WADS_MAIN_OPER·WADS_TABLE은 쓰지 않는다.
- 데이터 단위만으로 테이블의 한 행이 고유 wafer 하나 또는 고유 die 하나라고 단정하지 않는다. 상세 컬럼, 식별 키, 집계·재검사 규칙은 실제 schema와 확인된 업무 정의를 따른다.
- 검사 단계가 명시되지 않은 “수율”은 PT1H를 뜻한다. 다른 test가 명시되면 해당 test를 따른다. 이 기본값은 검사를 명시한 질문의 자재(lot/wafer) 선정에 쓰지 않는다.
- 자재 선정은 검사(공정)별로 독립이다. 여러 검사를 함께 요청하면 검사마다 그 검사의 측정 기록으로 따로 고르며 검사별 lot/wafer 목록이 달라도 된다. 한 검사로 고른 목록을 다른 검사에 쓰지 않는다.
- 검사 순서와 pass die(사용자 확인, 2026-12-27): FABOUT 이후 PT1H TEST → PT1C TEST → PT2H TEST 순이다. 모든 자재의 필수 검사 여부는 확정하지 않는다. PT1H TEST에서 bin category(PARAM_NM)가 PT1H인 die가 pass die이며 “수율”은 보통 이 비율이다(PT1C, PT2H 동일).
- 공정명 표기(사용자 확인, 2026-12-27): 공정명(PROCESS, OPER_DET_DESC 등)은 테이블·행에 따라 'PT1H TEST' 또는 'PT1H'이며 같은 검사다(PT1C, PT2H 동일). PARAM_NM은 항상 'PT1H'다. 도구는 두 표기를 함께 찾아 'PT1H TEST'로 보여 주나 query_db 결과·group_by에는 저장 표기가 그대로 나온다.
- “오늘 팹아웃 자재”는 통상 오늘 테스트가 찍힌 자재를 언급하는 업무 표현이다. 실제 FABOUT 날짜와 테스트 날짜는 별개다. 요청 맥락에 맞는 테스트 시각 컬럼을 확인하고, 둘을 자동으로 동일시하지 않는다. 검사를 명시하면 그 검사의 테스트 시각으로 고른다.
- 동일시점 팹아웃(사용자 확인, 2026-11-15): 동일한 PT 측정일 범위를 뜻하며 실제 FABOUT 날짜 범위와는 구분한다.
- WFID는 LOT 안의 웨이퍼 번호다. 다른 LOT에 같은 번호가 있을 수 있다. 자재 목록의 전체 웨이퍼 수는 같은 조회 범위의 LOT별 고유 웨이퍼 수를 합산한 값이다.
- test별 bin rate를 모두 합치면 1이 된다. die 검사 이후 left와 right SDA symbol을 부여하며, 예를 들어 `??`는 pass이고 각 심볼별 fail이 지정된다. 전체 심볼별 매핑은 아직 제공되지 않았다.
- test별 item parameter도 있다. 이는 screen 값이 아니라 품질을 의미할 수도 있으며, die 수율 분석 업무에서 중요하다. item parameter를 bin rate와 동일하게 취급하거나 합이 1이라고 가정하지 않는다.

## 아직 확인되지 않은 사항

- PT1H / PT1C / PT2H 명칭의 풀네임과 H/C 등의 의미를 추정해 확정하지 않는다.
- 실제 FABOUT 시각의 정의는 미확인이다.
- 재검사 선택 기준, 최초/최종 검사 우선순위, 중복 처리 기준은 미확인이다.
- 수율과 bin rate의 정확한 분모, 제외 die, 결측·미측정 처리 기준은 미확인이다. 아래 cummap 구현의 좌표별 분모와 업무 수율 분모를 혼동하지 않는다.
- `??` 이외의 전체 left/right SDA 심볼과 fail/bin 매핑, 매핑 테이블의 업무상 권위는 미확인이다.
- 저수율 판정 임계값·기준 출처는 미확인이다. 85%를 기본 기준으로 사용하지 않는다.
- 시간대: 오프셋 없는 시각은 KST(공장 현지 시각)다. 테스트 날짜 컬럼과 “오늘”의 마감 시각은 실제 데이터 정의를 확인한다. 미래 날짜나 최신 데이터 날짜로 요청 날짜를 임의 대체하지 않는다.

## 기존 구현 참고 — 사용자 확인 정의와 구분

다음은 기존 문서에 있던 구현 설명이다. 사용자 확인 정의나 공개 표준으로 승격하지 않고 실제 schema·도구 계약과 대조하며, 위 미확인 사항을 해소한 것으로 취급하지 않는다.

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

- 제품(LOT_CD)과 검사공정(PROC_GBN_CD: PT1H, PT1C)마다 어떤 파라미터(PARAM_NM)가 있는지 담은 목록이다. PARAM_NM은 DF_WF_ALL_PRB_V2의 PARAM_NM과 같은 이름이다.
- PARAM_KIND_CD: I는 item(VTH, FMAX 같은 측정값), B는 bin(X(Y) 모양, pass bin PT1H·PT1C, CFTA)이다.
- PARAM_SEQNO: 공정 안에서의 표시 순서다.
- YIELD_TABLE: 렌더러가 DF_ALL_PARA_PRB에서 해당 LOT_CD의 TRIM(YIELD_TABLE)='o' 파라미터를 직접 조회한다. PT1H, PT1C, PT2H(해당 항목이 있는 제품만) 차례로 각각 PARAM_SEQNO 순서에 따라 정확한 PARAM_NM을 표시하며 x는 제외한다. 주차·그룹 보고서 파라미터는 x100 소수 1자리, % 없이 표시한다. GMS는 원값 소수 1자리, lot/wafer 수는 정수다. 답변에는 전체 파라미터가 아니라 YIELD_TABLE='o' 파라미터라고 설명한다.

### DF_WF_ALL_PRB_V2 (wafer별 수율·파라미터 값)

- 한 행은 wafer 하나·검사공정(PROCESS) 하나·파라미터(PARAM_NM) 하나의 값(VALUE)이다. wafer 수율과 파라미터 조회는 이 테이블을 사용한다.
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

### LOT 이벤트 이력

- LOT 이벤트 이력의 키는 LOT_ID다. `query_lot_history`는 FDC 알람 등 지정한 이벤트 종류의 상세 행과 LOT별 건수를 반환한다. 전체 LOT 이력은 FDC, Q-TIME, 트러블, 예정 조치, 샘플 분할 다섯 종류다.
- FDC 알람 기간은 DF_FDC_ALARM.TRANSFER_TM에 적용한다. 이벤트 LOT와 DF_BIN_JSON의 연결 키는 두 테이블의 LOT_ID다. 후속 맵의 lot_result_id는 해당 조회의 전체 LOT 집합을 가리킨다. 이벤트 LOT로 그리는 이 후속 맵에서만, 맵 측정 시점 제한은 별도 요청이 있을 때 적용한다. 측정 기록으로 고른 자재의 맵에는 고를 때 쓴 측정 기간을 그대로 적용한다. lot_map_coverage는 요청한 검사·LOT의 전체 매칭 결과이며, 0건이면 그 검사에 표시할 맵이 없다는 뜻이다. 다른 검사나 연관 LOT는 별도의 조회 범위다.

### DF_WF_LEGEND (wafer별 공정 이력·레전드, 사용자 확인, 2026-11-15)

- 한 wafer는 여러 OPER_ID 행을 가진다. 행은 공정 순서이며 OPER_DET_DESC는 공정 설명이다.
- 식별 키는 LOT_ID, WF_ID, ALIAS_LOT_ID, LOT_CD, PROD_ID다. 수율 테이블 DF_WF_ALL_PRB_V2와는 LOT_ID와 WF_ID=WFID로 조인한다. WF_ID는 선행 0 없는 문자다(예: '7').
- 레전드 열: EQP_ID(장비), EQP_CH(챔버), RECIPE_ID, RETICLE_ID·STEPPER_ID·STEPPER_RECIPE_ID·CHUCK_ID·START_CHUCK_ID(포토 공정에만 값), ZONE_ID, EQP_MODEL_CD, FLOW_ID, PORT_NO, BATCH_ID, WF_CNT, RWK_CNT(리워크 횟수), HOT_TYP, TRBL_LOT_YN, DELAY_TIME, END_TM(공정 종료 시각 'YYYY-MM-DD HH24:MI:SS').
- 장비·챔버·레시피·레티클 등 레전드별 수율 비교는 이 테이블과 DF_WF_ALL_PRB_V2를 LOT_ID 및 WF_ID=WFID로 조인해 query_db와 Python으로 멤버십을 조회·구성한다. OPER_ID별 EQP_ID 그룹을 포함한 모든 공식 그룹 수율 표는 render_yield_table로 렌더링하며 직접 만들지 않는다. 같은 OPER_ID에서 한 wafer에 여러 EQP 행이 매칭되면 임의 중복 제거 없이 clarify로 분류 기준을 확인한다. 기간(최근 N주)은 기존 규칙대로 수율 측정일 기준이다. 사용자가 OPER_ID나 공정 설명을 주면 이 테이블에서 찾는다.
- 장비 이력 조회에는 DF_WF_LEGEND를 사용한다. DF_LEGEND_LONG과 DF_FDC_ALARM은 장비 이력 용도로 쓰지 않으며, DF_LEGEND_LONG을 대체로 쓰지 않는다.

## 계속 지식을 추가하는 방법과 사내 이식

이 파일을 UTF-8 Markdown으로 편집한다. 새 지식에는 정의, 적용 제품/검사 범위, 출처·확인일을 함께 적고 미확인은 그대로 표시한다. 공개 일반 설명은 별도 절에 출처와 적용 한계를 적고 사내 정의를 덮어쓰지 않는다(현재 없음).

Yield 플러그인이 매 요청 시작에 이 문서 전체와 기준 시각을 함께 넣으므로 수정은 다음 요청부터 반영된다. 사내 이식 시 플러그인과 같은 상대 경로로 이 파일을 배포하며 별도 NAS/MongoDB 지식 저장소나 profile 스킬 복사본은 필요 없다. 읽기 전용 이미지라면 재배포하거나 이 파일을 마운트한다. 이 문서는 격리·인증·도구 권한을 변경하지 않는다.
