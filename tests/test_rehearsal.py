import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_live import ITEM, OPERATION, TENANT, WORKSPACE, FakeCLI, auth, response

from workshop import live
from workshop import rehearsal as rehearsal_module
from workshop.assignment import Assignment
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


def test_assignment_requires_preflight_and_rejects_replaced_scope(rehearsal, cli):
    rehearsal.assignment = Assignment("a" * 40, "team01", CAPACITY, TENANT, WORKSPACE, "b" * 64)
    with pytest.raises(LiveError, match="read-only workspace preflight"):
        rehearsal.run_action("lakehouse", approval=WORKSPACE)
    assert not cli.calls
    cli.replies = [auth(), ws_response()]
    rehearsal.run_action("workspace")
    rehearsal.assignment = replace(rehearsal.assignment, run="other")
    with pytest.raises(LiveError, match="assignment changed"):
        rehearsal.run_action("lakehouse", approval=WORKSPACE)
    assert all("post" not in call for call in cli.calls)


def test_notebook_evidence_cannot_be_adopted_from_a_different_batch(rehearsal, monkeypatch):
    fixture = {
        "version": 1, "workspace_id": WORKSPACE, "lakehouse_id": ITEM, "batch_id": "other",
        "notebook": "03_silver_transform", "tables": {}, "checks": {},
    }
    monkeypatch.setattr(rehearsal, "_storage_token", lambda: "synthetic-token")
    monkeypatch.setattr(rehearsal, "_file_request", lambda *args, **kwargs: (200, json.dumps(fixture).encode()))

    with pytest.raises(LiveError, match="evidence scope"):
        rehearsal._notebook_evidence("silver", ITEM, "ghcp_team01_aaaaaaaaaaaa")


def test_notebook_evidence_not_found_does_not_count_as_verified(rehearsal, monkeypatch):
    monkeypatch.setattr(rehearsal, "_storage_token", lambda: "synthetic-token")
    monkeypatch.setattr(rehearsal, "_file_request", lambda *args, **kwargs: (404, b""))

    assert rehearsal._notebook_evidence("silver", ITEM, "ghcp_team01_aaaaaaaaaaaa") is None


def test_notebook_evidence_reports_actual_counts_and_rejects_mismatch(rehearsal, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.setattr(rehearsal, "root", root)
    expected = json.loads((root / "tools/expected_counts.json").read_text())["silver"]
    batch = "ghcp_team01_aaaaaaaaaaaa"
    fixture = {
        "version": 1, "workspace_id": WORKSPACE, "lakehouse_id": ITEM, "batch_id": batch,
        "notebook": "03_silver_transform",
        "tables": {f"silver.{k}": v for k, v in expected.items() if k not in rehearsal_module.DIMENSIONS},
        "checks": {"quarantined_rows": 26},
    }
    monkeypatch.setattr(rehearsal, "_storage_token", lambda: "synthetic-token")
    monkeypatch.setattr(rehearsal, "_file_request", lambda *args, **kwargs: (200, json.dumps(fixture).encode()))

    check = rehearsal._notebook_evidence("silver", ITEM, batch)
    assert check["quarantined_rows"] == 26 and check["tables"] == 10
    fixture["checks"]["quarantined_rows"] = 25
    with pytest.raises(LiveError, match="synthetic contract"):
        rehearsal._notebook_evidence("silver", ITEM, batch)


def test_status_preserves_uncertain_intent_and_recommends_reconciliation(rehearsal, monkeypatch):
    rehearsal.assignment = Assignment("a" * 40, "team01", CAPACITY, TENANT, WORKSPACE, "b" * 64)
    monkeypatch.setattr(rehearsal, "_recover_create", lambda *args: pytest.fail("status must not recover writes"))
    rehearsal._save("report", {"scope": rehearsal.identity, "phase": "submitting"})

    result = rehearsal._status()
    assert result["open_intents"] == {"report": "submitting"}
    assert "before any write" in result["next"]


def test_existing_report_verification_never_republishes(rehearsal, monkeypatch):
    payload = {"definition": {"parts": []}}
    monkeypatch.setattr(rehearsal_module, "load_scaffold", lambda path: {})
    monkeypatch.setattr(rehearsal_module, "build_report", lambda *args: payload.copy())
    monkeypatch.setattr(rehearsal_module, "verify_report_definition", lambda *args: None)
    monkeypatch.setattr(rehearsal, "_model", lambda item: ({}, {}))
    monkeypatch.setattr(rehearsal, "_healthy", lambda model: None)
    monkeypatch.setattr(rehearsal, "_monthly", lambda *args: None)
    monkeypatch.setattr(rehearsal, "_definition", lambda *args: payload["definition"])
    monkeypatch.setattr(rehearsal, "_check_report_binding", lambda *args: None)
    monkeypatch.setattr(rehearsal, "_recover_create", lambda *args: {"item_id": OPERATION})
    monkeypatch.setattr(rehearsal, "_create", lambda *args: pytest.fail("read-only verification must not publish"))
    rehearsal._save("restored-dax", {"scope": rehearsal.identity, "item_id": ITEM})
    rehearsal._report(ITEM, None, apply=False)
    named = payload | {"displayName": rehearsal._name("report"), "description": rehearsal._description_for("report")}
    rehearsal._save("report", {"scope": rehearsal.identity, "payload_sha256": live._digest(named)})

    result = rehearsal._report(ITEM, None, apply=True, verify_only=True)
    assert result["definition"] == "Verified"
    assert result["report_url"].endswith(OPERATION)
    assert rehearsal._receipt("report-verified")["item_id"] == OPERATION


def test_model_cannot_start_from_job_status_without_data_evidence(rehearsal, monkeypatch):
    rehearsal.assignment = Assignment("a" * 40, "team01", CAPACITY, TENANT, WORKSPACE, "b" * 64)
    stages = {name: {"status": "Completed"} for name in live.NOTEBOOKS}
    monkeypatch.setattr(rehearsal, "_receipt", lambda name: {"stages": stages})
    monkeypatch.setattr(rehearsal, "_create", lambda *args: pytest.fail("must not create a model"))
    with pytest.raises(LiveError, match="verify all four"):
        rehearsal._run_locked("model", WORKSPACE, None, None)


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
