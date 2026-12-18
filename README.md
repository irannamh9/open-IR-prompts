# openir-prompts

**An Ontology-Grounded, TRIPOD-LLM Compliant, Model-Agnostic Clinical Prompt Library for Interventional Radiology**

[![License: Apache-2.0](https://img.shields.io/badge/Code_License-Apache_2.0-blue.svg)](LICENSE)
[![License: CC BY 4.0](https://img.shields.io/badge/Prompts_License-CC_BY_4.0-lightgrey.svg)](LICENSE-PROMPTS)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/downloads/)

`openir-prompts` decouples clinical Interventional Radiology (IR) reasoning from model-specific prompt syntax. Every prompt is authored as a structured YAML clinical artifact grounded in **W3C OWL/RDF (Turtle)**, **SNOMED CT**, **RadLex**, **ICD-10**, **ICD-11**, and **HL7 FHIR R4 `CodeableConcept`** bindings, aligned with **TRIPOD-LLM** reporting standards.

At runtime, built-in adapters compile the exact same clinical prompt into native payloads for **MedGemma 1.5**, **OpenAI / vLLM / Ollama**, **Anthropic Claude**, or **Hugging Face** chat pipelines.

---

## Key Features

- **Formal IR Clinical Ontology (`ontology/ir_clinical_ontology.ttl`)**: Connects clinical conditions, anatomical structures, IR procedures (EVLA, RFA, VenaSeal, DIPS, UAE, mechanical thrombectomy, microwave/laser ablation), contraindications, and reasoning strategies (`ZeroShot`, `FewShot`, `ChainOfThought`, `TreeOfThoughts`).
- **12 Validated IR & MedASR Prompts (`prompts/`)**: Covering venous care, hepatobiliary shunts, arterial interventions, oncology ablation, vascular anomalies (ISSVA 2018), and sterile-suite MedASR voice workflows.
- **Model-Agnostic Compilers (`openir_prompts.adapters`)**: Switch cleanly between local quantized MedGemma 1.5 4B, vLLM, Ollama, OpenAI, and Anthropic without rewriting clinical logic.
- **Clinical Safety & Inter-Rater Evaluator (`openir_prompts.evaluator`)**: Weighted rubric scoring with mandatory clinical safety floor gating and Cohen's kappa ($\kappa$) inter-rater agreement calculation.
- **JSON-LD & FHIR Export**: Export any prompt specification to W3C JSON-LD for reproducible research supplements and biomedical knowledge graphs.

---

## Quick Installation

```bash
git clone https://github.com/irannamh9/openir-prompts.git
cd openir-prompts
pip install -e ".[dev]"
```

Run the test suite:

```bash
pytest
```

---

## Python Quickstart

```python
from openir_prompts import (
    PromptRegistry,
    IROntologyGraph,
    get_adapter,
    ClinicalEvaluator,
)

# 1. Load bundled registry and OWL/Turtle ontology
registry = PromptRegistry.load_default()
onto = IROntologyGraph.load_default()

# 2. Semantic lookup by ICD-11 code (BD74.10: Varicose veins of lower extremities)
matches = registry.search_by_code("BD74.10")
spec = matches[0]

# 3. Query formal contraindications from the IR ontology
print("VenaSeal contraindications:", onto.get_contraindications("VenaSeal"))

# 4. Compile the same clinical artifact for MedGemma 1.5 and OpenAI/vLLM
case_data = {
    "patient_summary": "34F teacher, prolonged standing, severe needle phobia, no allergies.",
    "ceap_grade": "C3",
    "doppler_findings": "GSV diameter 8.5 mm, straight segment, reflux 3.5 s, depth 1.2 cm from skin, no DVT.",
    "doppler_usg_image": "/path/to/gsv_doppler.png",
}

medgemma_payload = get_adapter("medgemma").compile(spec, case_data)
vllm_payload = get_adapter("openai").compile(spec, case_data)

# 5. Export TRIPOD-LLM + Ontology metadata as JSON-LD
jsonld = spec.to_jsonld()
```

---

## CLI Usage

```bash
# List all clinical prompts
openir list

# Validate all YAML prompts against Pydantic models & JSON Schema
openir validate

# Search prompts semantically by ICD-10 / ICD-11 / SNOMED CT / RadLex code
openir search --code BD74.10

# Query the IR Turtle ontology for procedure contraindications
openir ontology-query --procedure VenaSeal

# Compile a prompt for MedGemma or OpenAI/vLLM from a JSON case file
openir compile openir:venous:varicose-vein-tot:v1.0.0 --adapter medgemma --vars-json '{"patient_summary":"34F needle-phobic","ceap_grade":"C3","doppler_findings":"GSV 8.5mm, reflux 3.5s, depth 1.2cm"}'
```

---

## Clinical Safety & Governance Disclaimer

All prompts, ontologies, and evaluation rubrics in `openir-prompts` are designed strictly for **research, education, and human-in-the-loop clinical decision support**. They are **not** a certified medical device (SaMD). Every AI-generated output must be independently reviewed and verified by a licensed physician before clinical use, in compliance with institutional ethics and applicable healthcare data protection regulations (e.g., ICMR Ethical Guidelines, India DPDP Act).

## Citation

**If you use open-ir-prompts or its clinical ontology in your research, please cite it as below.**

Title: "Open-IR-Prompts: An Ontology-Grounded, TRIPOD-LLM Compliant Clinical Prompt Library for Interventional Radiology"
version: 0.1.0
date-released: 2026-12-18
authors:
family-names: "Mallappa Hittalamani"
given-names: "Iranna"
Affiliation: "Department of Interventional Radiology, Jawaharlal Nehru Medical College (JNMC), KAHER, Belagavi, India"
license: "Apache-2.0"
repository-code: "https://github.com/irannamh9/open-IR-prompts";

keywords:
  - Interventional Radiology
  - Clinical Prompt Engineering
  - Medical Ontology
  - SNOMED CT
  - RadLex
  - HL7 FHIR
  - TRIPOD-LLM
  - MedGemma


Alternatively, Please cite this repository using the metadata in `CITATION.cff`.

**Author:** Dr. Iranna Mallappa Hittalamani, MBBS, MD, FVIR — Assistant Professor, Department of Interventional Radiology, Jawaharlal Nehru Medical College (JNMC), KAHER, Belagavi, India.
