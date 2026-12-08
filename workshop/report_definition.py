"""Generate the saved reporting lab's PBIR payload without contacting Fabric."""

import argparse
import base64
import json
from uuid import UUID

SCHEMAS = "https://developer.microsoft.com/json-schemas/fabric/item/report/"
PRODUCTION = "fact_production_run"
PAGE = "ba76117043764fa9a39a"


def _field(kind: str, table: str, name: str) -> dict:
    return {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": name}}


def _projection(kind: str, table: str, name: str) -> dict:
    return {"field": _field(kind, table, name), "queryRef": f"{table}.{name}", "nativeQueryRef": name}


def _visual(index: int, visual_type: str, bounds: tuple[int, int, int, int], query: dict) -> tuple[str, dict]:
    x, y, width, height = bounds
    name = f"f701f5cdde774b{index:06x}"
    return f"definition/pages/{PAGE}/visuals/{name}/visual.json", {
        "$schema": f"{SCHEMAS}definition/visualContainer/2.0.0/schema.json",
        "name": name,
        "position": {"x": x, "y": y, "width": width, "height": height, "z": index, "tabOrder": index},
        "visual": {"visualType": visual_type, "query": query, "drillFilterOtherVisuals": True},
    }


def build_report(model_id: str) -> dict:
    try:
        model = UUID(model_id)
    except ValueError as error:
        raise ValueError("Expected a canonical nonzero semantic model ID") from error
    if str(model) != model_id or not model.int:
        raise ValueError("Expected a canonical nonzero semantic model ID")

    parts = {
        "definition.pbir": {
            "$schema": f"{SCHEMAS}definitionProperties/2.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byConnection": {"connectionString": f"semanticmodelid={model_id}"}},
        },
        "definition/report.json": {
            "$schema": f"{SCHEMAS}definition/report/3.1.0/schema.json",
            "themeCollection": {
                "baseTheme": {
                    "name": "CY25SU12",
                    "reportVersionAtImport": {"visual": "2.5.0", "report": "3.1.0", "page": "2.3.0"},
                    "type": "SharedResources",
                },
            },
        },
        "definition/version.json": {
            "$schema": f"{SCHEMAS}definition/versionMetadata/1.0.0/schema.json",
            "version": "1.0.0",
        },
        "definition/pages/pages.json": {
            "$schema": f"{SCHEMAS}definition/pagesMetadata/1.0.0/schema.json",
            "pageOrder": [PAGE],
            "activePageName": PAGE,
        },
        f"definition/pages/{PAGE}/page.json": {
            "$schema": f"{SCHEMAS}definition/page/2.0.0/schema.json",
            "name": PAGE,
            "displayName": "K-Corp production overview",
            "displayOption": "FitToPage",
            "width": 1280,
            "height": 720,
        },
    }
    for index, measure in enumerate(("Actual Units", "Scrap Rate %", "Production Attainment %"), start=1):
        path, visual = _visual(index, "card", (24 + (index - 1) * 412, 24, 400, 148), {
            "queryState": {"Values": {"projections": [_projection("Measure", PRODUCTION, measure)]}},
        })
        parts[path] = visual

    for index, visual_type, bounds, table, column in (
        (4, "lineChart", (24, 192, 780, 504), "dim_date", "YearMonth"),
        (5, "barChart", (824, 192, 432, 504), "dim_plant", "PlantCode"),
    ):
        path, visual = _visual(index, visual_type, bounds, {
            "queryState": {
                "Category": {"projections": [{**_projection("Column", table, column), "active": True}]},
                "Y": {"projections": [_projection("Measure", PRODUCTION, "Actual Units")]},
            },
            "sortDefinition": {"sort": [{"field": _field("Column", table, column), "direction": "Ascending"}]},
        })
        parts[path] = visual

    return {
        "displayName": "K-Corp Production Workshop",
        "description": "Synthetic workshop report over the verified core model.",
        "definition": {
            "parts": [
                {
                    "path": path,
                    "payload": base64.b64encode(json.dumps(body).encode()).decode("ascii"),
                    "payloadType": "InlineBase64",
                }
                for path, body in parts.items()
            ],
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-id", required=True, help="UUID of the approved, verified synthetic model")
    args = parser.parse_args()
    try:
        payload = build_report(args.model_id)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(payload))


if __name__ == "__main__":
    main()
