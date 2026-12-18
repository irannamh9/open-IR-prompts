"""Model-agnostic compilers translating ClinicalPromptSpec into vendor/runtime payloads."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from jinja2 import StrictUndefined, Template

from .models import ClinicalPromptSpec


class MissingClinicalInputError(ValueError):
    """Raised when a required clinical input variable is omitted during compilation."""


class BaseAdapter(ABC):
    """Base class for model-specific prompt compilers."""

    def validate_inputs(self, spec: ClinicalPromptSpec, variables: dict[str, Any]) -> None:
        missing = [
            inp.name
            for inp in spec.inputs
            if inp.required and (inp.name not in variables or variables[inp.name] in (None, ""))
        ]
        if missing:
            raise MissingClinicalInputError(
                f"Prompt '{spec.id}' is missing required clinical input(s): {', '.join(missing)}"
            )

    def render_user_text(
        self,
        spec: ClinicalPromptSpec,
        variables: dict[str, Any],
        image_token: str,
    ) -> str:
        self.validate_inputs(spec, variables)

        # Provide explicit None defaults for optional inputs so Jinja2 conditionals work cleanly.
        render_ctx: dict[str, Any] = {inp.name: None for inp in spec.inputs}
        render_ctx.update(variables)

        def image_slot(name: str) -> str:
            return image_token if render_ctx.get(name) else ""

        template = Template(spec.messages.user_template, undefined=StrictUndefined)
        return template.render(**render_ctx, image_slot=image_slot).strip()

    @abstractmethod
    def compile(self, spec: ClinicalPromptSpec, variables: dict[str, Any]) -> Any:
        """Compile a ClinicalPromptSpec and case variables into a model-ready payload."""


class MedGemmaAdapter(BaseAdapter):
    """Compiles to MedGemma 1.5 multimodal Hugging Face / Transformers chat messages."""

    def compile(self, spec: ClinicalPromptSpec, variables: dict[str, Any]) -> dict[str, Any]:
        user_text = self.render_user_text(spec, variables, image_token="<start_of_image>")
        user_content: list[dict[str, Any]] = [{"type": "text", "text": user_text}]

        for inp in spec.inputs:
            if inp.type == "image" and variables.get(inp.name):
                user_content.append({"type": "image", "image": variables[inp.name]})

        return {
            "messages": [
                {"role": "system", "content": [{"type": "text", "text": spec.messages.system.strip()}]},
                {"role": "user", "content": user_content},
            ],
            "generation_config": {
                "temperature": spec.tripod_llm.recommended_inference.get("temperature", 0.2),
                "top_p": spec.tripod_llm.recommended_inference.get("top_p", 0.9),
            },
            "prompt_id": spec.id,
        }


class OpenAICompatibleAdapter(BaseAdapter):
    """Compiles to OpenAI, Azure OpenAI, vLLM, LM Studio, and Ollama chat-completions format."""

    def compile(self, spec: ClinicalPromptSpec, variables: dict[str, Any]) -> dict[str, Any]:
        user_text = self.render_user_text(spec, variables, image_token="[Attached Clinical Image]")
        images = [
            variables[inp.name]
            for inp in spec.inputs
            if inp.type == "image" and variables.get(inp.name)
        ]

        if images:
            user_content: Any = [{"type": "text", "text": user_text}]
            for img in images:
                user_content.append({"type": "image_url", "image_url": {"url": str(img)}})
        else:
            user_content = user_text

        payload: dict[str, Any] = {
            "messages": [
                {"role": "system", "content": spec.messages.system.strip()},
                {"role": "user", "content": user_content},
            ],
            "temperature": spec.tripod_llm.recommended_inference.get("temperature", 0.2),
            "top_p": spec.tripod_llm.recommended_inference.get("top_p", 0.9),
        }
        if spec.output_schema.get("format") == "json":
            payload["response_format"] = {"type": "json_object"}
        return payload


class AnthropicAdapter(BaseAdapter):
    """Compiles to Anthropic Messages API structure."""

    def compile(self, spec: ClinicalPromptSpec, variables: dict[str, Any]) -> dict[str, Any]:
        user_text = self.render_user_text(spec, variables, image_token="[Attached Clinical Image]")
        content: list[dict[str, Any]] = [{"type": "text", "text": user_text}]

        for inp in spec.inputs:
            if inp.type == "image" and variables.get(inp.name):
                content.append({
                    "type": "image",
                    "source": {"type": "url", "url": str(variables[inp.name])},
                })

        return {
            "system": spec.messages.system.strip(),
            "messages": [{"role": "user", "content": content}],
            "temperature": spec.tripod_llm.recommended_inference.get("temperature", 0.2),
        }


class HuggingFaceChatAdapter(BaseAdapter):
    """Compiles to standard text-only Hugging Face tokenizer.apply_chat_template list."""

    def compile(self, spec: ClinicalPromptSpec, variables: dict[str, Any]) -> list[dict[str, str]]:
        user_text = self.render_user_text(spec, variables, image_token="<image>")
        return [
            {"role": "system", "content": spec.messages.system.strip()},
            {"role": "user", "content": user_text},
        ]


ADAPTER_REGISTRY: dict[str, type[BaseAdapter]] = {
    "medgemma": MedGemmaAdapter,
    "openai": OpenAICompatibleAdapter,
    "vllm": OpenAICompatibleAdapter,
    "ollama": OpenAICompatibleAdapter,
    "anthropic": AnthropicAdapter,
    "huggingface": HuggingFaceChatAdapter,
}


def get_adapter(name: str) -> BaseAdapter:
    """Instantiate a prompt compiler adapter by short name."""
    key = name.strip().lower()
    if key not in ADAPTER_REGISTRY:
        raise ValueError(
            f"Unknown adapter '{name}'. Supported adapters: {', '.join(sorted(ADAPTER_REGISTRY))}"
        )
    return ADAPTER_REGISTRY[key]()
