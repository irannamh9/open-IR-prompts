"""Pydantic v2 data models for FHIR-aligned, TRIPOD-LLM compliant clinical prompts."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator


class Coding(BaseModel):
    """HL7 FHIR-aligned terminology coding entry (SNOMED CT, RadLex, ICD-10/11)."""

    system: str = Field(..., description="Canonical terminology system URI")
    code: str = Field(..., min_length=1)
    display: str | None = None


class CodeableConcept(BaseModel):
    """HL7 FHIR-aligned CodeableConcept for semantic clinical interoperability."""

    display: str
    coding: list[Coding] = Field(..., min_length=1)


class OntologyMetadata(BaseModel):
    """Semantic links connecting a prompt specification to the IR knowledge graph."""

    uri: str
    conditions: list[CodeableConcept] = Field(default_factory=list)
    anatomy: list[CodeableConcept] = Field(default_factory=list)
    procedures_evaluated: list[str] = Field(default_factory=list)
    clinical_frameworks: list[str] = Field(default_factory=list)


class TripodLLMMetadata(BaseModel):
    """Reporting fields aligned with TRIPOD-LLM (Gallifant et al., Nature Medicine 2025)."""

    study_task_category: Literal[
        "clinical_decision_support",
        "documentation",
        "classification",
        "information_extraction",
        "procedural_planning",
    ]
    intended_users: list[str] = Field(..., min_length=1)
    clinical_setting: str
    autonomy_level: Literal["human_in_the_loop_advisory", "research_only"] = (
        "human_in_the_loop_advisory"
    )
    recommended_inference: dict[str, Any] = Field(default_factory=dict)
    provenance: dict[str, Any] = Field(default_factory=dict)


class InputParameter(BaseModel):
    """Typed input contract mapped to FHIR resources and multimodal slots."""

    name: str
    type: Literal["text", "string", "number", "image", "dicom_series", "audio_transcript"]
    fhir_resource: str | None = None
    required: bool = True
    description: str = ""
    example: Any | None = None


class RubricCriterion(BaseModel):
    """Weighted clinical evaluation rubric metric."""

    metric: str
    weight: float = Field(..., ge=0.0, le=1.0)
    scale: str = "1-5"


class PromptMessages(BaseModel):
    """Model-agnostic system instructions and Jinja2 user prompt template."""

    system: str = Field(..., min_length=20)
    user_template: str = Field(..., min_length=20)


class ClinicalPromptSpec(BaseModel):
    """Canonical model-agnostic clinical prompt specification."""

    id: str = Field(..., pattern=r"^openir:[a-z0-9_-]+:[a-z0-9_-]+:v[0-9]+\.[0-9]+\.[0-9]+$")
    schema_version: str
    title: str = Field(..., min_length=5)
    clinical_domain: str
    reasoning_strategy: Literal[
        "ir:ZeroShot",
        "ir:FewShot",
        "ir:ChainOfThought",
        "ir:TreeOfThoughts",
        "ir:StructuredTemplate",
    ]
    ontology: OntologyMetadata
    tripod_llm: TripodLLMMetadata
    inputs: list[InputParameter] = Field(..., min_length=1)
    messages: PromptMessages
    output_schema: dict[str, Any] = Field(default_factory=dict)
    evaluation_rubric: list[RubricCriterion] = Field(default_factory=list)

    @field_validator("evaluation_rubric")
    @classmethod
    def check_rubric_weights(cls, criteria: list[RubricCriterion]) -> list[RubricCriterion]:
        if criteria:
            total = round(sum(c.weight for c in criteria), 4)
            if abs(total - 1.0) > 1e-3:
                raise ValueError(f"Evaluation rubric weights must sum to 1.0 (got {total}).")
        return criteria

    def required_input_names(self) -> list[str]:
        return [inp.name for inp in self.inputs if inp.required]

    def to_jsonld(self) -> dict[str, Any]:
        """Export prompt specification as W3C JSON-LD for reproducible research supplements."""
        data = self.model_dump()
        data["@context"] = {
            "ir": "https://w3id.org/openir-prompts/ontology#",
            "sct": "http://snomed.info/id/",
            "radlex": "http://www.radlex.org/RID/",
            "icd10": "http://hl7.org/fhir/sid/icd-10/",
            "icd11": "http://id.who.int/icd/release/11/mms/",
            "fhir": "http://hl7.org/fhir/",
            "schema": "https://schema.org/",
        }
        data["@id"] = self.ontology.uri
        data["@type"] = "ir:ClinicalPrompt"
        return data
