"""Per-wafer maps of the 불량 웨이퍼 menu: what one wafer shows, and what stays visible without Oracle."""
import json
import sqlite3

import pytest

from conftest import plugin_module

TEST = "PT1H TEST"


@pytest.fixture
def maps(fake_db):
    return plugin_module("wafer_item_maps")


@pytest.fixture
def cache(tmp_path):
    return tmp_path / "cache"


@pytest.fixture
def oracle_down(monkeypatch):
    def down():
        raise RuntimeError("DPY-6005 cannot connect to secret-host:1521")
    return lambda: monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection", down)


def wafers(*pairs):
    return [dict(seq=i, lot_id=lot, wf_id=wf) for i, (lot, wf) in enumerate(pairs, 1)]


def load(maps, cache, *pairs, oper=TEST):
    states, source = maps.load_maps(wafers(*pairs), oper, cache)
    assert [(s["lot_id"], s["wf_id"]) for s in states] == list(pairs)
    return states, source["status"]


def insert_map(tmp_path, lot, wf, cells, *, end="2026-11-01 01:00:00", oper=TEST, lot_cd="4SS"):
    payload = cells if isinstance(cells, str) else json.dumps({"MAP": cells})
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("INSERT INTO DF_BIN_JSON VALUES (?, ?, ?, ?, ?, ?, ?)", (lot, wf, lot_cd, oper, end, end, payload))


def test_each_wafer_gets_its_grid_and_counts(maps, cache):
    (first, second), source = load(maps, cache, ("LOTA", 1), ("LOTA", 2))
    assert source == "ok" and first["status"] == second["status"] == "ready" and not first["stale"]
    assert first["map"]["grid"] == ["fpppp", "ppfpp", "ppppp", "ppppp", "ppppp"]
    assert [first["map"][k] for k in ("die_count", "pass_count", "fail_count")] == [25, 23, 2]
    assert second["map"]["grid"][4] == "ppppf" and second["map"]["fail_count"] == 1


def test_positions_without_a_die_stay_empty(maps, cache, tmp_path):
    insert_map(tmp_path, "LOTC", 1, ["3,7,?,?", "4,9,A,?"])
    (state,), _ = load(maps, cache, ("LOTC", 1))
    assert (state["map"]["min_row"], state["map"]["min_col"], state["map"]["grid"]) == (3, 7, ["p..", "..f"])


def test_top_fail_bins_are_raw_codes_without_the_name_table(maps, cache, tmp_path):
    codes = ["AB"] * 3 + ["CD"] * 2 + ["EF", "GH", "IJ", "KL"]
    insert_map(tmp_path, "LOTC", 1, [f"1,{i},{code[0]},{code[1]}" for i, code in enumerate(codes)])
    (state,), _ = load(maps, cache, ("LOTC", 1))
    assert [(b["name"], b["count"]) for b in state["map"]["top_fail_bins"]] == [
        ("AB", 3), ("CD", 2), ("EF", 1), ("GH", 1), ("IJ", 1)]


def test_top_fail_bins_take_names_only_where_the_table_has_them(maps, cache, tmp_path):
    with sqlite3.connect(tmp_path / "oracle.db") as db:
        db.execute("CREATE TABLE DF_BIN_SYMBOL_CD_REGEXP (fab, lot_cd, oper_desc, prmt_nm, prmt_seq, prb_prmt_sym_cd)")
        db.execute("INSERT INTO DF_BIN_SYMBOL_CD_REGEXP VALUES ('M14', '4SS', 'PT1H', 'EARLY(B)', 3, 'AB')")
    insert_map(tmp_path, "LOTC", 1, ["1,1,A,B"], lot_cd="5TT")
    (named, raw), _ = load(maps, cache, ("LOTA", 1), ("LOTC", 1))
    assert named["map"]["top_fail_bins"] == [{"name": "EARLY(B)", "count": 2}]
    assert raw["map"]["top_fail_bins"] == [{"name": "AB", "count": 1}]


def test_unmeasured_wafer_is_missing_beside_a_ready_one(maps, cache):
    (ready, missing), source = load(maps, cache, ("LOTA", 1), ("NOPE", 9))
    assert source == "ok" and ready["status"] == "ready"
    assert (missing["status"], missing["map"]) == ("missing", None)


def test_only_the_items_process_counts_unless_it_has_none(maps, cache, tmp_path):
    insert_map(tmp_path, "LOTA", 1, ["1,1,?,?"], end="2026-12-01 00:00:00", oper="OTHER")
    (scoped,), _ = load(maps, cache, ("LOTA", 1))
    (latest,), _ = load(maps, cache, ("LOTA", 1), oper=None)
    assert (scoped["map"]["oper"], scoped["map"]["die_count"]) == (TEST, 25)
    assert (latest["map"]["oper"], latest["map"]["die_count"]) == ("OTHER", 1)


def test_latest_measurement_is_shown_and_the_others_counted(maps, cache, tmp_path):
    insert_map(tmp_path, "LOTA", 1, ["1,1,?,?"], end="2026-12-01 00:00:00")
    insert_map(tmp_path, "LOTA", 1, ["1,1,A,A", "1,2,A,A"], end="2026-10-01 00:00:00")
    insert_map(tmp_path, "LOTA", 1, ["1,1,A,A", "1,2,A,A", "1,3,A,A"], end=None)
    (state,), _ = load(maps, cache, ("LOTA", 1))
    assert (state["map"]["die_count"], state["map"]["measurement_count"]) == (1, 4)
    assert state["map"]["end_tm"].startswith("2026-12-01")


def test_malformed_map_spoils_only_its_own_wafer(maps, cache, tmp_path):
    insert_map(tmp_path, "LOTC", 1, "not json")
    (bad, good), source = load(maps, cache, ("LOTC", 1), ("LOTA", 1))
    assert (bad["status"], good["status"], source) == ("unavailable", "ready", "ok")


def test_seen_wafers_survive_an_oracle_outage(maps, cache, oracle_down):
    seen, _ = load(maps, cache, ("LOTA", 1))
    oracle_down()
    assert load(maps, cache, ("LOTA", 1)) == (seen, "ok")
    (known, unknown), source = load(maps, cache, ("LOTA", 1), ("LOTA", 2))
    assert (known["status"], unknown["status"], source) == ("ready", "unavailable", "unavailable")


def test_outage_tells_no_connection_detail(maps, cache, oracle_down):
    oracle_down()
    states, source = maps.load_maps(wafers(("LOTA", 1), ("LOTA", 2)), TEST, cache)
    assert [s["status"] for s in states] == ["unavailable"] * 2
    assert source["status"] == "unavailable" and "secret-host" not in json.dumps([states, source])


def test_an_outage_is_not_remembered(maps, cache, monkeypatch):
    with monkeypatch.context() as outage:
        outage.setattr(plugin_module("oracle"), "get_oracle_connection", lambda: 1 / 0)
        assert load(maps, cache, ("LOTA", 1))[1] == "unavailable"
    (state,), source = load(maps, cache, ("LOTA", 1))
    assert (state["status"], source) == ("ready", "ok")


def test_expired_map_is_refreshed_or_shown_as_stale(maps, cache, monkeypatch, tmp_path):
    load(maps, cache, ("LOTA", 1), ("NOPE", 9))
    monkeypatch.setattr(maps, "READY_TTL_S", -1)
    monkeypatch.setattr(maps, "MISSING_TTL_S", -1)
    with monkeypatch.context() as outage:
        outage.setattr(plugin_module("oracle"), "get_oracle_connection", lambda: 1 / 0)
        (old, never), source = load(maps, cache, ("LOTA", 1), ("NOPE", 9))
        assert (old["status"], old["stale"], old["map"]["die_count"]) == ("ready", True, 25)
        assert (never["status"], source) == ("unavailable", "unavailable")
    insert_map(tmp_path, "LOTA", 1, ["1,1,?,?"], end="2026-12-01 00:00:00")
    assert load(maps, cache, ("LOTA", 1))[0][0]["map"]["die_count"] == 1
