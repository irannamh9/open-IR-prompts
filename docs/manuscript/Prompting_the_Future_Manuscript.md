# PROMPTING THE FUTURE
## An Ontology-Driven Clinical Prompt Handbook for Interventional Radiology

**Authored by:** Dr. Iranna M H, MBBS, MD, FVIR  
Assistant Professor, Department of Interventional Radiology  
Jawaharlal Nehru Medical College (JNMC), KAHER, Belagavi, India

**Foreword by:** Dr. Deepashree T, MBBS, MD, PDCC, EBIR  
Consultant Interventional Radiologist  
Rela Institute and Medical Centre, Chennai, India

---

## Overview

This companion manuscript accompanies the `openir-prompts` Python package and W3C OWL/Turtle clinical ontology (`ontology/ir_clinical_ontology.ttl`). All 12 clinical prompt specifications—spanning venous care (EVLA/RFA/VenaSeal, iliofemoral DVT, post-thrombectomy emergencies, varicocele), hepatobiliary interventions (DIPS), arterial procedures (CO2 angiography, UAE), percutaneous thermal ablation (thyroid laser ablation, MWA), vascular anomalies (ISSVA 2018), and hands-free MedASR sterile-suite voice workflows—are stored in machine-validated YAML under `prompts/`.

## Quick Reference: Included Prompt IDs

1. `openir:venous:varicose-vein-tot:v1.0.0` — Comprehensive Venous OPD Consultation (EVLA vs. RFA vs. VenaSeal)
2. `openir:venous:iliofemoral-dvt-fewshot:v1.0.0` — Iliofemoral DVT Triage (Few-Shot)
3. `openir:venous:post-thrombectomy-complication-cot:v1.0.0` — Acute Post-Thrombectomy Complication Analysis (CoT)
4. `openir:venous:varicocele-embolization-tot:v1.0.0` — Recurrent Grade III Varicocele Embolization Strategy (ToT)
5. `openir:hepatobiliary:dips-planning-cot:v1.0.0` — Budd-Chiari Syndrome DIPS Trajectory Planning (CoT)
6. `openir:arterial:co2-angiography-zeroshot:v1.0.0` — CO2 Angiography Interpretation in CKD Stage 4 (Zero-Shot)
7. `openir:arterial:uae-safety-check-zeroshot:v1.0.0` — Uterine Artery Embolization Pre-Procedural Safety Check
8. `openir:oncology_ablation:thyroid-laser-ablation-note:v1.0.0` — Thyroid Nodule Laser Ablation Procedure Note
9. `openir:oncology_ablation:microwave-ablation-zone-fewshot:v1.0.0` — Microwave Ablation Zone Estimation (Few-Shot)
10. `openir:vascular_anomalies:issva-grading-json:v1.0.0` — ISSVA 2018 Vascular Malformation Classification
11. `openir:voice_medasr:procedural-logger-cot:v1.0.0` — MedASR Hands-Free Procedural & Inventory Logger
12. `openir:voice_medasr:who-safety-timeout:v1.0.0` — MedASR Voice-Verified WHO Surgical Safety Timeout
