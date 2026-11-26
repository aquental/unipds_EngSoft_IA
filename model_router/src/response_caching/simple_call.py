import hashlib
from dataclasses import dataclass
from types import SimpleNamespace

from openai import OpenAI

MODEL = "gpt-5.6-luna"

INPUT_RATE = 1.00 / 1_000_000
CACHE_WRITE_RATE = 1.25 / 1_000_000
CACHED_INPUT_RATE = 0.10 / 1_000_000
OUTPUT_RATE = 6.00 / 1_000_000

client = OpenAI()


@dataclass
class CacheEntry:
    text: str
    original_cost: float


@dataclass
class Result:
    text: str
    request_cost: float
    cache_hit: bool


def call_cost(usage) -> float:
    details = usage.input_tokens_details

    cached = getattr(details, "cached_tokens", 0) or 0
    cache_write = getattr(details, "cache_write_tokens", 0) or 0

    # Defensive guard: an unexpected usage shape should not produce a
    # negative count that silently reduces the computed cost.
    fresh = max(0, usage.input_tokens - cached - cache_write)

    return (
        fresh * INPUT_RATE
        + cache_write * CACHE_WRITE_RATE
        + cached * CACHED_INPUT_RATE
        + usage.output_tokens * OUTPUT_RATE
    )


def cache_key(model: str, prompt: str) -> str:
    raw = f"{model}\0{prompt}".encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


workload = [
    "What is a database index?",
    "Explain horizontal scaling in one sentence.",
    "What is a database index?",
    "What is a database index?",
    "Explain horizontal scaling in one sentence.",
]

sample_usage = SimpleNamespace(
    input_tokens=1000,
    output_tokens=50,
    input_tokens_details=SimpleNamespace(
        cached_tokens=200,
        cache_write_tokens=300,
    ),
)

print(f"Sample call cost: ${call_cost(sample_usage):.6f}")