"""Bounded live actions for one isolated synthetic Codespaces rehearsal."""

import argparse
import base64
import copy
import hashlib
import http.client
import json
import math
import re
import subprocess
import sys
import time
from dataclasses import replace
from email.utils import formatdate
from pathlib import Path

from workshop.config import Config, load_config
from workshop.live import MAX_BYTES, NOTEBOOKS, ROOT, LiveAdapter, LiveError, _digest, _encoded, _object, _uuid
from workshop.report_definition import build_report, load_scaffold, verify_report_definition
from workshop.reporting import DATE_EDGE, compare_months, source_months

ITEMS = {
    "lakehouse": ("Lakehouse", "lakehouses"),
    "model": ("SemanticModel", "semanticModels"),
    "report": ("Report", "reports"),
}
WRITES = ("lakehouse", "stage", "notebooks", "model", "configure", "fault", "restore", "publish")
READS = ("workspace", "status", "plan-model", "verify", "plan-fault", "plan-report")
MODEL_KEYS = ("fromTable", "fromColumn", "toTable", "toColumn")
TOTAL = 1032704
PLANT = 250509
FILE_LIMIT = 1024 * 1024


def _one(value: object) -> dict:
    if not isinstance(value, list) or len(value) != 1:
        raise LiveError("expected exactly one result")
    return _object(value[0])


def _rows(body: dict) -> list[dict]:
    try:
        result = _one(body.get("results"))
        table = _one(result.get("tables"))
        if any("error" in value for value in (body, result, table)) or not isinstance(table.get("rows"), list):
            raise LiveError("incomplete query response")
        return [_object(row) for row in table["rows"]]
    except LiveError:
        raise LiveError("Power BI DAX returned an error or an unsupported result shape") from None


def dax_months(body: dict) -> list[dict]:
    result = []
    for row in _rows(body):
        if set(row) != {"dim_date[YearMonth]", "[Actual Units]"}:
            raise LiveError("Power BI DAX returned unexpected month columns")
        result.append({"YearMonth": row["dim_date[YearMonth]"], "Actual Units": row["[Actual Units]"]})
    return result


def _edge(relation: dict) -> tuple:
    return tuple(relation.get(key) for key in MODEL_KEYS)


def date_fault(database: dict) -> dict:
    output = copy.deepcopy(database)
    relationships = _object(output.get("model")).get("relationships")
    if not isinstance(relationships, list):
        raise LiveError("expected model relationships")
    matches = [_object(relation) for relation in relationships if _edge(_object(relation)) == DATE_EDGE]
    if len(matches) != 1 or matches[0].get("isActive", True) is not True:
        raise LiveError("expected exactly one active production Date relationship")
    matches[0]["isActive"] = False
    return output


def _model_contract(database: dict, contract: dict, source: str) -> dict:
    revised = copy.deepcopy(database)
    model = _object(revised.get("model"))
    tables = {_object(t)["name"]: t for t in model["tables"]}
    if len(model["tables"]) != len(tables) or set(tables) != set(contract["tables"]):
        raise LiveError("model does not contain exactly the audited core tables")
    expr = _one(model.get("expressions"))
    expression = expr.get("expression")
    if isinstance(expression, list):
        expression = "\n".join(expression)
    expected = f'AzureStorage.DataLake("{source}",[HierarchicalNavigation=true])'
    if (expr.get("kind") != "m" or not isinstance(expression, str)
            or re.sub(r"\s+", "", expression) != f"letSource={expected}inSource"):
        raise LiveError("model data source is not the exact run-owned OneLake item")
    for name, table in tables.items():
        partition = _one(table.get("partitions"))
        if (partition.get("mode") != "directLake" or partition.get("source") != {
            "type": "entity", "entityName": name, "schemaName": "gold", "expressionSource": expr.get("name"),
        }):
            raise LiveError("model partition is not bound to the run-owned Direct Lake Gold table")
    relationships = model.setdefault("relationships", [])
    keyed = {_edge(relation): relation for relation in relationships}
    desired = {
        tuple(rule[key] for key in ("from_table", "from_column", "to_table", "to_column"))
        for rule in contract["relationships"]
    }
    if len(relationships) != len(keyed) or keyed.keys() - desired:
        raise LiveError("model has a duplicate or out-of-contract relationship")
    for edge in sorted(desired):
        left, left_key, right, right_key = edge
        if not all(key in {column["name"] for column in tables[table]["columns"]}
                   for table, key in ((left, left_key), (right, right_key))):
            raise LiveError("missing relationship column")
        if edge not in keyed:
            keyed[edge] = {"name": "ghcp_" + "_".join(edge)} | dict(zip(MODEL_KEYS, edge, strict=True))
            relationships.append(keyed[edge])
        keyed[edge].update({"isActive": True, "crossFilteringBehavior": "oneDirection",
                           "fromCardinality": "many", "toCardinality": "one"})
    for table_name, table in tables.items():
        wanted = {m["name"]: m for m in contract["measures"] if m["table"] == table_name}
        measures = table.get("measures", [])
        existing = {m["name"]: m for m in measures}
        if len(existing) != len(measures) or existing.keys() - wanted.keys():
            raise LiveError("model has a duplicate or out-of-contract measure")
        for name, measure in wanted.items():
            measure_entry = existing.get(name)
            if measure_entry is None:
                measure_entry = {"name": name}
                table.setdefault("measures", []).append(measure_entry)
            measure_entry.update({"expression": measure["dax"], "formatString": measure["format"]})
    return revised


def _normalize(database: dict) -> dict:
    normalized = copy.deepcopy(database)
    for relation in normalized["model"].get("relationships", []):
        relation.setdefault("isActive", True)
        relation.setdefault("crossFilteringBehavior", "oneDirection")
        relation.setdefault("fromCardinality", "many")
        relation.setdefault("toCardinality", "one")
    return normalized


class Rehearsal(LiveAdapter):
    def __init__(self, config: Config, run: str, capacity: str, *, root: Path = ROOT, timeout: int = 600):
        super().__init__(config, root=root, timeout=timeout)
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,19}", run):
            raise LiveError("use a short lowercase synthetic run slug")
        if config.fabric.lakehouse_id is not None or config.fabric.model_id is not None:
            raise LiveError("leave Lakehouse and model IDs null; this runner manages only its own artifacts")
        self.run = run
        self.capacity = _uuid(capacity)
        self.identity = {
            "tenant": _uuid(config.fabric.tenant_id), "workspace": _uuid(self.workspace),
            "capacity": self.capacity, "run": run,
        }
        self.folder = f".state/rehearsal/{self.workspace}/{run}"

    def _file(self, name: str) -> Path:
        return self._path(f"{self.folder}/{name}.json")

    def _read(self, name: str) -> dict:
        path = self._file(name)
        if not path.exists():
            return {}
        if path.stat().st_size > MAX_BYTES:
            raise LiveError("local rehearsal receipt exceeds the size bound")
        return _object(json.loads(path.read_text(encoding="utf-8")))

    def _save(self, name: str, value: dict) -> None:
        self._write(self._file(name), value)

    def _name(self, kind: str) -> str:
        return f"ghcp_{self.run}_{kind}"

    def _item(self, kind: str, body: dict, expected_id: str | None = None) -> str:
        item_id = _uuid(body.get("id"))
        if (expected_id is not None and item_id != expected_id
                or body.get("type") != ITEMS[kind][0] or body.get("workspaceId") != self.workspace
                or body.get("displayName") != self._name(kind)
                or body.get("description") != self._description_for(kind)):
            raise LiveError(f"run-owned {kind} metadata mismatch")
        return item_id

    def _description_for(self, kind: str) -> str:
        return f"GitHub Copilot synthetic workshop {kind}; run={self.run}; scope={_digest(self.identity)}"

    def _receipt(self, key: str) -> dict:
        receipt = self._read(key)
        if receipt and receipt.get("scope") != self.identity:
            raise LiveError("rehearsal receipt belongs to a different scope")
        return receipt

    def _recover_create(self, kind: str, state: dict) -> dict:
        if state.get("phase") == "accepted":
            body = self._wait_operation(_uuid(state.get("operation_id")), self._resume_headers(state))
            state |= {"item_id": self._item(kind, body), "phase": "created"}
            self._save(kind, state)
        if state.get("phase") != "created":
            raise LiveError(f"{kind} create outcome unresolved; reconcile its exact receipt before any retry")
        item_id = _uuid(state.get("item_id"))
        self._item(kind, self._ok(self._api(f"{self.base}/items/{item_id}")), item_id)
        return state

    def _owned(self, kind: str) -> str:
        return self._recover_create(kind, self._receipt(kind))["item_id"]

    def _create(self, kind: str, payload: dict) -> str:
        payload |= {"displayName": self._name(kind), "description": self._description_for(kind)}
        state = self._receipt(kind)
        if state:
            if state.get("payload_sha256") != _digest(payload):
                raise LiveError(f"reviewed {kind} payload changed; no reuse or second creation")
            return self._recover_create(kind, state)["item_id"]
        if any(item["displayName"].casefold() == self._name(kind).casefold() for item in self._inventory()):
            raise LiveError(f"{kind} name collision; will not adopt an existing item")
        state = {"scope": self.identity, "phase": "submitting", "payload_sha256": _digest(payload)}
        self._save(kind, state)
        response = self._api(f"{self.base}/{ITEMS[kind][1]}", method="post", body=payload)
        if response.status == 202:
            state |= {"phase": "accepted", "operation_id": self._operation(response),
                      "poll_after": time.time() + self._delay(response.headers)}
            self._save(kind, state)
        else:
            state |= {"phase": "created", "item_id": self._item(kind, self._ok(response, 201))}
            self._save(kind, state)
        return self._recover_create(kind, state)["item_id"]

    def _source(self) -> str:
        item = self._owned("lakehouse")
        body = self._ok(self._api(f"{self.base}/lakehouses/{item}"))
        source = f"https://onelake.dfs.fabric.microsoft.com/{self.workspace}/{item}"
        if (body.get("id") != item or body.get("workspaceId") != self.workspace
                or _object(body.get("properties")).get("oneLakeTablesPath") != f"{source}/Tables"):
            raise LiveError("OneLake table path is not inside the audited Lakehouse")
        return source

    def _storage_token(self) -> str:
        try:
            result = subprocess.run([
                "az", "account", "get-access-token", "--resource", "https://storage.azure.com/",
                "--tenant", self.identity["tenant"], "--output", "json", "--only-show-errors",
            ], stdin=subprocess.DEVNULL, capture_output=True, text=True, check=False,
                timeout=min(30, self._remaining()))
        except (OSError, subprocess.TimeoutExpired):
            raise LiveError("cannot acquire scoped OneLake authorization from the isolated Azure session") from None
        if result.returncode or len(result.stdout) > 65536:
            raise LiveError("cannot obtain bounded OneLake authorization")
        response = _object(json.loads(result.stdout))
        token = response.get("accessToken")
        if (response.get("tenant") != self.identity["tenant"] or not isinstance(token, str)
                or re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", token) is None):
            raise LiveError("OneLake authorization tenant or response mismatch")
        return token

    def _file_request(self, token: str, item: str, relative: str, method: str,
                      *, directory: bool = False, data: bytes | None = None) -> tuple[int, bytes]:
        item = _uuid(item)
        if directory and (relative not in ("", "plant") or method not in ("HEAD", "PUT")):
            raise LiveError("unsupported OneLake directory operation")
        if not directory and (re.fullmatch(r"plant/[A-Za-z0-9]+\.csv", relative) is None
                              or method not in ("GET", "PUT")):
            raise LiveError("unsupported OneLake file operation")
        # Both endpoints bind by workspace/item UUID; never follow a response redirect.
        host = "onelake.dfs.fabric.microsoft.com" if directory else "onelake.blob.fabric.microsoft.com"
        suffix = "?resource=directory" if directory and method == "PUT" else ""
        path = f"/{self.workspace}/{item}/Files/landing/{relative}{suffix}"
        headers = {"Authorization": f"Bearer {token}", "x-ms-version": "2021-06-08",
                   "x-ms-date": formatdate(usegmt=True)}
        if method == "PUT":
            headers["If-None-Match"] = "*"
            if not directory:
                headers["x-ms-blob-type"] = "BlockBlob"
                headers["Content-Type"] = "text/csv"
        conn = http.client.HTTPSConnection(host, timeout=min(30, self._remaining()))
        try:
            conn.request(method, path, body=data, headers=headers)
            response = conn.getresponse()
            if response.status not in ((201,) if method == "PUT" else (200, 404)):
                raise LiveError(f"OneLake HTTP {response.status}; reconcile the exact path before retry")
            body = response.read(FILE_LIMIT + 1) if method == "GET" and response.status == 200 else b""
            if len(body) > FILE_LIMIT:
                raise LiveError("OneLake response exceeds the synthetic file size bound")
            return response.status, body
        except (OSError, http.client.HTTPException):
            raise LiveError("OneLake request outcome uncertain; reconcile the exact path before retry") from None
        finally:
            conn.close()

    def _stage(self) -> dict:
        item_id = self._owned("lakehouse")
        manifest = json.loads(self._path("tools/expected_counts.json").read_text())["bronze"]
        files = sorted(self._path("data/landing/plant").glob("*.csv"))
        if len(files) != 13 or {file.stem for file in files} != set(manifest):
            raise LiveError("unexpected synthetic input file set")
        if any(file.is_symlink() or not file.is_file() or file.stat().st_size > FILE_LIMIT
               or not re.fullmatch(r"[A-Za-z0-9]+\.csv", file.name) for file in files):
            raise LiveError("unexpected synthetic input path")
        token = self._storage_token()
        for folder in ("", "plant"):
            status, _ = self._file_request(token, item_id, folder, "HEAD", directory=True)
            if status == 404:
                self._file_request(token, item_id, folder, "PUT", directory=True, data=b"")
        hashes = {}
        for file in files:
            data = file.read_bytes()
            target = f"plant/{file.name}"
            code, readback = self._file_request(token, item_id, target, "GET")
            if code == 404:
                self._save("stage-intent", {"scope": self.identity, "file": file.name})
                self._file_request(token, item_id, target, "PUT", data=data)
                code, readback = self._file_request(token, item_id, target, "GET")
            if code != 200 or data != readback:
                raise LiveError(f"OneLake bytes do not match synthetic input {file.name}")
            hashes[file.name] = hashlib.sha256(data).hexdigest()
        self._save("staged", {"scope": self.identity, "item_id": item_id, "hashes": hashes})
        return {"verified_files": len(hashes)}

    def _notebooks(self, notebook: str | None, approval: str | None) -> dict:
        staged = self._receipt("staged")
        lakehouse = self._owned("lakehouse")
        if staged.get("item_id") != lakehouse or len(_object(staged.get("hashes"))) != 13:
            raise LiveError("verify staging before running notebooks")
        config = replace(self.config, fabric=replace(self.config.fabric, lakehouse_id=lakehouse))
        adapter = LiveAdapter(config, root=self.root, timeout=self.timeout)
        if notebook not in NOTEBOOKS:
            raise LiveError("select exactly one core notebook")
        receipts = self._receipt("notebooks")
        statuses = _object(receipts.get("stages", {}))
        for previous in NOTEBOOKS:
            if previous == notebook:
                break
            if statuses.get(previous, {}).get("status") != "Completed":
                raise LiveError("verify the prior notebook stages before continuing")
        expected = adapter._prepare(notebook, self.run)
        state = adapter._load_state(expected)
        if state is None:
            adapter.execute("publish-notebook", notebook=notebook, participant=self.run, approval=approval)
            state = adapter._load_state(expected)
        if not state:
            raise LiveError("notebook publication receipt missing")
        if state.get("phase") != "created" or state.get("job_id"):
            result = adapter.execute("get-results", notebook=notebook, participant=self.run)
        else:
            result = adapter.execute("run-notebook", notebook=notebook, participant=self.run, approval=approval)
        if result.get("status") != "Completed":
            raise LiveError("notebook not confirmed complete; inspect its exact recorded job before retrying")
        self._save("notebooks", {"scope": self.identity, "stages": statuses | {notebook: result}})
        return result

    def _definition(self, kind: str, item: str, mode: str) -> dict:
        response = self._api(f"{self.base}/{ITEMS[kind][1]}/{item}/getDefinition?format={mode}", method="post")
        body = (self._wait_operation(self._operation(response), response.headers)
                if response.status == 202 else self._ok(response))
        return _object(body.get("definition"))

    def _contract(self) -> dict:
        return _object(json.loads(self._path("data-model/model.json").read_text()))

    def _model(self, item: str) -> tuple[dict, dict]:
        definition = self._definition("model", item, "TMSL")
        parts = {part["path"]: part for part in definition["parts"] if part["path"] != ".platform"}
        if (set(parts) != {"model.bim", "definition.pbism"}
                or sum(part["path"] != ".platform" for part in definition["parts"]) != 2
                or any(part.get("payloadType") != "InlineBase64" for part in parts.values())):
            raise LiveError("unexpected semantic model definition parts")
        database = _object(json.loads(base64.b64decode(parts["model.bim"]["payload"], validate=True)))
        return {"parts": [parts[path] for path in sorted(parts)]}, database

    def _healthy(self, database: dict) -> None:
        if _normalize(database) != _model_contract(database, self._contract(), self._source()):
            raise LiveError("model measures or relationships do not match the healthy workshop contract")

    def _plan(self, name: str, body: dict, approval: str | None, *, apply: bool) -> str:
        plan = {"scope": self.identity} | body
        digest = _digest(plan)
        if apply:
            if approval != digest or self._receipt(name) != plan:
                raise LiveError("missing exact plan approval or reviewed plan drift")
        else:
            self._save(name, plan)
        return digest

    def _update(self, label: str, item: str, definition: dict, database: dict) -> None:
        parts = [
            part | {"payload": base64.b64encode(_encoded(database)).decode("ascii")}
            if part["path"] == "model.bim" else part for part in definition["parts"]
        ]
        digest = _digest({"parts": parts})
        state = self._receipt(label)
        if not state:
            state = {"scope": self.identity, "item_id": item, "sha256": digest, "phase": "submitting"}
            self._save(label, state)
            response = self._api(f"{self.base}/semanticModels/{item}/updateDefinition",
                                 method="post", body={"definition": {"parts": parts}})
            if response.status == 202:
                state |= {"operation_id": self._operation(response), "phase": "accepted",
                          "poll_after": time.time() + self._delay(response.headers)}
                self._save(label, state)
            else:
                self._ok(response)
                state["phase"] = "completed"
                self._save(label, state)
        if state.get("item_id") != item or state.get("sha256") != digest:
            raise LiveError("model update intent drift")
        if state.get("phase") == "accepted":
            self._wait_operation(_uuid(state.get("operation_id")), self._resume_headers(state), result=False)
            state["phase"] = "completed"
            self._save(label, state)
        if state.get("phase") != "completed":
            raise LiveError("model update outcome uncertain; resolve the exact receipt before any new write")

    def _refresh(self, label: str, item: str, *, must_succeed: bool = True) -> None:
        state = self._receipt(label)
        if not state:
            state = {"scope": self.identity, "item_id": item, "phase": "submitting"}
            self._save(label, state)
            response = self._api("refreshes", method="post", body={"notifyOption": "NoNotification"}, model_id=item)
            if response.status != 202:
                raise LiveError("model refresh not confirmed; inspect the exact receipt")
            refresh = _uuid(response.headers.get("x-ms-request-id") or response.headers.get("requestid"))
            location = f"https://api.powerbi.com/v1.0/myorg/groups/{self.workspace}/datasets/{item}/refreshes/{refresh}"
            if response.headers.get("location", location) != location:
                raise LiveError("unexpected model refresh endpoint; no automatic retry")
            state |= {"phase": "accepted", "request_id": refresh}
            self._save(label, state)
        if state.get("item_id") != item or state.get("phase") not in ("accepted", "completed", "failed"):
            raise LiveError("refresh outcome uncertain; reconcile the exact model before another refresh")
        if state["phase"] == "completed":
            return
        if state["phase"] == "failed":
            if must_succeed:
                raise LiveError("the exact model refresh has already failed")
            return
        for _ in range(30):
            response = self._api("refreshes?$top=25", model_id=item)
            rows = self._ok(response)["value"]
            refresh = _uuid(state.get("request_id"))
            matches = [row for row in rows if row.get("requestId") == refresh]
            if matches:
                status = _one(matches).get("status")
                if status == "Completed":
                    self._save(label, state | {"phase": "completed"})
                    return
                if status in ("Failed", "Cancelled", "Disabled"):
                    self._save(label, state | {"phase": "failed"})
                    if must_succeed:
                        raise LiveError("model refresh did not complete successfully")
                    return
                if status not in ("Unknown", "InProgress", "NotStarted"):
                    raise LiveError("model refresh returned an unsupported status")
            self._pause(response.headers)
        raise LiveError("model refresh may still be running; reconcile the exact receipt")

    def _query(self, item: str, query: str) -> dict:
        body = {"queries": [{"query": query}], "serializerSettings": {"includeNulls": True}}
        return self._ok(self._api("executeQueries", method="post", body=body, model_id=item))

    def _monthly(self, label: str, item: str, *, fault: bool = False) -> dict:
        expected = source_months(self._path("data/landing/plant"))
        rows = dax_months(self._query(item, self._path("queries/monthly.dax").read_text()))
        problems = compare_months(expected, rows)
        self._save(label, {"scope": self.identity, "item_id": item, "source_sql_rows": expected,
                           "remote_dax_rows": rows, "differences": problems})
        if len(expected) != 30 or sum(row["Actual Units"] for row in expected) != TOTAL:
            raise LiveError("independent SQL does not match the workshop fixture")
        if fault:
            coverage = [row["YearMonth"] for row in rows if row["YearMonth"] is not None]
            wanted = {row["YearMonth"] for row in expected}
            if (not problems or len(coverage) != len(set(coverage)) or wanted != set(coverage)
                    or len(rows) not in (30, 31)
                    or any(row["Actual Units"] != TOTAL for row in rows)):
                raise LiveError("the expected repeated grand total was not reproduced")
            return {"repeated_grand_total": TOTAL, "dax_rows": len(rows), "comparison": "Failed as expected"}
        if problems:
            raise LiveError("monthly source SQL and actual DAX differ; inspect private receipts")
        totals = _one(_rows(self._query(item, self._path("queries/check-measures.dax").read_text())))
        kpis = json.loads(self._path("tools/expected_counts.json").read_text())["kpis"]
        comparators = {
            "[Planned Units]": (kpis["planned_units"], 0),
            "[Actual Units]": (kpis["actual_units"], 0),
            "[Scrap Units]": (kpis["scrap_units"], 0),
            "[Scrap Rate %]": (kpis["scrap_rate_pct"], 0.00005),
            "[Production Attainment %]": (kpis["production_attainment_pct"], 0.00005),
            "[Inspected Units]": (kpis["inspected_units"], 0),
            "[Defect Count]": (kpis["defect_count"], 0),
            "[Defect Rate %]": (kpis["defect_rate_pct"], 0.00005),
            "[Maintenance Events]": (kpis["maintenance_events"], 0),
            "[Preventive Maintenance %]": (kpis["preventive_maintenance_pct"], 0.00005),
            "[Orders]": (kpis["orders"], 0),
            "[Total Revenue]": (kpis["total_revenue"], 0.01),
            "[Late Order %]": (kpis["late_orders"] / kpis["orders"], 0.00005),
        }
        for name, (expected_value, tolerance) in comparators.items():
            actual = totals.get(name)
            if type(actual) not in (int, float) or not math.isclose(
                actual, expected_value, abs_tol=tolerance, rel_tol=0,
            ):
                raise LiveError(f"synthetic model total did not reconcile for {name}")
        self._save(f"{label}-measures", {"scope": self.identity, "item_id": item, "totals": totals})
        filtered = _rows(self._query(
            item, 'EVALUATE ROW("Units", CALCULATE([Actual Units], \'dim_plant\'[PlantCode] = "SG-01"))',
        ))
        if _one(filtered) != {"[Units]": PLANT}:
            raise LiveError("the plant DAX total did not match the synthetic baseline")
        return {"production_months": len(rows), "actual_units": TOTAL, "sg01_actual_units": PLANT}

    def _check_report_binding(self, report: str, model: str) -> None:
        binding = self._ok(self._api("", report_id=report))
        if binding.get("id") != report or binding.get("datasetId") != model:
            raise LiveError("saved Power BI report binding does not match the owned report and model")

    def _report(self, item: str, digest: str | None, *, apply: bool) -> dict:
        if self._receipt("restored-dax").get("item_id") != item:
            raise LiveError("verify the model restored before preparing a report")
        _, database = self._model(item)
        self._healthy(database)
        self._monthly("report-dax", item)
        payload = build_report(item, load_scaffold(self._file("native-report")))
        plan = {"model_id": item, "model_sha256": _digest(database), "report_sha256": _digest(payload)}
        reviewed = self._plan("report-plan", plan, digest, apply=apply)
        if not apply:
            return {"sha256": reviewed, "report_name": self._name("report"), "visuals": 5}
        report_id = self._create("report", payload)
        definition = self._definition("report", report_id, "PBIR")
        try:
            verify_report_definition(item, payload["definition"], definition)
        except ValueError as error:
            raise LiveError(f"report definition readback differs: {error}") from None
        self._check_report_binding(report_id, item)
        return {"report_url": f"https://app.powerbi.com/groups/{self.workspace}/reports/{report_id}",
                "definition": "Verified", "rendering": "Requires browser verification"}

    def run_action(self, action: str, *, approval: str | None = None,
                   digest: str | None = None, notebook: str | None = None) -> dict:
        if action not in (*WRITES, *READS) or self.config.security.approved_data != "synthetic-only":
            raise LiveError("unsupported synthetic rehearsal action or data approval")
        self._guard("publish-notebook" if action in WRITES else "preflight", approval, require_lakehouse=False)
        self.deadline, self.requests = time.monotonic() + self.timeout, 0
        workspace = self._workspace_preflight()
        if workspace.get("capacityId") != self.capacity:
            raise LiveError("workspace capacity does not match the approved assignment")
        if action == "workspace":
            return {"workspace": self.config.fabric.workspace_name, "capacity_assignment": "Verified",
                    "run": self.run, "mutations": 0}
        with self._file_lock(self._file("run")):
            return self._run_locked(action, approval, digest, notebook)

    def _run_locked(self, action: str, approval: str | None, digest: str | None, notebook: str | None) -> dict:
        if action == "status":
            created = {kind: self._recover_create(kind, state) for kind in ITEMS if (state := self._receipt(kind))}
            stages = self._receipt("notebooks").get("stages", {})
            operations = {label: state for label in (
                "model-update", "model-refresh", "fault-update", "fault-refresh", "restore-update", "restore-refresh",
            ) if (state := self._receipt(label))}
            return created | {"notebooks": stages, "operations": operations}
        if action == "lakehouse":
            return {"lakehouse_id": self._create("lakehouse", {"creationPayload": {"enableSchemas": True}})}
        if action == "stage":
            return self._stage()
        if action == "notebooks":
            return self._notebooks(notebook, approval)
        if action == "model":
            stages = self._receipt("notebooks").get("stages", {})
            if not all(stages.get(stage, {}).get("status") == "Completed" for stage in NOTEBOOKS):
                raise LiveError("verify all four notebook jobs before creating the model")
            tables = [f"{self._source()}/Tables/gold/{table}" for table in self._contract()["tables"]]
            return {"model_id": self._create("model", {"creationPayload": {"oneLakeTables": tables}})}
        item = self._owned("model")
        if action in ("plan-report", "publish"):
            return self._report(item, digest, apply=action == "publish")
        definition, database = self._model(item)
        if action == "verify":
            self._healthy(database)
            return self._monthly("healthy-dax", item)
        if action in ("plan-model", "configure"):
            state = self._receipt("model-update")
            if state:
                reviewed = self._receipt("model-plan")
                if action != "configure" or not reviewed or _digest(reviewed) != digest:
                    raise LiveError("resume the exact original model plan or use verify")
                before = reviewed["definition"]
                self._update("model-update", item, before, reviewed["desired"])
            else:
                revised = _model_contract(database, self._contract(), self._source())
                reviewed = self._plan("model-plan", {"item_id": item, "definition": definition,
                                                     "desired": revised}, digest, apply=action == "configure")
                if action == "plan-model":
                    return {"sha256": reviewed, "change": "Apply the core relationships and measures only"}
                self._update("model-update", item, definition, revised)
            _, actual = self._model(item)
            self._healthy(actual)
            self._refresh("model-refresh", item)
            return self._monthly("healthy-dax", item)
        return self._fault(action, item, definition, database, digest)

    def _fault(self, action: str, item: str, definition: dict, database: dict, digest: str | None) -> dict:
        if action == "plan-fault":
            if self._receipt("fault-update"):
                raise LiveError("only one controlled fault is permitted per run")
            self._healthy(database)
            self._monthly("baseline-dax", item)
            revised = date_fault(database)
            sha = self._plan("fault-plan", {"item_id": item, "healthy_definition": definition,
                                           "healthy_model": database, "faulted_model": revised}, None, apply=False)
            return {"sha256": sha, "change": list(DATE_EDGE), "rollback": "Exact healthy definition saved"}
        plan = self._receipt("fault-plan")
        if not plan or plan.get("item_id") != item or _digest(plan) != digest:
            raise LiveError("fault or restoration requires the original reviewed plan hash")
        healthy, faulted = plan["healthy_model"], plan["faulted_model"]
        original = plan["healthy_definition"]
        self._healthy(healthy)
        if date_fault(healthy) != faulted:
            raise LiveError("the reviewed fault is not limited to the production Date edge")
        if action == "fault":
            if definition != original:
                raise LiveError("healthy definition changed after fault review")
            self._update("fault-update", item, original, faulted)
            try:
                _, actual = self._model(item)
                if _normalize(actual) != _normalize(faulted):
                    raise LiveError("fault definition readback does not match the one-edge plan")
                self._refresh("fault-refresh", item)
                result = self._monthly("fault-dax", item, fault=True)
            finally:
                # Preserve a separate bounded window for recovery after a query timeout.
                self.deadline, self.requests = time.monotonic() + self.timeout, 0
                latest_definition, latest = self._model(item)
                restored = self._restore(item, latest_definition, latest, original, healthy, faulted)
            return {"fault": result, "restored": restored}
        pending = self._receipt("fault-update")
        if pending.get("phase") == "accepted":
            self._update("fault-update", item, original, faulted)
            definition, database = self._model(item)
        return self._restore(item, definition, database, original, healthy, faulted)

    def _restore(self, item: str, definition: dict, database: dict, original: dict,
                 healthy: dict, faulted: dict) -> dict:
        fault_state = self._receipt("fault-update")
        if fault_state.get("item_id") != item or fault_state.get("phase") != "completed":
            raise LiveError("fault update not confirmed terminal; reconcile it before restoration")
        refresh = self._receipt("fault-refresh")
        if refresh.get("phase") == "accepted":
            self._refresh("fault-refresh", item, must_succeed=False)
        elif refresh.get("phase") == "submitting":
            raise LiveError("fault refresh outcome uncertain; reconcile before restoration")
        unaffected = {part["path"]: part for part in definition["parts"] if part["path"] != "model.bim"}
        original_parts = {part["path"]: part for part in original["parts"] if part["path"] != "model.bim"}
        if unaffected != original_parts:
            raise LiveError("non-model definition part drift; do not overwrite the current definition")
        if _normalize(database) == _normalize(faulted) or (
            _normalize(database) == _normalize(healthy) and self._receipt("restore-update")
        ):
            self._update("restore-update", item, original, healthy)
            self._refresh("restore-refresh", item)
        elif _normalize(database) != _normalize(healthy):
            raise LiveError("model drift outside the reviewed fault; do not overwrite the current definition")
        _, actual = self._model(item)
        if _normalize(actual) != _normalize(healthy):
            raise LiveError("healthy definition restoration has not been proven")
        return self._monthly("restored-dax", item)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default=Path("demo.local.yaml"), type=Path)
    parser.add_argument("--capacity-id", required=True)
    parser.add_argument("--run", required=True)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("action", choices=(*READS, *WRITES))
    parser.add_argument("--notebook", choices=NOTEBOOKS)
    parser.add_argument("--approve-workspace")
    parser.add_argument("--approve-plan")
    args = parser.parse_args()
    try:
        cfg = load_config(args.config)
        result = Rehearsal(cfg, args.run, args.capacity_id, timeout=args.timeout).run_action(
            args.action, approval=args.approve_workspace, digest=args.approve_plan, notebook=args.notebook,
        )
        print(json.dumps(result, sort_keys=True))
        return 0
    except (LiveError, OSError, ValueError, KeyError, TypeError) as exc:
        detail = str(exc) if isinstance(exc, LiveError) else "invalid workshop input, state or response"
        print(f"workshop rehearsal: {detail}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
