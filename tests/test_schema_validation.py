import json
from pathlib import Path

import jsonschema
import yaml

from openir_prompts.registry import PromptRegistry


def test_all_yaml_prompts_validate_against_pydantic_and_json_schema() -> None:
    registry = PromptRegistry.load_default()
    assert len(registry.prompts) == 12

    schema_path = Path("prompts/schema/clinical_prompt.schema.json")
    schema = json.loads(schema_path.read_text(encoding="utf-8"))

    for prompt_id, yaml_path in registry.file_map.items():
        raw = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
        jsonschema.validate(instance=raw, schema=schema)
        spec = registry.get(prompt_id)
        jsonld = spec.to_jsonld()
        assert jsonld["@type"] == "ir:ClinicalPrompt"
        assert jsonld["@id"] == spec.ontology.uri


def test_semantic_registry_search() -> None:
    registry = PromptRegistry.load_default()

    # ICD-11 Varicose Veins
    venous = registry.search_by_code("BD74.10")
    assert any(p.id == "openir:venous:varicose-vein-tot:v1.0.0" for p in venous)

    # RadLex IVC (RID1178)
    dips = registry.search_by_code("RID1178")
    assert any(p.id == "openir:hepatobiliary:dips-planning-cot:v1.0.0" for p in dips)

    # Procedure search
    venaseal_prompts = registry.search_by_procedure("VenaSeal")
    assert len(venaseal_prompts) == 1

    # Strategy search
    tot_prompts = registry.search_by_strategy("TreeOfThoughts")
    assert len(tot_prompts) == 2
