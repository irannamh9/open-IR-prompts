"""Command-line interface for browsing, validating, querying, and compiling OpenIR prompts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import typer

from .adapters import get_adapter
from .ontology import IROntologyGraph
from .registry import PromptRegistry

DEFAULT_JSONLD_OUTPUT = Path("openir_prompts.jsonld")

app = typer.Typer(
    name="openir",
    help="OpenIR-Prompts CLI: Ontology-grounded, model-agnostic IR prompt engineering toolkit.",
    no_args_is_help=True,
)


@app.command("list")
def list_prompts(
    strategy: str | None = typer.Option(
        None, "--strategy", "-s", help="Filter by reasoning strategy"
    ),
    domain: str | None = typer.Option(
        None, "--domain", "-d", help="Filter by clinical domain keyword"
    ),
) -> None:
    """List all available clinical prompt specifications."""
    registry = PromptRegistry.load_default()
    specs = registry.all_specs()
    if strategy:
        specs = [s for s in specs if strategy.lower() in s.reasoning_strategy.lower()]
    if domain:
        specs = [s for s in specs if domain.lower() in s.clinical_domain.lower()]

    for spec in specs:
        typer.echo(f"{spec.id} | {spec.reasoning_strategy:<21} | {spec.title}")
    typer.echo(f"\nTotal: {len(specs)} prompt(s)")


@app.command("show")
def show_prompt(
    prompt_id: str = typer.Argument(
        ..., help="Prompt ID (e.g., openir:venous:varicose-vein-tot:v1.0.0)"
    ),
    jsonld: bool = typer.Option(False, "--jsonld", help="Output as W3C JSON-LD"),
) -> None:
    """Display metadata and input contract for a single prompt."""
    registry = PromptRegistry.load_default()
    spec = registry.get(prompt_id)
    if jsonld:
        typer.echo(json.dumps(spec.to_jsonld(), indent=2))
    else:
        typer.echo(json.dumps(spec.model_dump(), indent=2))


@app.command("search")
def search_prompts(
    code: str | None = typer.Option(
        None, "--code", "-c", help="ICD-10, ICD-11, SNOMED CT, or RadLex code"
    ),
    procedure: str | None = typer.Option(
        None, "--procedure", "-p", help="Ontology procedure (e.g., VenaSeal, DIPS)"
    ),
) -> None:
    """Semantically search prompts by clinical terminology code or ontology procedure."""
    registry = PromptRegistry.load_default()
    if code:
        matches = registry.search_by_code(code)
    elif procedure:
        matches = registry.search_by_procedure(procedure)
    else:
        raise typer.BadParameter("Provide either --code or --procedure.")

    if not matches:
        typer.echo("No matching prompts found.")
        raise typer.Exit(code=0)

    for spec in matches:
        typer.echo(f"{spec.id} — {spec.title}")


@app.command("compile")
def compile_prompt(
    prompt_id: str = typer.Argument(..., help="Prompt ID to compile"),
    adapter: str = typer.Option(
        "medgemma",
        "--adapter",
        "-a",
        help="medgemma | openai | vllm | ollama | anthropic | huggingface",
    ),
    vars_json: str = typer.Option(
        ..., "--vars-json", help="JSON string of clinical input variables"
    ),
) -> None:
    """Compile a prompt for a target LLM runtime."""
    registry = PromptRegistry.load_default()
    spec = registry.get(prompt_id)
    variables = json.loads(vars_json)
    payload = get_adapter(adapter).compile(spec, variables)
    typer.echo(json.dumps(payload, indent=2))


@app.command("ontology-query")
def ontology_query(
    procedure: str | None = typer.Option(
        None, "--procedure", "-p", help="Query contraindications for procedure"
    ),
    condition: str | None = typer.Option(
        None, "--condition", "-c", help="Query procedures treating condition"
    ),
) -> None:
    """Run semantic SPARQL queries against the bundled OpenIR Turtle ontology."""
    onto = IROntologyGraph.load_default()
    if procedure:
        contras = onto.get_contraindications(procedure)
        typer.echo(json.dumps({"procedure": procedure, "contraindications": contras}, indent=2))
    elif condition:
        procs = onto.get_procedures_for_condition(condition)
        typer.echo(json.dumps({"condition": condition, "procedures": procs}, indent=2))
    else:
        typer.echo(
            json.dumps(
                {
                    "triples": onto.triple_count(),
                    "conditions": onto.list_conditions(),
                    "procedures": onto.list_procedures(),
                },
                indent=2,
            )
        )


@app.command("validate")
def validate_all() -> None:
    """Validate all YAML prompts and the OWL/Turtle ontology."""
    registry = PromptRegistry.load_default()
    onto = IROntologyGraph.load_default()
    typer.echo(
        f"OK: Loaded {len(registry.prompts)} valid clinical prompt(s) and "
        f"{onto.triple_count()} ontology RDF triples."
    )


@app.command("export-jsonld")
def export_jsonld(
    output: Annotated[
        Path,
        typer.Option("--output", "-o", help="Destination JSON-LD file"),
    ] = DEFAULT_JSONLD_OUTPUT,
) -> None:
    """Export the complete prompt catalog to a W3C JSON-LD file."""
    registry = PromptRegistry.load_default()
    records = registry.export_all_jsonld(output)
    typer.echo(f"Exported {len(records)} clinical prompt(s) to {output}")