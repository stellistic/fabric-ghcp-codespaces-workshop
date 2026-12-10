import json
from types import SimpleNamespace

import pytest
from test_live import ITEM, OPERATION, TENANT, WORKSPACE, FakeCLI, auth, response

from workshop import live
from workshop import rehearsal as rehearsal_module
from workshop.config import Config, FabricConfig, SecurityConfig
from workshop.live import LiveError
from workshop.rehearsal import Rehearsal, date_fault, dax_months

CAPACITY = "77777777-7777-4777-8777-777777777777"


@pytest.fixture
def rehearsal(tmp_path):
    config = Config(1, "synthetic-core", 20261001,
                    FabricConfig(TENANT, WORKSPACE, "Workshop sandbox", None, None, True),
                    SecurityConfig("synthetic-only", True, True))
    return Rehearsal(config, "team01", CAPACITY, root=tmp_path, timeout=30)


@pytest.fixture
def cli(monkeypatch, tmp_path):
    fake = FakeCLI()
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(live.subprocess, "run", fake)
    monkeypatch.setattr(live.time, "sleep", lambda _: None)
    return fake


def ws_response(**changes):
    return response({"id": WORKSPACE, "displayName": "Workshop sandbox", "capacityId": CAPACITY} | changes)


def test_workspace_preflight_before_lakehouse_and_capacity_mismatch(rehearsal, cli):
    cli.replies = [auth(), ws_response()]
    assert rehearsal.run_action("workspace")["workspace"] == "Workshop sandbox"
    cli.replies = [auth(), ws_response(capacityId=ITEM)]
    with pytest.raises(LiveError, match="capacity"):
        rehearsal.run_action("lakehouse", approval=WORKSPACE)
    assert all("post" not in call for call in cli.calls)


def test_write_requires_exact_approval_before_any_subprocess(rehearsal, cli):
    with pytest.raises(LiveError, match="approval"):
        rehearsal.run_action("lakehouse", approval=ITEM)
    assert not cli.calls


def test_lakehouse_creation_records_operation_then_resumes_without_another_post(rehearsal, cli):
    def created():
        call = next(call for call in cli.calls if "-i" in call)
        payload = json.loads(call[call.index("-i") + 1])
        assert payload["creationPayload"] == {"enableSchemas": True}
        return response(payload | {"workspaceId": WORKSPACE, "id": ITEM, "type": "Lakehouse"})

    cli.replies = [
        auth(), ws_response(), response({"value": []}),
        response(status=202, headers={"x-ms-operation-id": OPERATION, "Retry-After": "0"}),
        response(status=429),
    ]
    with pytest.raises(LiveError, match="rate limit"):
        rehearsal.run_action("lakehouse", approval=WORKSPACE)
    cli.replies = [auth(), ws_response(), response({"status": "Succeeded"}), created, created]
    assert rehearsal.run_action("status")["lakehouse"]["item_id"] == ITEM
    assert sum("post" in call for call in cli.calls) == 1


def test_name_collision_is_not_adopted(rehearsal, cli):
    cli.replies = [auth(), ws_response(), response({"value": [{
        "id": ITEM, "workspaceId": WORKSPACE, "type": "Lakehouse", "displayName": "ghcp_team01_lakehouse",
    }]})]
    with pytest.raises(LiveError, match="collision"):
        rehearsal.run_action("lakehouse", approval=WORKSPACE)
    assert all("post" not in call for call in cli.calls)


def test_date_fault_changes_only_the_production_edge_and_preserves_input():
    relation = {
        "fromTable": "fact_production_run", "fromColumn": "DateKey",
        "toTable": "dim_date", "toColumn": "DateKey", "isActive": True,
    }
    model = {"model": {"relationships": [relation, relation | {"fromTable": "fact_customer_order"}]}}
    changed = date_fault(model)
    assert changed["model"]["relationships"] == [
        relation | {"isActive": False}, model["model"]["relationships"][1],
    ]
    assert model["model"]["relationships"][0]["isActive"]
    with pytest.raises(LiveError):
        date_fault(changed)


def test_dax_rows_preserve_engine_blank_and_reject_success_shaped_errors():
    row = {"dim_date[YearMonth]": None, "[Actual Units]": 1032704}
    assert dax_months({"results": [{"tables": [{"rows": [row]}]}]}) == [
        {"YearMonth": None, "Actual Units": 1032704},
    ]
    with pytest.raises(LiveError, match="DAX"):
        dax_months({"results": [{"tables": [{"rows": [row], "error": {"code": "Partial"}}]}]})


def test_restore_never_overwrites_unreviewed_definition_drift(rehearsal, monkeypatch):
    rehearsal._save("fault-update", {"scope": rehearsal.identity, "item_id": ITEM, "phase": "completed"})
    original = {"parts": [{"path": "definition.pbism", "payload": "original"}]}
    changed = {"parts": [{"path": "definition.pbism", "payload": "drift"}]}
    monkeypatch.setattr(rehearsal, "_update", lambda *args: pytest.fail("must not submit a model update"))
    with pytest.raises(LiveError, match="part drift"):
        rehearsal._restore(ITEM, changed, {"model": {}}, original, {"model": {}}, {"model": {}})


def test_refresh_ignores_unrelated_completed_requests(rehearsal, cli):
    rehearsal.deadline = live.time.monotonic() + 30
    cli.replies = [
        response(status=202, headers={"RequestId": OPERATION}),
        response({"value": [{"requestId": ITEM, "status": "Completed"}]}),
        response({"value": [{"requestId": OPERATION, "status": "Completed"}]}),
    ]
    rehearsal._refresh("model-refresh", ITEM)
    receipt = rehearsal._receipt("model-refresh")
    assert receipt["phase"] == "completed" and receipt["request_id"] == OPERATION
    assert sum("post" in call for call in cli.calls) == 1
    assert all("-A" in call and "powerbi" in call for call in cli.calls)
    target = f"groups/{WORKSPACE}/datasets/{ITEM}"
    assert [call[2] for call in cli.calls] == [
        f"{target}/refreshes", f"{target}/refreshes?$top=25", f"{target}/refreshes?$top=25",
    ]


def test_dax_uses_relative_model_route_in_powerbi_audience(rehearsal, cli):
    rehearsal.deadline = live.time.monotonic() + 30
    payload = {"results": [{"tables": [{"rows": [{"[Units]": 250509}]}]}]}
    cli.replies = [response(payload)]

    assert rehearsal._query(ITEM, 'EVALUATE ROW("Units", 250509)') == payload
    assert cli.calls[0][:8] == [
        "fab", "api", f"groups/{WORKSPACE}/datasets/{ITEM}/executeQueries",
        "-A", "powerbi", "-X", "post", "--show_headers",
    ]


def test_report_readback_verifies_the_authoritative_binding(rehearsal, cli):
    rehearsal.deadline = live.time.monotonic() + 30
    cli.replies = [response({"id": OPERATION, "datasetId": ITEM}), response({"id": OPERATION, "datasetId": WORKSPACE})]

    rehearsal._check_report_binding(OPERATION, ITEM)
    with pytest.raises(LiveError, match="report binding"):
        rehearsal._check_report_binding(OPERATION, ITEM)

    assert all(call[:8] == [
        "fab", "api", f"groups/{WORKSPACE}/reports/{OPERATION}", "-A", "powerbi", "-X", "get", "--show_headers",
    ] for call in cli.calls)


def test_onelake_put_binds_uuid_and_refuses_overwrite_or_redirect(rehearsal, monkeypatch):
    calls = []

    class Connection:
        def __init__(self, host, *, timeout):
            assert host == "onelake.blob.fabric.microsoft.com" and timeout > 0

        def request(self, method, path, *, body, headers):
            calls.append((method, path, headers["If-None-Match"], body))

        def getresponse(self):
            return SimpleNamespace(status=307)

        def close(self):
            pass

    monkeypatch.setattr(rehearsal_module.http.client, "HTTPSConnection", Connection)
    rehearsal.deadline = live.time.monotonic() + 30
    payload = b"fictional,record\r\n"
    with pytest.raises(LiveError, match="HTTP 307"):
        rehearsal._file_request("synthetic-test-token", ITEM, "plant/DimPlant.csv", "PUT", data=payload)
    assert calls == [("PUT", f"/{WORKSPACE}/{ITEM}/Files/landing/plant/DimPlant.csv", "*", payload)]
