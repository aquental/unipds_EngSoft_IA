import hashlib
from dataclasses import dataclass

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


class ResponseCache:
    def __init__(self):
        self.entries = {}
        self.hits = 0
        self.misses = 0
        self.estimated_savings = 0.0

    def generate(self, prompt: str) -> Result:
        key = cache_key(MODEL, prompt)

        if key in self.entries:
            entry = self.entries[key]
            self.hits += 1
            self.estimated_savings += entry.original_cost
            return Result(
                text=entry.text,
                request_cost=0.0,
                cache_hit=True,
            )

        response = client.responses.create(
            model=MODEL,
            input=prompt,
        )
        cost = call_cost(response.usage)

        self.entries[key] = CacheEntry(
            text=response.output_text,
            original_cost=cost,
        )
        self.misses += 1

        return Result(
            text=response.output_text,
            request_cost=cost,
            cache_hit=False,
        )


workload = [
    "What is a database index?",
    "Explain horizontal scaling in one sentence.",
    "What is a database index?",
    "What is a database index?",
    "Explain horizontal scaling in one sentence.",
]

cache = ResponseCache()
actual_spend = 0.0

for prompt in workload:
    result = cache.generate(prompt)
    actual_spend += result.request_cost
    status = "HIT" if result.cache_hit else "MISS"
    print(f"{status} ${result.request_cost:.6f}  {prompt}")

print(f"API calls made: {cache.misses}")
print(f"API calls avoided: {cache.hits}")
print(f"Actual spend: ${actual_spend:.6f}")
print(f"Estimated cost saved: ${cache.estimated_savings:.6f}")