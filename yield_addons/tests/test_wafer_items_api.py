"""The 불량 웨이퍼 menu's routes, over items registered with the real chat tools in two employees' homes."""
import json
import sqlite3
import threading
import time

import pytest

from conftest import plugin_module
from test_plugin_api import A, B, client, employees  # client and employees are fixtures

ITEMS = "/api/plugins/yield/wafer-items"
TEST = "PT1H TEST"


@pytest.fixture
def screen(client, employees, fake_db):
    employees.act_as(A)
    return client


def register(title, *wafers, lot="LOTA", oper=TEST):
    result = json.loads(plugin_module("wafer_items").handle("kanban_create", dict(
        title=title, oper=oper, wafer_groups=[{"lot_id": lot, "wf_ids": list(wafers)}])))
    assert result["status"] == "success", result
    return result["task_id"]


def listed(client):
    response = client.get(ITEMS)
    assert response.status_code == 200 and response.headers["cache-control"] == "private, no-store"
    return response.json()["items"]


def test_employee_without_items_gets_an_empty_list_and_no_file(screen, employees):
    assert listed(screen) == []
    assert not (employees.home(A) / "yield").exists()


def test_registered_items_list_their_wafers_newest_first(screen):
    register("엣지 링", 1, 2)
    register("스팟", 1, lot="LOTB", oper=None)
    register("엣지 링", 3)
    edge, spot = listed(screen)
    assert (edge["title"], edge["oper"], spot["title"], spot["oper"]) == ("엣지 링", TEST, "스팟", None)
    assert [(w["lot_id"], w["wf_id"], w["order"]) for w in edge["wafers"]] == [("LOTA", 3, 3), ("LOTA", 2, 2), ("LOTA", 1, 1)]
    assert edge["last_registered_at"] == edge["wafers"][0]["registered_at"] is not None


def test_rename(screen):
    spot, _ = register("스팟", 1), register("엣지 링", 1)
    renamed = screen.patch(f"{ITEMS}/{spot}", json={"title": "중앙 스팟"})
    assert renamed.status_code == 200 and renamed.json()["title"] == "중앙 스팟"
    taken = screen.patch(f"{ITEMS}/{spot}", json={"title": " 엣지 링 "})
    assert (taken.status_code, taken.json()["detail"]) == (409, "같은 이름의 불량 항목이 이미 있습니다.")
    for title in (" ", "가" * 101):
        assert screen.patch(f"{ITEMS}/{spot}", json={"title": title}).status_code == 422
    assert screen.patch(f"{ITEMS}/t_none", json={"title": "x"}).status_code == 404
    assert {i["title"] for i in listed(screen)} == {"중앙 스팟", "엣지 링"}


def test_delete_item(screen):
    spot, _ = register("스팟", 1), register("엣지 링", 1)
    assert screen.delete(f"{ITEMS}/{spot}").status_code == 200
    assert [i["title"] for i in listed(screen)] == ["엣지 링"]
    assert screen.delete(f"{ITEMS}/{spot}").status_code == 404


def test_unregister_wafers_until_the_item_is_gone(screen):
    spot = register("스팟", 1, 2)
    newest, oldest = listed(screen)[0]["wafers"]
    left = screen.delete(f"{ITEMS}/{spot}/wafers/{newest['seq']}").json()["item"]
    assert left["wafers"] == [oldest]
    assert screen.delete(f"{ITEMS}/{spot}/wafers/{newest['seq']}").status_code == 404
    assert screen.delete(f"{ITEMS}/{spot}/wafers/{oldest['seq']}").json() == {"item": None}
    assert listed(screen) == []


def test_another_employees_item_does_not_exist(screen, employees):
    spot = register("스팟", 1)
    seq = listed(screen)[0]["wafers"][0]["seq"]
    employees.act_as(B)
    register("엣지 링", 1)
    assert [i["title"] for i in listed(screen)] == ["엣지 링"]
    foreign = [screen.patch(f"{ITEMS}/{spot}", json={"title": "x"}), screen.delete(f"{ITEMS}/{spot}"),
               screen.delete(f"{ITEMS}/{spot}/wafers/{seq}"), screen.get(f"{ITEMS}/{spot}/maps")]
    assert [r.status_code for r in foreign] == [404] * 4
    employees.act_as(A)
    assert [i["title"] for i in listed(screen)] == ["스팟"]


def test_unreadable_store_is_503(screen, employees):
    path = employees.home(A) / "yield" / "wafer_items.db"
    path.parent.mkdir()
    path.write_text("not a database, only text long enough to be read as a header" * 4)
    assert screen.get(ITEMS).status_code == 503


def test_maps_page_newest_first(screen):
    spot = register("스팟", 1, 2)
    body = screen.get(f"{ITEMS}/{spot}/maps", params={"limit": 1}).json()
    assert (body["item_id"], body["total"], body["offset"], body["source"]["status"]) == (spot, 2, 0, "ok")
    assert [(w["wf_id"], w["status"], w["map"]["fail_count"]) for w in body["wafers"]] == [(2, "ready", 1)]
    older = screen.get(f"{ITEMS}/{spot}/maps", params={"limit": 1, "offset": 1}).json()["wafers"]
    assert [(w["wf_id"], w["map"]["fail_count"]) for w in older] == [(1, 2)]
    assert screen.get(f"{ITEMS}/{spot}/maps", params={"limit": 61}).status_code == 422


def test_list_and_changes_work_while_oracle_is_down(screen, monkeypatch):
    def down():
        raise sqlite3.OperationalError("DPY-6005 secret-host:1521")
    monkeypatch.setattr(plugin_module("oracle"), "get_oracle_connection", down)
    spot = register("스팟", 1)
    response = screen.get(f"{ITEMS}/{spot}/maps")
    assert response.status_code == 200 and "secret-host" not in response.text
    assert response.json()["source"]["status"] == "unavailable"
    assert [w["status"] for w in response.json()["wafers"]] == ["unavailable"]
    assert screen.patch(f"{ITEMS}/{spot}", json={"title": "중앙 스팟"}).status_code == 200
    assert screen.delete(f"{ITEMS}/{spot}").status_code == 200


def test_slow_oracle_answers_in_time_and_the_retry_gets_the_maps(screen, monkeypatch):
    oracle, release = plugin_module("oracle"), threading.Event()
    connect = oracle.get_oracle_connection

    def slow():
        release.wait(10)
        return connect()
    monkeypatch.setattr(oracle, "get_oracle_connection", slow)
    maps = plugin_module("wafer_item_maps")
    spot = register("스팟", 1)
    with monkeypatch.context() as short:
        short.setattr(maps, "REQUEST_TIMEOUT_S", 0.05)
        body = screen.get(f"{ITEMS}/{spot}/maps").json()
    assert (body["source"]["status"], body["wafers"][0]["status"]) == ("timeout", "unavailable")
    release.set()
    deadline = time.monotonic() + 10
    while not list(maps.cache_dir().glob("*.json")) and time.monotonic() < deadline:
        time.sleep(0.02)
    monkeypatch.setattr(oracle, "get_oracle_connection", lambda: 1 / 0)  # only the first request's work can answer now
    body = screen.get(f"{ITEMS}/{spot}/maps").json()
    assert (body["source"]["status"], body["wafers"][0]["status"]) == ("ok", "ready")
