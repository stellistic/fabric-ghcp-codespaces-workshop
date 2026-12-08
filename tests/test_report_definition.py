import base64
import json
from pathlib import Path

import pytest

from workshop.report_definition import build_report

MODEL = "f2a7744c-f12f-47ec-8e26-a2e013a5e59d"
ROOT = Path(__file__).resolve().parents[1]


def decoded_parts():
    parts = build_report(MODEL)["definition"]["parts"]
    assert len({part["path"] for part in parts}) == len(parts)
    return {part["path"]: json.loads(base64.b64decode(part["payload"], validate=True)) for part in parts}


def test_report_opens_the_populated_page_bound_only_to_the_requested_model():
    parts = decoded_parts()
    assert parts["definition.pbir"]["datasetReference"] == {
        "byConnection": {"connectionString": f"semanticmodelid={MODEL}"},
    }
    pages = parts["definition/pages/pages.json"]
    page = pages["activePageName"]
    assert page in pages["pageOrder"]
    assert parts[f"definition/pages/{page}/page.json"]["name"] == page
    assert any(path.startswith(f"definition/pages/{page}/visuals/") for path in parts)


def test_report_queries_use_core_measures_and_date_and_plant_dimensions():
    parts = decoded_parts()
    model = json.loads((ROOT / "data-model/model.json").read_text())
    measures = {(measure["table"], measure["name"]) for measure in model["measures"]}
    visuals = [value["visual"] for path, value in parts.items() if path.endswith("/visual.json")]
    groups = set()
    cards = set()
    for visual in visuals:
        roles = visual["query"]["queryState"]
        if visual["visualType"] == "card":
            card = roles["Values"]["projections"][0]["field"]["Measure"]
            cards.add(card["Property"])
        for role in roles.values():
            for projection in role["projections"]:
                kind, expression = next(iter(projection["field"].items()))
                table = expression["Expression"]["SourceRef"]["Entity"]
                name = expression["Property"]
                if kind == "Measure":
                    assert (table, name) in measures
                else:
                    groups.add((table, name))
    assert cards == {"Actual Units", "Scrap Rate %", "Production Attainment %"}
    assert groups == {("dim_date", "YearMonth"), ("dim_plant", "PlantCode")}


@pytest.mark.parametrize("value", [
    "00000000-0000-0000-0000-000000000000",
    "https://example.invalid/model",
    MODEL.upper(),
    MODEL + ";access mode=readonly",
])
def test_report_rejects_missing_or_injected_model_bindings(value):
    with pytest.raises(ValueError, match="model ID"):
        build_report(value)
