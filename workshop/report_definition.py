"""Rebind an approved Power BI-authored synthetic PBIR scaffold without reauthoring visuals."""

import argparse
import base64
import binascii
import json
import re
from pathlib import Path
from uuid import UUID

MAX_BYTES = 2 * 1024 * 1024
FACT = "fact_production_run"
CARDS = ("Actual Units", "Scrap Rate %", "Production Attainment %")
PAGE_PATH = "definition/pages/"
BASE_THEME = "StaticResources/SharedResources/BaseThemes/"
PART = re.compile(
    r"definition\.pbir|definition/(?:version|report)\.json|definition/pages/pages\.json|"
    r"definition/pages/[A-Za-z0-9_-]+/(?:page\.json|visuals/[A-Za-z0-9_-]+/visual\.json)|"
    r"StaticResources/SharedResources/BaseThemes/[A-Za-z0-9_-]+\.json"
)


def _dict(value: object) -> dict:
    if not isinstance(value, dict):
        raise ValueError("expected a PBIR JSON object")
    return value


def _parts(export: dict) -> tuple[dict, dict]:
    parts = _dict(export.get("definition")).get("parts")
    if not isinstance(parts, list) or not 1 <= len(parts) <= 16:
        raise ValueError("expected a bounded PBIR definition")
    values, source = {}, {}
    size = 0
    for item in parts:
        part = _dict(item)
        path = part.get("path")
        if (not isinstance(path, str) or path in source
                or (path != ".platform" and PART.fullmatch(path) is None)):
            raise ValueError("duplicate or unsupported PBIR part path")
        payload = part.get("payload")
        if not isinstance(payload, str) or part.get("payloadType") != "InlineBase64":
            raise ValueError("expected inline PBIR JSON")
        size += len(payload)
        if size > MAX_BYTES:
            raise ValueError("PBIR definition exceeds size bound")
        source[path] = part
        if path != ".platform":
            try:
                values[path] = _dict(json.loads(base64.b64decode(payload, validate=True)))
            except (ValueError, binascii.Error):
                raise ValueError("invalid PBIR JSON encoding") from None
    source.pop(".platform", None)
    return values, source


def _theme(report: dict) -> str:
    collection = _dict(report.get("themeCollection"))
    base = _dict(collection.get("baseTheme"))
    name = base.get("name")
    if (set(collection) != {"baseTheme"} or not isinstance(name, str)
            or re.fullmatch(r"[A-Za-z0-9_-]+", name) is None
            or base.get("type") != "SharedResources" or report.get("publicCustomVisuals")):
        raise ValueError("expected only a native base theme and no custom visuals")
    path = f"BaseThemes/{name}.json"
    expected = [{"name": name, "path": path, "type": "BaseTheme"}]
    packages = report.get("resourcePackages")
    if (not isinstance(packages, list) or len(packages) != 1
            or _dict(packages[0]).get("name") != "SharedResources"
            or packages[0].get("type") != "SharedResources" or packages[0].get("items") != expected):
        raise ValueError("expected the native base theme resource registration")
    return f"{BASE_THEME}{name}.json"


def _role(roles: dict, role: str, kind: str) -> tuple[str, str]:
    projections = _dict(roles.get(role)).get("projections")
    if not isinstance(projections, list) or len(projections) != 1:
        raise ValueError("expected one projected field in each workshop visual role")
    field = _dict(_dict(projections[0]).get("field"))
    if set(field) != {kind}:
        raise ValueError("visual must use the explicit measure or dimension column")
    expression = _dict(field[kind])
    column = expression.get("Property")
    table = _dict(_dict(_dict(expression.get("Expression")).get("SourceRef"))).get("Entity")
    if not isinstance(table, str) or not isinstance(column, str):
        raise ValueError("missing table or field name")
    return table, column


def _validate(values: dict) -> None:
    meta = _dict(values.get(f"{PAGE_PATH}pages.json"))
    page = meta.get("activePageName")
    if not isinstance(page, str) or meta.get("pageOrder") != [page]:
        raise ValueError("expected exactly one active report page")
    page_path = f"{PAGE_PATH}{page}/page.json"
    if _dict(values.get(page_path)).get("name") != page:
        raise ValueError("page part does not match the active page")
    if _dict(values.get("definition/version.json")).get("version") != "2.0.0":
        raise ValueError("expected the supported native PBIR version")
    report = "definition/report.json"
    theme = _theme(_dict(values.get(report)))
    _dict(values.get(theme))
    fixed = {"definition.pbir", "definition/version.json", report, f"{PAGE_PATH}pages.json", page_path, theme}
    others = values.keys() - fixed
    prefix = f"{PAGE_PATH}{page}/visuals/"
    if len(others) != 5 or any(not path.startswith(prefix) for path in others):
        raise ValueError("expected exactly five workshop visuals on the active page")
    cards, groups = [], []
    for path in others:
        container = values[path]
        if container.get("name") != path.split("/")[-2]:
            raise ValueError("visual path and name differ")
        visual = _dict(container.get("visual"))
        roles = _dict(_dict(visual.get("query")).get("queryState"))
        kind = visual.get("visualType")
        if kind == "cardVisual" and set(roles) == {"Data"}:
            cards.append(_role(roles, "Data", "Measure"))
        elif (kind in ("lineChart", "barChart", "clusteredBarChart", "clusteredColumnChart", "columnChart")
              and set(roles) == {"Category", "Y"} and _role(roles, "Y", "Measure") == (FACT, "Actual Units")):
            groups.append((kind == "lineChart", *_role(roles, "Category", "Column")))
        else:
            raise ValueError("unsupported visual or field roles")
    if sorted(cards) != sorted((FACT, name) for name in CARDS) or sorted(groups) != [
        (False, "dim_plant", "PlantCode"), (True, "dim_date", "YearMonth"),
    ]:
        raise ValueError("report visuals do not match the workshop measures, month and plant")


def build_report(model_id: str, export: dict) -> dict:
    try:
        model = UUID(model_id)
    except (ValueError, TypeError, AttributeError):
        raise ValueError("expected a canonical nonzero semantic model ID") from None
    if str(model) != model_id or not model.int:
        raise ValueError("expected a canonical nonzero semantic model ID")
    values, parts = _parts(_dict(export))
    _validate(values)
    binding = _dict(values.get("definition.pbir"))
    if binding.get("version") != "4.0" or set(_dict(binding.get("datasetReference"))) != {"byConnection"}:
        raise ValueError("expected a native PBIR service connection")
    binding["datasetReference"] = {"byConnection": {"connectionString": f"semanticmodelid={model_id}"}}
    parts["definition.pbir"] = parts["definition.pbir"] | {
        "payload": base64.b64encode(json.dumps(binding).encode()).decode("ascii"),
    }
    return {
        "displayName": "K-Corp Production Workshop",
        "description": "Synthetic workshop report over the verified core model.",
        "definition": {"parts": list(parts.values())},
    }


def verify_report_definition(model_id: str, expected: dict, actual: dict) -> None:
    expected_values, expected_parts = _parts({"definition": expected})
    actual_values, actual_parts = _parts({"definition": actual})
    if expected_parts.keys() != actual_parts.keys():
        raise ValueError("saved PBIR part paths differ")
    path = "definition.pbir"
    if any(actual_parts[k] != expected_parts[k] for k in expected_parts if k != path):
        raise ValueError("saved report visuals or resources differ")
    before, after = expected_values.get(path), actual_values.get(path)
    _dict(before)
    _dict(after)
    if ({k: v for k, v in before.items() if k != "datasetReference"}
            != {k: v for k, v in after.items() if k != "datasetReference"}):
        raise ValueError("saved PBIR changed outside the model connection")
    if ({k: v for k, v in expected_parts[path].items() if k != "payload"}
            != {k: v for k, v in actual_parts[path].items() if k != "payload"}):
        raise ValueError("saved PBIR part metadata differs")
    reference = _dict(after.get("datasetReference"))
    binding = _dict(reference.get("byConnection"))
    string = binding.get("connectionString")
    if set(reference) != {"byConnection"} or set(binding) != {"connectionString"} or not isinstance(string, str):
        raise ValueError("saved PBIR has no explicit service model connection")
    # The service expands the connection string; retain exact model verification.
    pairs = [entry.strip().partition("=") for entry in string.split(";") if entry.strip()]
    keys = [key.strip().casefold() for key, _, _ in pairs]
    if (len(keys) != len(set(keys)) or not all(sep and value.strip() for _, sep, value in pairs)
            or set(keys) not in ({"semanticmodelid"}, {
                "data source", "initial catalog", "integrated security", "semanticmodelid",
            })):
        raise ValueError("saved PBIR service connection is ambiguous or unrecognized")
    target = next(value.strip() for key, _, value in pairs if key.strip().casefold() == "semanticmodelid")
    if target.casefold() != model_id:
        raise ValueError("saved PBIR references a different model")


def load_scaffold(path: Path) -> dict:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
        raise ValueError("provide a reviewed local PBIR export within the size bound")
    return _dict(json.loads(path.read_text(encoding="utf-8")))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-id", required=True, help="UUID of the approved, verified synthetic model")
    parser.add_argument("--scaffold", required=True, type=Path, help="reviewed local Fabric getDefinition JSON")
    args = parser.parse_args()
    try:
        payload = build_report(args.model_id, load_scaffold(args.scaffold))
    except (ValueError, OSError) as error:
        parser.error(str(error) if not isinstance(error, OSError) else "cannot read the reviewed PBIR scaffold")
    print(json.dumps(payload))


if __name__ == "__main__":
    main()
