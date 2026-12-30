"""Saved wafer items: what the model registers, what the Y-Agent card reads, and the maps it brings back per employee."""
import json
import sqlite3
from datetime import datetime, timedelta

import pytest

from conftest import load_plugin, plugin_module
from test_yield_plugin import RecordingContext, call, registered

A, B = "E2001", "E2002"


@pytest.fixture
def employee(tmp_path, monkeypatch, workdir):
    def act_as(number):
        monkeypatch.setenv("HERMES_HOME", str(tmp_path / number / ".hermes"))
    act_as(A)
    return act_as


def item_call(ctx, name, **args):
    return json.loads(ctx.tools[name]["handler"](args, task_id=None, session_id="s1"))


def card(result):
    """The checks wafer-item-card.tsx savedItem() makes before it draws a card."""
    item = result["wafer_item"]
    assert result["status"] == "success"
    assert isinstance(item["id"], str) and isinstance(item["title"], str)
    assert item["wafer_count"] == sum(len(g["wf_ids"]) for g in item["wafer_groups"])
    return {g["lot_id"]: g["wf_ids"] for g in item["wafer_groups"]}, {g["lot_id"]: g["wf_ids"] for g in item["added_wafer_groups"]}


def test_register_then_add_gives_the_screen_card(registered, employee):
    first = item_call(registered, "kanban_create", title="불량", oper="PT1H TEST",
                      wafer_groups=[{"lot_id": "LOTA", "wf_ids": [1, 2]}])
    assert card(first) == ({"LOTA": [1, 2]}, {"LOTA": [1, 2]})
    more = item_call(registered, "kanban_comment", task_id=first["task_id"],
                     wafer_groups=[{"lot_id": "LOTA", "wf_ids": [2]}, {"lot_id": "LOTB", "wf_ids": [1]}])
    assert card(more) == ({"LOTA": [1, 2], "LOTB": [1]}, {"LOTB": [1]})
    again = item_call(registered, "kanban_create", title=" 불량 ", wafer_groups=[{"lot_id": "LOTB", "wf_ids": [1]}])
    assert again["task_id"] == first["task_id"] and card(again)[1] == {}


def test_title_keeps_one_test_scope(registered, employee):
    item_call(registered, "kanban_create", title="불량", oper="PT1H TEST", wafer_groups=[{"lot_id": "LOTA", "wf_ids": [1]}])
    clash = item_call(registered, "kanban_create", title="불량", oper="OTHER", wafer_groups=[{"lot_id": "LOTA", "wf_ids": [2]}])
    assert clash["status"] == "error" and "PT1H TEST" in clash["error"]


def test_items_are_per_employee(registered, employee):
    saved = item_call(registered, "kanban_create", title="불량", wafer_groups=[{"lot_id": "LOTA", "wf_ids": [1]}])
    assert [i["id"] for i in item_call(registered, "kanban_list")["items"]] == [saved["task_id"]]
    employee(B)
    assert item_call(registered, "kanban_list")["items"] == []
    assert item_call(registered, "kanban_comment", task_id=saved["task_id"],
                     wafer_groups=[{"lot_id": "LOTA", "wf_ids": [2]}])["status"] == "error"
    assert call(registered, "load_wafer_maps", wafer_item_id=saved["task_id"])["status"] == "error"


def test_saved_item_brings_back_its_maps(registered, employee):
    saved = item_call(registered, "kanban_create", title="불량", oper="PT1H TEST",
                      wafer_groups=[{"lot_id": "LOTA", "wf_ids": [1, 2]}])
    found = item_call(registered, "kanban_list", title="불량")["items"][0]
    result = call(registered, "load_wafer_maps", session_id="other-chat", wafer_item_id=found["id"])
    assert result["status"] == "success", result
    assert result["scope"]["wafer_item_id"] == saved["task_id"]
    assert result["scope"]["filters"]["oper"] == "PT1H TEST"
    assert any(ref.endswith(".png") for ref in json.dumps(result["artifact_refs"]).split('"'))


def test_wafer_item_id_is_the_whole_selection(registered, employee):
    result = call(registered, "load_wafer_maps", wafer_item_id="t_x", lot_ids=["LOTA"])
    assert result["status"] == "error" and "wafer_item_id" in result["error"]


def test_without_override_consent_the_plugin_still_loads(fake_db):
    class NoConsent(RecordingContext):
        def has_capability(self, capability):
            return False
    ctx = NoConsent()
    load_plugin().register(ctx)
    assert "load_wafer_maps" in ctx.tools and "kanban_create" not in ctx.tools


def test_saved_item_takes_recent_weeks_without_repeating_its_scope(fake_db):
    maps = plugin_module("tools.load_wafer_maps")
    assert maps.LoadWaferMapsInput(wafer_item_id="t_1", recent_weeks=2).recent_weeks == 2


def test_saved_item_maps_are_titled_by_item_and_test(registered, employee):
    for title, wafers in (("엣지 링", [1]), ("스팟", [2])):
        item_call(registered, "kanban_create", title=title, oper="PT1H TEST",
                  wafer_groups=[{"lot_id": "LOTA", "wf_ids": wafers}])
    items = {i["title"]: i["id"] for i in item_call(registered, "kanban_list")["items"]}
    titles = [[ref["title"] for ref in call(registered, "load_wafer_maps", wafer_item_id=items[name])["artifact_refs"]
               if ref["mime"] == "image/png"] for name in ("엣지 링", "스팟")]
    assert titles == [["엣지 링 · PT1H · LOTA wafer bin maps (red = fail)"],
                      ["스팟 · PT1H · LOTA wafer bin maps (red = fail)"]]


# --- the 불량 웨이퍼 menu's side of the store ----------------------------------------------------------------

@pytest.fixture
def store(registered, employee):
    return plugin_module("wafer_items")


def register_wafers(ctx, title, *wafers, lot="LOTA", oper=None):
    saved = item_call(ctx, "kanban_create", title=title, **({"oper": oper} if oper else {}),
                      wafer_groups=[{"lot_id": lot, "wf_ids": list(wafers)}])
    assert saved["status"] == "success", saved
    return saved["task_id"]


def names(ctx):
    return {i["title"]: i["wafer_count"] for i in item_call(ctx, "kanban_list")["items"]}


def test_store_from_before_registration_times_keeps_its_wafers(registered, store):
    path = store.store_path()
    path.parent.mkdir(parents=True)
    with sqlite3.connect(path) as db:
        db.executescript(
            "CREATE TABLE items (id TEXT PRIMARY KEY, title TEXT NOT NULL, title_key TEXT UNIQUE NOT NULL, oper TEXT);"
            "CREATE TABLE members (item_id TEXT NOT NULL, lot_id TEXT NOT NULL, wf_id INTEGER NOT NULL,"
            " seq INTEGER PRIMARY KEY AUTOINCREMENT, UNIQUE (item_id, lot_id, wf_id));"
            "INSERT INTO items VALUES ('t_old', '스팟', '스팟', NULL);"
            "INSERT INTO members (item_id, lot_id, wf_id) VALUES ('t_old', 'LOTA', 1), ('t_old', 'LOTA', 2);")
    for _ in range(2):  # opening it again changes nothing
        old, = store.list_items()
        assert [(w["wf_id"], w["order"], w["registered_at"]) for w in old["wafers"]] == [(2, 2, None), (1, 1, None)]
        assert old["last_registered_at"] is None
    item_call(registered, "kanban_comment", task_id="t_old", wafer_groups=[{"lot_id": "LOTB", "wf_ids": [1]}])
    item, = store.list_items()
    newest = item["wafers"][0]
    assert (newest["lot_id"], newest["order"]) == ("LOTB", 3)
    assert datetime.fromisoformat(newest["registered_at"]).utcoffset() == timedelta(0)
    assert item["last_registered_at"] == newest["registered_at"]


def test_tool_results_keep_their_keys(registered, store):
    created = item_call(registered, "kanban_create", title="스팟", wafer_groups=[{"lot_id": "LOTA", "wf_ids": [1]}])
    added = item_call(registered, "kanban_comment", task_id=created["task_id"],
                      wafer_groups=[{"lot_id": "LOTA", "wf_ids": [2]}])
    keys = {"id", "title", "oper", "wafer_count", "wafer_groups"}
    for result in (created, added):
        assert result.keys() == {"status", "task_id", "wafer_item"}
        assert result["wafer_item"].keys() == keys | {"added_wafer_groups"}
    assert item_call(registered, "kanban_list")["items"][0].keys() == keys


def test_the_item_that_got_a_wafer_last_comes_first(registered, store):
    older = register_wafers(registered, "엣지 링", 1)
    register_wafers(registered, "스팟", 1)
    assert [i["title"] for i in store.list_items()] == ["스팟", "엣지 링"]
    item_call(registered, "kanban_comment", task_id=older, wafer_groups=[{"lot_id": "LOTB", "wf_ids": [1]}])
    assert [i["title"] for i in store.list_items()] == ["엣지 링", "스팟"]


def test_registering_again_keeps_the_first_registration(registered, store):
    item_id = register_wafers(registered, "스팟", 1, 2)
    before = store.saved_item(item_id)
    register_wafers(registered, "스팟", 1)
    assert store.saved_item(item_id) == before


def test_rename_keeps_the_item_and_moves_its_name(registered, store):
    item_id = register_wafers(registered, "스팟", 1, 2, oper="PT1H TEST")
    before = store.saved_item(item_id)
    assert store.rename_item(item_id, "  중앙 스팟 ") == {**before, "title": "중앙 스팟"}
    assert [i["id"] for i in item_call(registered, "kanban_list", title="중앙 스팟")["items"]] == [item_id]
    assert item_call(registered, "kanban_list", title="스팟")["items"] == []


def test_rename_refuses_another_items_title_but_not_its_own(registered, store):
    register_wafers(registered, "Edge Ring", 1)
    spot = register_wafers(registered, "Spot", 1)
    with pytest.raises(store.TitleTaken):
        store.rename_item(spot, " edge ring ")
    assert names(registered) == {"Edge Ring": 1, "Spot": 1}
    assert store.rename_item(spot, "SPOT")["title"] == "SPOT"


@pytest.mark.parametrize("title", ["  ", "가" * 101])
def test_rename_refuses_a_title_the_tools_would_refuse(registered, store, title):
    item_id = register_wafers(registered, "스팟", 1)
    with pytest.raises(ValueError):
        store.rename_item(item_id, title)
    assert names(registered) == {"스팟": 1}


def test_unregistered_wafer_leaves_only_its_item(registered, store):
    item_id = register_wafers(registered, "스팟", 1, 2, 3)
    register_wafers(registered, "엣지 링", 2)
    middle = store.saved_item(item_id)["wafers"][1]
    left = store.remove_member(item_id, middle["seq"])
    assert [(w["wf_id"], w["order"]) for w in left["wafers"]] == [(3, 2), (1, 1)]
    assert names(registered) == {"스팟": 2, "엣지 링": 1}
    with pytest.raises(LookupError):
        store.remove_member(item_id, middle["seq"])


def test_last_wafer_takes_its_item_along(registered, store):
    item_id = register_wafers(registered, "스팟", 1)
    register_wafers(registered, "엣지 링", 2)
    assert store.remove_member(item_id, store.saved_item(item_id)["wafers"][0]["seq"]) is None
    assert names(registered) == {"엣지 링": 1}
    assert call(registered, "load_wafer_maps", wafer_item_id=item_id)["status"] == "error"


def test_deleted_item_is_gone_for_the_tools(registered, store):
    item_id = register_wafers(registered, "스팟", 1, 2)
    register_wafers(registered, "엣지 링", 2)
    store.delete_item(item_id)
    assert names(registered) == {"엣지 링": 1}
    assert item_call(registered, "kanban_comment", task_id=item_id,
                     wafer_groups=[{"lot_id": "LOTA", "wf_ids": [3]}])["status"] == "error"
    with pytest.raises(LookupError):
        store.delete_item(item_id)
    assert register_wafers(registered, "스팟", 9) != item_id  # the name is free again, without the old wafers
    assert names(registered) == {"엣지 링": 1, "스팟": 1}
