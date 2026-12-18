import pytest

from openir_prompts.adapters import MissingClinicalInputError, get_adapter
from openir_prompts.registry import PromptRegistry

SAMPLE_VENOUS_CASE = {
    "patient_summary": "34F teacher, severe needle phobia, no allergies.",
    "ceap_grade": "C3",
    "doppler_findings": "GSV diameter 8.5 mm, reflux 3.5 s, depth 1.2 cm, no DVT.",
    "doppler_usg_image": "https://hospital-pacs.local/gsv.png",
}


def test_medgemma_adapter_multimodal_compilation() -> None:
    spec = PromptRegistry.load_default().get("openir:venous:varicose-vein-tot:v1.0.0")
    payload = get_adapter("medgemma").compile(spec, SAMPLE_VENOUS_CASE)

    assert payload["prompt_id"] == spec.id
    user_blocks = payload["messages"][1]["content"]
    assert user_blocks[0]["type"] == "text"
    assert "<start_of_image>" in user_blocks[0]["text"]
    assert user_blocks[1]["type"] == "image"
    assert user_blocks[1]["image"] == SAMPLE_VENOUS_CASE["doppler_usg_image"]


def test_openai_and_anthropic_adapters() -> None:
    spec = PromptRegistry.load_default().get("openir:venous:varicose-vein-tot:v1.0.0")

    openai_payload = get_adapter("openai").compile(spec, SAMPLE_VENOUS_CASE)
    assert openai_payload["response_format"] == {"type": "json_object"}
    assert len(openai_payload["messages"]) == 2
    assert isinstance(openai_payload["messages"][1]["content"], list)

    anthropic_payload = get_adapter("anthropic").compile(spec, SAMPLE_VENOUS_CASE)
    assert "Venous Board" in anthropic_payload["system"]
    assert len(anthropic_payload["messages"][0]["content"]) == 2


def test_optional_image_omitted_renders_cleanly() -> None:
    spec = PromptRegistry.load_default().get("openir:venous:varicose-vein-tot:v1.0.0")
    text_only_case = {k: v for k, v in SAMPLE_VENOUS_CASE.items() if k != "doppler_usg_image"}
    payload = get_adapter("medgemma").compile(spec, text_only_case)
    user_blocks = payload["messages"][1]["content"]
    assert len(user_blocks) == 1
    assert "<start_of_image>" not in user_blocks[0]["text"]


def test_missing_required_input_raises_error() -> None:
    spec = PromptRegistry.load_default().get("openir:venous:varicose-vein-tot:v1.0.0")
    with pytest.raises(MissingClinicalInputError):
        get_adapter("medgemma").compile(spec, {"ceap_grade": "C3"})
