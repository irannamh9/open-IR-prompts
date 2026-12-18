"""OpenIR-Prompts: Ontology-grounded, TRIPOD-LLM compliant clinical prompt library for IR."""

from .adapters import (
    AnthropicAdapter,
    BaseAdapter,
    HuggingFaceChatAdapter,
    MedGemmaAdapter,
    OpenAICompatibleAdapter,
    get_adapter,
)
from .evaluator import ClinicalEvaluator, EvaluationReport
from .models import (
    ClinicalPromptSpec,
    CodeableConcept,
    Coding,
    InputParameter,
    OntologyMetadata,
    PromptMessages,
    RubricCriterion,
    TripodLLMMetadata,
)
from .ontology import IROntologyGraph
from .registry import PromptRegistry

__version__ = "0.1.0"

__all__ = [
    "AnthropicAdapter",
    "BaseAdapter",
    "ClinicalEvaluator",
    "ClinicalPromptSpec",
    "CodeableConcept",
    "Coding",
    "EvaluationReport",
    "HuggingFaceChatAdapter",
    "IROntologyGraph",
    "InputParameter",
    "MedGemmaAdapter",
    "OntologyMetadata",
    "OpenAICompatibleAdapter",
    "PromptMessages",
    "PromptRegistry",
    "RubricCriterion",
    "TripodLLMMetadata",
    "__version__",
    "get_adapter",
]
