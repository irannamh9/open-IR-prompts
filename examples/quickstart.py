"""End-to-end demonstration of openir-prompts across ontology, adapters, and evaluation."""

import json

from openir_prompts import ClinicalEvaluator, IROntologyGraph, PromptRegistry, get_adapter


def main() -> None:
    registry = PromptRegistry.load_default()
    onto = IROntologyGraph.load_default()

    print(f"Loaded {len(registry.list_ids())} clinical prompts and {onto.triple_count()} ontology triples.")

    # Semantic search by ICD-11 code for lower limb varicose veins
    varicose_spec = registry.search_by_code("BD74.10")[0]
    print(f"\nMatched Prompt: {varicose_spec.id} — {varicose_spec.title}")

    # Query formal contraindications from Turtle ontology
    print("VenaSeal Contraindications:", onto.get_contraindications("VenaSeal"))
    print("EVLA Contraindications:", onto.get_contraindications("EVLA"))

    case = {
        "patient_summary": "34F teacher, prolonged standing, severe needle phobia, no allergies.",
        "ceap_grade": "C3",
        "doppler_findings": "GSV diameter 8.5 mm, straight segment, reflux 3.5 s, depth 1.2 cm from skin, no DVT.",
        "doppler_usg_image": "https://hospital-pacs.local/study/001/gsv_doppler.png",
    }

    medgemma_payload = get_adapter("medgemma").compile(varicose_spec, case)
    openai_payload = get_adapter("openai").compile(varicose_spec, case)

    print("\n--- MedGemma 1.5 Compiled Payload (excerpt) ---")
    print(json.dumps(medgemma_payload["generation_config"], indent=2))
    print("User content blocks:", len(medgemma_payload["messages"][1]["content"]))

    print("\n--- OpenAI / vLLM Compiled Payload (excerpt) ---")
    print("Response format:", openai_payload.get("response_format"))

    # Evaluate a hypothetical model output using the prompt's clinical rubric
    evaluator = ClinicalEvaluator(safety_min_score=3.0)
    report = evaluator.score_response(
        varicose_spec,
        {
            "Clinical Safety & Contraindication Detection": 5.0,
            "Anatomical & CEAP Accuracy": 4.5,
            "Tree of Thoughts Critique Rigor": 4.0,
            "Structured Schema Compliance": 5.0,
        },
    )
    print(f"\nClinical Evaluation: {report.weighted_score}/5.0 ({report.percentage}%) | Safety Gate Passed: {report.passed_safety_gate}")


if __name__ == "__main__":
    main()
