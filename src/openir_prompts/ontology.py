"""RDF/OWL Turtle ontology loader and SPARQL semantic query engine for Interventional Radiology."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from rdflib import RDF, RDFS, Graph, Namespace

from ._paths import resolve_data_dir

IR = Namespace("https://w3id.org/openir-prompts/ontology#")


class IROntologyGraph:
    """Loads the OpenIR Turtle ontology and exposes semantic clinical queries."""

    def __init__(self, ttl_path: str | Path) -> None:
        self.ttl_path = Path(ttl_path)
        if not self.ttl_path.exists():
            raise FileNotFoundError(f"Ontology file not found: {self.ttl_path}")
        self.graph = Graph()
        self.graph.parse(str(self.ttl_path), format="turtle")

    @classmethod
    def load_default(cls) -> IROntologyGraph:
        """Load the bundled `ir_clinical_ontology.ttl` ontology."""
        onto_dir = resolve_data_dir("ontology")
        return cls(onto_dir / "ir_clinical_ontology.ttl")

    def _local_name(self, uri: Any) -> str:
        text = str(uri)
        if "#" in text:
            return text.split("#")[-1]
        return text.rstrip("/").split("/")[-1]

    def get_label(self, local_name: str) -> str:
        """Return human-readable rdfs:label for an IR ontology entity."""
        node = IR[local_name]
        for label in self.graph.objects(node, RDFS.label):
            return str(label)
        return local_name

    def get_contraindications(self, procedure_local_name: str) -> list[dict[str, str]]:
        """Query formal contraindications linked to an IR procedure (e.g., 'VenaSeal', 'EVLA')."""
        query = f"""
        PREFIX ir: <https://w3id.org/openir-prompts/ontology#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?contra ?label WHERE {{
            ir:{procedure_local_name} ir:hasContraindication ?contra .
            OPTIONAL {{ ?contra rdfs:label ?label . }}
        }}
        """
        results = []
        for row in self.graph.query(query):
            code = self._local_name(row.contra)
            label = str(row.label) if row.label else code
            results.append({"id": code, "label": label})
        return sorted(results, key=lambda x: x["id"])

    def get_procedures_for_condition(self, condition_local_name: str) -> list[dict[str, str]]:
        """Return all IR procedures semantically linked to a clinical condition."""
        query = f"""
        PREFIX ir: <https://w3id.org/openir-prompts/ontology#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?proc ?label WHERE {{
            ?proc ir:treatsCondition ir:{condition_local_name} .
            OPTIONAL {{ ?proc rdfs:label ?label . }}
        }}
        """
        results = []
        for row in self.graph.query(query):
            code = self._local_name(row.proc)
            label = str(row.label) if row.label else code
            results.append({"id": code, "label": label})
        return sorted(results, key=lambda x: x["id"])

    def list_procedures(self) -> list[str]:
        """List all declared IR procedure individuals (including subclasses of ir:IRProcedure)."""
        query = """
        PREFIX ir: <https://w3id.org/openir-prompts/ontology#>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT DISTINCT ?proc WHERE {
            ?cls rdfs:subClassOf* ir:IRProcedure .
            ?proc a ?cls .
        }
        """
        return sorted({self._local_name(row.proc) for row in self.graph.query(query)})

    def list_conditions(self) -> list[str]:
        """List all declared ir:ClinicalCondition individuals."""
        return sorted(
            {self._local_name(s) for s in self.graph.subjects(RDF.type, IR.ClinicalCondition)}
        )

    def triple_count(self) -> int:
        return len(self.graph)
