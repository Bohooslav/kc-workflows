"""KC extraction workflow.

Generates generalized knowledge components (KCs) from assessment items with a
single fresh-context model call. The prompt and the items are both inputs, so
the workflow is subject-agnostic: it never hard-codes a curriculum, a dataset,
or a prompt.
"""

from datetime import timedelta
from typing import Any

import mistralai.workflows as workflows
from mistralai.workflows import Depends
from mistralai.workflows.client import get_mistral_client
from pydantic import BaseModel, Field


class KCExtractionInput(BaseModel):
    """Input schema for the kc-extraction workflow."""

    prompt: str = Field(description="Instructions the model must follow to extract KCs.")
    items: list[str] = Field(description="Assessment items as text, one per item.")
    model: str = Field(default="mistral-large-latest", description="Model used for the generation.")
    temperature: float = Field(default=0.0, description="Sampling temperature.")


def _content_to_text(content: Any) -> str:
    """Return plain text from a completion content that may be a string or a
    list of content blocks (e.g. reasoning models that include thinking blocks)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
                continue
            if isinstance(block, dict):
                if block.get("type") == "text" and isinstance(block.get("text"), str):
                    parts.append(block["text"])
                continue
            text = getattr(block, "text", None)
            block_type = getattr(block, "type", None)
            if isinstance(text, str) and block_type in (None, "text"):
                parts.append(text)
        return "\n".join(p for p in parts if p)
    return str(content)


@workflows.activity(
    start_to_close_timeout=timedelta(minutes=15),
    retry_policy_max_attempts=2,
    retry_policy_backoff_coefficient=2.0,
)
async def generate_kcs(
    prompt: str,
    items: list[str],
    model: str,
    temperature: float,
    client=Depends(get_mistral_client),
) -> str:
    """Call the model once with the prompt and the items, and return the raw model output."""
    items_text = "\n\n".join("---\n" + item.strip() for item in items)
    response = await client.chat.complete_async(
        model=model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": prompt},
            {"role": "user", "content": "ASSESSMENT ITEMS:\n\n" + items_text},
        ],
    )
    return _content_to_text(response.choices[0].message.content)


@workflows.workflow.define(name="kc-extraction")
class KCExtractionWorkflow:
    """Extract generalized knowledge components from assessment items."""

    @workflows.workflow.entrypoint
    async def run(self, input: KCExtractionInput) -> str:
        return await generate_kcs(
            input.prompt, input.items, input.model, input.temperature
        )
