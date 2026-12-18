"""Prompt registry for loading, validating, and semantically searching clinical prompt artifacts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import yaml

from ._paths import resolve_data_dir
from .models import ClinicalPromptSpec


class PromptRegistry:
    """Loads YAML clinical prompt specifications and provides ontology-aware retrieval."""

    def __init__(self, prompts_dir: str | Path) -> None:
        self.prompts_dir = Path(prompts_dir)
        if not self.prompts_dir.exists():
            raise FileNotFoundError(f"Prompts directory not found: {self.prompts_dir}")
        self.prompts: dict[str, ClinicalPromptSpec] = {}
        self.file_map: dict[str, Path] = {}
        self._load_all()

    @classmethod
    def load_default(cls) -> PromptRegistry:
        """Load the bundled clinical prompts library."""
        return cls(resolve_data_dir("prompts"))

    def _load_all(self) -> None:
        for path in sorted(self.prompts_dir.rglob("*.yaml")):
            with path.open("r", encoding="utf-8") as handle:
                raw = yaml.safe_load(handle)
            spec = ClinicalPromptSpec(**raw)
            if spec.id in self.prompts:
                raise ValueError(f"Duplicate prompt ID detected: {spec.id} ({path})")
            self.prompts[spec.id] = spec
            self.file_map[spec.id] = path

    def get(self, prompt_id: str) -> ClinicalPromptSpec:
        if prompt_id not in self.prompts:
            raise KeyError(f"Prompt ID '{prompt_id}' not found. Available: {self.list_ids()}")
        return self.prompts[prompt_id]

    def list_ids(self) -> list[str]:
        return sorted(self.prompts.keys())

    def all_specs(self) -> list[ClinicalPromptSpec]:
        return [self.prompts[pid] for pid in self.list_ids()]

    def search_by_code(self, code: str) -> list[ClinicalPromptSpec]:
        """Find prompts bound to a specific ICD-10, ICD-11, SNOMED CT, or RadLex code."""
        target = code.strip().lower()
        matches: list[ClinicalPromptSpec] = []
        for spec in self.all_specs():
            concepts = spec.ontology.conditions + spec.ontology.anatomy
            if any(c.code.lower() == target for concept in concepts for c in concept.coding):
                matches.append(spec)
        return matches

    def search_by_procedure(self, procedure_uri_or_name: str) -> list[ClinicalPromptSpec]:
        """Find prompts evaluating a given ontology procedure (e.g., 'VenaSeal' or 'ir:VenaSeal')."""
        needle = procedure_uri_or_name.lower()
        if not needle.startswith("ir:"):
            needle = f"ir:{needle}"
        return [
            spec
            for spec in self.all_specs()
            if any(p.lower() == needle for p in spec.ontology.procedures_evaluated)
        ]

    def search_by_strategy(self, strategy: str) -> list[ClinicalPromptSpec]:
        """Filter prompts by reasoning strategy (e.g., 'ir:TreeOfThoughts' or 'TreeOfThoughts')."""
        needle = strategy if strategy.startswith("ir:") else f"ir:{strategy}"
        return [spec for spec in self.all_specs() if spec.reasoning_strategy == needle]

    def search_by_domain(self, keyword: str) -> list[ClinicalPromptSpec]:
        needle = keyword.lower()
        return [
            spec
            for spec in self.all_specs()
            if needle in spec.clinical_domain.lower() or needle in spec.title.lower()
        ]

    def export_all_jsonld(self, output_path: str | Path | None = None) -> list[dict[str, Any]]:
        """Export the entire prompt catalog as W3C JSON-LD records."""
        records = [spec.to_jsonld() for spec in self.all_specs()]
        if output_path is not None:
            Path(output_path).write_text(json.dumps(records, indent=2), encoding="utf-8")
        return records
