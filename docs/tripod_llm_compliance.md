# TRIPOD-LLM Compliance Mapping for `openir-prompts`

This document maps `openir-prompts` YAML metadata and Python modules to core reporting recommendations in **TRIPOD-LLM** (Gallifant et al., *Nature Medicine*, 2025) to support peer-reviewed publications in Interventional Radiology AI.

| TRIPOD-LLM Domain | Package Artifact / Field | Implementation Detail |
| :--- | :--- | :--- |
| **Task Taxonomy** | `tripod_llm.study_task_category` | Standardized enum (`clinical_decision_support`, `documentation`, `classification`, `information_extraction`, `procedural_planning`). |
| **Target Users & Setting** | `tripod_llm.intended_users`, `clinical_setting` | Explicitly documents OPD, Cath Lab, or ICU deployment scope. |
| **Human Oversight / Autonomy** | `tripod_llm.autonomy_level` | Restricted to `human_in_the_loop_advisory` or `research_only`. |
| **Prompt Versioning & Provenance** | `id` (semantic version), `tripod_llm.provenance` | Immutable versioned ID (`openir:<domain>:<slug>:vX.Y.Z`) plus clinical author/reviewer metadata. |
| **Inference Reproducibility** | `tripod_llm.recommended_inference` | Captures temperature, `top_p`, and deterministic seeds propagated automatically by adapters. |
| **Semantic & Clinical Grounding** | `ontology` + `ir_clinical_ontology.ttl` | FHIR R4 `CodeableConcept` bindings to SNOMED CT, RadLex, ICD-10, and ICD-11. |
| **Evaluation & Safety Gating** | `evaluation_rubric` + `ClinicalEvaluator` | Weighted multi-criteria clinical rubric with mandatory safety floor gate and Cohen's kappa inter-rater calculation. |
