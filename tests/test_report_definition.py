import base64
import json

import pytest

from workshop.report_definition import build_report

MODEL = "f2a7744c-f12f-47ec-8e26-a2e013a5e59d"
PAGE = "Main"
BASE_THEME = "StaticResources/SharedResources/BaseThemes/Workshop.json"
FACT = "fact_production_run"


def part(path, body):
    return {"path": path, "payloadType": "InlineBase64", "payload": base64.b64encode(
        json.dumps(body).encode(),
    ).decode("ascii")}


def field(kind, table, column):
    return {"projections": [{"field": {
        kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": column},
    }}]}


@pytest.fixture
def scaffold():
    def visual(name, kind, roles):
        return part(f"definition/pages/{PAGE}/visuals/{name}/visual.json", {
            "name": name, "visual": {"visualType": kind, "query": {"queryState": roles}},
        })

    units = field("Measure", FACT, "Actual Units")
    return {"definition": {"parts": [
        part(".platform", {"doNotReuse": True}),
        part("definition.pbir", {"version": "4.0", "datasetReference": {"byConnection": {"old": "synthetic"}}}),
        part("definition/version.json", {"version": "2.0.0"}),
        part("definition/pages/pages.json", {"pageOrder": [PAGE], "activePageName": PAGE}),
        part(f"definition/pages/{PAGE}/page.json", {"name": PAGE}),
        part("definition/report.json", {
            "themeCollection": {"baseTheme": {"name": "Workshop", "type": "SharedResources"}},
            "resourcePackages": [{"name": "SharedResources", "type": "SharedResources", "items": [
                {"name": "Workshop", "path": "BaseThemes/Workshop.json", "type": "BaseTheme"},
            ]}],
        }),
        part(BASE_THEME, {"name": "Workshop"}),
        visual("units", "cardVisual", {"Data": units}),
        visual("scrap", "cardVisual", {"Data": field("Measure", FACT, "Scrap Rate %")}),
        visual("attainment", "cardVisual", {"Data": field("Measure", FACT, "Production Attainment %")}),
        visual("months", "lineChart", {"Category": field("Column", "dim_date", "YearMonth"), "Y": units}),
        visual("plants", "barChart", {"Category": field("Column", "dim_plant", "PlantCode"), "Y": units}),
    ]}}


def test_rebind_changes_only_the_binding_and_drops_platform(scaffold):
    before = {item["path"]: item["payload"] for item in scaffold["definition"]["parts"]}
    after = {item["path"]: item["payload"] for item in build_report(MODEL, scaffold)["definition"]["parts"]}
    assert after.keys() == before.keys() - {".platform"}
    assert all(after[path] == before[path] for path in after if path != "definition.pbir")
    assert json.loads(base64.b64decode(after["definition.pbir"])) == {
        "version": "4.0", "datasetReference": {"byConnection": {"connectionString": f"semanticmodelid={MODEL}"}},
    }
    assert next(item["payload"] for item in scaffold["definition"]["parts"] if item["path"] == "definition.pbir") == (
        before["definition.pbir"]
    )


@pytest.mark.parametrize("path", [
    BASE_THEME,
    "definition/pages/Main/visuals/units/visual.json",
    "definition/pages/Main/page.json",
])
def test_incomplete_native_scaffold_cannot_be_published(scaffold, path):
    scaffold["definition"]["parts"] = [item for item in scaffold["definition"]["parts"] if item["path"] != path]
    with pytest.raises(ValueError):
        build_report(MODEL, scaffold)


@pytest.mark.parametrize("path", ["../something.json", "StaticResources/avatar.png", "definition.pbir"])
def test_unreviewable_paths_and_duplicate_parts_are_rejected(scaffold, path):
    scaffold["definition"]["parts"].append(part(path, {"duplicateOrUnexpected": True}))
    with pytest.raises(ValueError, match="path"):
        build_report(MODEL, scaffold)


@pytest.mark.parametrize("value", [
    "00000000-0000-0000-0000-000000000000", "https://example.invalid/model", MODEL.upper(),
    MODEL + ";access mode=readonly",
])
def test_report_rejects_missing_or_injected_model_bindings(scaffold, value):
    with pytest.raises(ValueError, match="model ID"):
        build_report(value, scaffold)
