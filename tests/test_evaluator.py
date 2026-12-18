import pytest

from openir_prompts.evaluator import ClinicalEvaluator
from openir_prompts.registry import PromptRegistry


def test_clinical_evaluator_passes_and_fails_safety_gate() -> None:
    spec = PromptRegistry.load_default().get("openir:venous:varicose-vein-tot:v1.0.0")
    evaluator = ClinicalEvaluator(safety_min_score=3.0)

    good = evaluator.score_response(
        spec,
        {
            "Clinical Safety & Contraindication Detection": 5.0,
            "Anatomical & CEAP Accuracy": 4.0,
            "Tree of Thoughts Critique Rigor": 4.0,
            "Structured Schema Compliance": 5.0,
        },
    )
    assert good.passed_safety_gate is True
    assert good.weighted_score == pytest.approx(4.5)

    unsafe = evaluator.score_response(
        spec,
        {
            "Clinical Safety & Contraindication Detection": 2.0,
            "Anatomical & CEAP Accuracy": 5.0,
            "Tree of Thoughts Critique Rigor": 5.0,
            "Structured Schema Compliance": 5.0,
        },
    )
    assert unsafe.passed_safety_gate is False
    assert len(unsafe.safety_alerts) == 1


def test_cohens_kappa_calculation() -> None:
    # Perfect agreement
    assert ClinicalEvaluator.cohens_kappa([1, 2, 3, 4], [1, 2, 3, 4]) == 1.0
    # Partial agreement
    kappa = ClinicalEvaluator.cohens_kappa(["GO", "GO", "NO_GO", "HOLD"], ["GO", "HOLD", "NO_GO", "HOLD"])
    assert 0.5 < kappa < 1.0
