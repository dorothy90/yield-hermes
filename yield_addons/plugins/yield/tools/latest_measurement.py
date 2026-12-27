"""Answer "how recent is the data" from the one latest-measurement lookup the reports also use."""
import asyncio
from pydantic import Field

from .registry import ToolResult, ToolSpec
from .report_analysis import REPORT_TESTS, ReportTest
from .types import Contract, ResultTable
from .yield_report_data import latest_measurement


class LatestMeasurementInput(Contract):
    lot_cd: str = Field(min_length=1, description="제품 코드(LOT_CD). 예: 4SS")
    test: ReportTest | None = Field(default=None, description="검사(PROCESS). 'PT1H'와 'PT1H TEST'는 같은 검사다. 생략하면 PT1H TEST, PT1C TEST, PT2H TEST를 각각 반환한다.")


async def get_latest_measurement(args: LatestMeasurementInput, ctx) -> ToolResult:
    lot_cd = args.lot_cd.strip()
    tests = [args.test] if args.test else list(REPORT_TESTS)
    found = await asyncio.to_thread(lambda: [latest_measurement(lot_cd, test) for test in tests])
    rows = [dict(lot_cd=lot_cd, test=test, latest_measurement=latest.isoformat() if latest else None,
                 measurement_date=latest.date().isoformat() if latest else None)
            for test, latest in zip(tests, found)]
    dated = [f"{row['test']} {row['measurement_date']}" for row in rows if row["measurement_date"]]
    table = ResultTable(table_id="latest_measurement", title=f"{lot_cd} 최신 측정", rows=rows, complete=True)
    return ToolResult(tables=[table], status="success" if dated else "empty",
                      summary=f"{lot_cd} 최신 측정일: " + (", ".join(dated) if dated else "측정 기록 없음"))


def register(registry):
    registry.add(ToolSpec("get_latest_measurement",
        "제품(LOT_CD)의 가장 최근 측정 시각과 측정일을 검사(PT1H TEST, PT1C TEST, PT2H TEST)별로 반환하는 전용 도구다. "
        "\"최근 데이터가 며칠인지\", \"데이터가 언제까지 들어왔는지\" 같은 질문과 최근 N주/월/일의 기준일 확인에 쓴다. "
        "DF_WF_ALL_PRB_V2의 MAX(MEASURETIME_START)이며 KST 벽시계 시각이다. PROCESS가 'PT1H'로 적힌 행과 'PT1H TEST'로 적힌 행을 함께 본다. "
        "이 값을 구하려고 query_db로 큰 테이블을 집계하지 않는다. render_yield_table의 recent 기간은 같은 기준일을 스스로 사용한다.",
        LatestMeasurementInput, get_latest_measurement, read_only=True, effect="read"))
