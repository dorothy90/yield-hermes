"""Every start_time/end_time argument: an unreadable value is refused with the accepted format, before any query."""
import pytest

from test_run_tool import connections
from test_yield_plugin import call, registered

END = "2026-12-07T00:00:00"
CALLS = {
    "load_wafer_maps": dict(lot_ids=["LOTA"], oper="PT1H TEST"),
    "query_lot_history": dict(lot_ids=["LOTA"], categories=["fdc_alarm"]),
    "get_wads_reports": dict(lot_cd="4SS"),
}


# pydantic alone reads the last three as unix timestamps, i.e. a period in 1970.
@pytest.mark.parametrize("value", ["2026/12/06", "12월 6일", 20261206, "20261206", 20261206.0])
@pytest.mark.parametrize("tool", CALLS)
def test_invalid_time_is_refused_with_the_accepted_format(registered, workdir, connections, tool, value):
    out = call(registered, tool, **CALLS[tool], start_time=value, end_time=END)

    assert out["status"] == "error" and out["error_type"] == "ValidationError"
    error = out["error"]
    assert "start_time: " in error and repr(value) in error and "YYYY-MM-DDTHH:MM:SS" in error
    assert "end_time: " not in error and "errors.pydantic.dev" not in error
    assert "resend every other argument unchanged" in error
    assert connections == []


@pytest.mark.parametrize("value, kst", [
    ("2026-12-06", "2026-12-06T00:00:00"),
    ("2026-12-06T07:00:00", "2026-12-06T07:00:00"),
    ("2026-12-06 07:00:00", "2026-12-06T07:00:00"),
    ("2026-12-06T07:00:00+09:00", "2026-12-06T07:00:00"),
    ("2026-12-05T22:00:00Z", "2026-12-06T07:00:00"),
])
def test_accepted_forms_are_read_as_kst(registered, workdir, value, kst):
    out = call(registered, "load_wafer_maps", **CALLS["load_wafer_maps"], start_time=value, end_time=END)

    assert out["status"] == "empty", out
    assert out["scope"]["filters"]["start_time"] == kst


def test_the_resend_rule_survives_a_long_list_of_errors(registered, workdir):
    out = call(registered, "load_wafer_maps", **{f"unknown_{i}": "x" * 100 for i in range(30)})

    assert "unknown_0: " in out["error"] and len(out["error"]) <= 1000
    assert out["error"].endswith("Do not drop an argument to get past this error.")
