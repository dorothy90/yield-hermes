"""Saved wafer items: what the model registers, what the Y-Agent card reads, and the maps it brings back per employee."""
import json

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
