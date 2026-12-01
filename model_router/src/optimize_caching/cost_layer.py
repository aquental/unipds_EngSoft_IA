from dataclasses import dataclass

# Per-token rates for every approved model, in one place.
PRICING = {
    "gpt-5.6-luna": {
        "input": 1.00 / 1_000_000,
        "cache_write": 1.25 / 1_000_000,
        "cached_input": 0.10 / 1_000_000,
        "output": 6.00 / 1_000_000,
    },
    "gpt-5.6-sol": {
        "input": 5.00 / 1_000_000,
        "cache_write": 6.25 / 1_000_000,
        "cached_input": 0.50 / 1_000_000,
        "output": 30.00 / 1_000_000,
    },
}


@dataclass
class Completion:
    text: str
    model: str
    input_tokens: int
    cache_write_tokens: int
    cached_input_tokens: int
    output_tokens: int
    reasoning_tokens: int
    cost: float
    status: str = "completed"
    chat_id: str = ""
    turn: int = 0


def price_for(model: str) -> dict:
    if model not in PRICING:
        raise KeyError(f"No pricing configured for model: {model}")
    return PRICING[model]


def calculate_cost(
    input_tokens: int,
    cache_write_tokens: int,
    cached_input_tokens: int,
    output_tokens: int,
    rates: dict,
) -> float:
    fresh_input_tokens = max(
        0, input_tokens - cache_write_tokens - cached_input_tokens
    )

    # Reasoning tokens are already included in output_tokens.
    return (
        fresh_input_tokens * rates["input"]
        + cache_write_tokens * rates["cache_write"]
        + cached_input_tokens * rates["cached_input"]
        + output_tokens * rates["output"]
    )


def completion_from_response(
    response,
    model: str,
    chat_id: str,
    turn: int,
) -> Completion:
    usage = response.usage
    details = usage.input_tokens_details

    # Not every deployment reports cache writes, so default the fields to zero.
    cached_input = getattr(details, "cached_tokens", 0) or 0
    cache_write = getattr(details, "cache_write_tokens", 0) or 0
    reasoning = getattr(usage.output_tokens_details, "reasoning_tokens", 0) or 0

    return Completion(
        text=response.output_text,
        model=model,
        input_tokens=usage.input_tokens,
        cache_write_tokens=cache_write,
        cached_input_tokens=cached_input,
        output_tokens=usage.output_tokens,
        reasoning_tokens=reasoning,
        cost=calculate_cost(
            input_tokens=usage.input_tokens,
            cache_write_tokens=cache_write,
            cached_input_tokens=cached_input,
            output_tokens=usage.output_tokens,
            rates=price_for(model),
        ),
        status=response.status or "completed",
        chat_id=chat_id,
        turn=turn,
    )


def meter_for(completions: list[Completion]) -> dict:
    """Summarize the calls behind one reply into the JSON meter the reply carries."""
    models = {}
    for completion in completions:
        models[completion.model] = models.get(completion.model, 0) + 1

    return {
        "calls": len(completions),
        "models": models,
        "input_tokens": sum(c.input_tokens for c in completions),
        "cached_input_tokens": sum(c.cached_input_tokens for c in completions),
        "cache_write_tokens": sum(c.cache_write_tokens for c in completions),
        "output_tokens": sum(c.output_tokens for c in completions),
        "reasoning_tokens": sum(c.reasoning_tokens for c in completions),
        "cost": sum(c.cost for c in completions),
    }