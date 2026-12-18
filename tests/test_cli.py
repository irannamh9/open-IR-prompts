import json

from typer.testing import CliRunner

from openir_prompts.cli import app

runner = CliRunner()


def test_cli_validate_and_list() -> None:
    res = runner.invoke(app, ["validate"])
    assert res.exit_code == 0
    assert "12 valid clinical prompt(s)" in res.stdout

    list_res = runner.invoke(app, ["list", "--strategy", "TreeOfThoughts"])
    assert list_res.exit_code == 0
    assert "openir:venous:varicose-vein-tot:v1.0.0" in list_res.stdout


def test_cli_ontology_query_and_compile() -> None:
    onto_res = runner.invoke(app, ["ontology-query", "--procedure", "VenaSeal"])
    assert onto_res.exit_code == 0
    data = json.loads(onto_res.stdout)
    assert data["procedure"] == "VenaSeal"
    assert len(data["contraindications"]) >= 2

    vars_payload = json.dumps({
        "patient_summary": "34F needle-phobic",
        "ceap_grade": "C3",
        "doppler_findings": "GSV 8.5mm, reflux 3.5s, depth 1.2cm",
    })
    comp_res = runner.invoke(
        app,
        [
            "compile",
            "openir:venous:varicose-vein-tot:v1.0.0",
            "--adapter",
            "openai",
            "--vars-json",
            vars_payload,
        ],
    )
    assert comp_res.exit_code == 0
    compiled = json.loads(comp_res.stdout)
    assert compiled["response_format"] == {"type": "json_object"}
