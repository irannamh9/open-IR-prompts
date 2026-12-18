import json
from pathlib import Path

from openir_prompts.ontology import IROntologyGraph


def test_turtle_ontology_loads_and_queries() -> None:
    onto = IROntologyGraph.load_default()
    assert onto.triple_count() > 80

    venaseal_contras = {c["id"] for c in onto.get_contraindications("VenaSeal")}
    assert "CyanoacrylateHypersensitivity" in venaseal_contras
    assert "AcuteThrombophlebitis" in venaseal_contras

    uae_contras = {c["id"] for c in onto.get_contraindications("UAE")}
    assert {"Pregnancy", "ActivePelvicInfection", "SuspectedUterineMalignancy"}.issubset(uae_contras)

    varicose_procs = {p["id"] for p in onto.get_procedures_for_condition("LowerLimbVaricoseVeins")}
    assert {"EVLA", "RFA", "VenaSeal"}.issubset(varicose_procs)

    assert "DIPS" in onto.list_procedures()
    assert "BuddChiariSyndrome" in onto.list_conditions()


def test_terminology_crosswalk_consistency() -> None:
    crosswalk = json.loads(
        Path("ontology/mappings/terminology_crosswalk.json").read_text(encoding="utf-8")
    )
    assert len(crosswalk["concepts"]) >= 8
    uris = {item["ir_uri"] for item in crosswalk["concepts"]}
    assert "ir:LowerLimbVaricoseVeins" in uris
    assert "ir:InferiorVenaCava" in uris
