"""Every load_wafer_maps path states the period, test, product and selection it applied, in one line."""
import pytest

from test_cummap_matrix import maps_db
from test_yield_plugin import call, registered

PERIOD = dict(start_time="2026-11-01T00:00:00", end_time="2026-11-03T00:00:00")
PERIOD_TEXT = "기간: DF_BIN_JSON.END_TM [2026-11-01T00:00:00, 2026-11-03T00:00:00) KST. "
ROWS = {"source": "legend", "field": "EQP_ID", "operation": "etch step"}
PATHS = {
    "raw by lot_ids": (dict(lot_ids=["LOTA"]), "lot_ids 1 LOT"),
    "raw by wafer_groups": (dict(wafer_groups=[{"label": "g", "lot_id": "LOTA", "wf_ids": [1, 2]}]),
                            "요청 LOT/wafer 2개"),
    "aggregate by one axis": (dict(lot_ids=["LOTA"], aggregate={"matrix": {"rows": ROWS}}), "lot_ids 1 LOT"),
    "two-axis matrix": (dict(lot_ids=["LOTA"], aggregate={"matrix": {
        "rows": ROWS, "columns": {**ROWS, "field": "EQP_CH"}}}), "lot_ids 1 LOT"),
}


@pytest.mark.parametrize("path", PATHS)
def test_summary_starts_with_the_applied_conditions(registered, maps_db, path):
    selector, selection = PATHS[path]
    out = call(registered, "load_wafer_maps", oper="PT1H TEST", lot_cd="4SS", **PERIOD, **selector)
    assert out["status"] == "success", out
    conditions = out["scope"]["applied_conditions"]
    assert conditions.startswith(PERIOD_TEXT + "검사: PT1H TEST. 제품: 4SS. 선택: " + selection)
    assert out["summary"].startswith(conditions)

    out = call(registered, "load_wafer_maps", oper="PT1H TEST", **selector)
    assert out["status"] == "success", out
    conditions = out["scope"]["applied_conditions"]
    assert "기간 제한 없음" in conditions and "제품: 지정 안 함" in conditions
    assert out["summary"].startswith(conditions)


def test_an_empty_lot_selection_states_the_conditions_too(registered, workdir):
    history = call(registered, "query_lot_history", categories=["qtime_over"], **PERIOD)  # no such event
    out = call(registered, "load_wafer_maps", lot_result_id=history["result_id"], oper="PT1H TEST", lot_cd="4SS",
               **PERIOD)

    assert out["status"] == "empty", out
    conditions = out["scope"]["applied_conditions"]
    assert conditions == PERIOD_TEXT + "검사: PT1H TEST. 제품: 4SS. 선택: LOT 이력 결과의 0 LOT (LOT 단위)."
    assert out["summary"].startswith(conditions)
