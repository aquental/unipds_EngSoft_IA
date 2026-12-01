import json
from collections import defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from optimize_caching.cost_layer import Completion

LOG_PATH = Path("spend.jsonl")


def log_completion(completion: Completion) -> None:
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **asdict(completion),
    }
    record.pop("text")  # Keep the log about spend, not content.

    with LOG_PATH.open("a") as file:
        file.write(json.dumps(record) + "\n")


def reset_log() -> None:
    LOG_PATH.write_text("")


def load_records() -> list[dict]:
    if not LOG_PATH.exists():
        return []

    with LOG_PATH.open() as file:
        return [json.loads(line) for line in file if line.strip()]


def summarize(records: list[dict]) -> dict:
    if not records:
        return {
            "calls": 0,
            "cost": 0.0,
            "cost_per_call": 0.0,
            "calls_by_model": {},
            "cost_by_model": {},
            "input_tokens": 0,
            "cached_input_tokens": 0,
            "cache_write_tokens": 0,
            "output_tokens": 0,
            "reasoning_tokens": 0,
            "average_input_by_turn": {},
            "most_expensive": None,
        }

    cost_by_model = defaultdict(float)
    calls_by_model = defaultdict(int)
    input_by_turn = defaultdict(list)

    input_tokens = cached_input_tokens = cache_write_tokens = 0
    output_tokens = reasoning_tokens = 0

    for record in records:
        cost_by_model[record["model"]] += record["cost"]
        calls_by_model[record["model"]] += 1
        input_by_turn[record["turn"]].append(record["input_tokens"])

        input_tokens += record.get("input_tokens", 0)
        cached_input_tokens += record.get("cached_input_tokens", 0)
        cache_write_tokens += record.get("cache_write_tokens", 0)
        output_tokens += record.get("output_tokens", 0)
        reasoning_tokens += record.get("reasoning_tokens", 0)

    calls = len(records)
    cost = sum(r["cost"] for r in records)
    cost_per_call = cost / calls

    average_input_by_turn = {
        turn: round(sum(tokens) / len(tokens))
        for turn, tokens in sorted(input_by_turn.items())
    }

    most_expensive = max(records, key=lambda r: r["cost"])

    return {
        "calls": calls,
        "cost": cost,
        "cost_per_call": cost_per_call,
        "calls_by_model": dict(calls_by_model),
        "cost_by_model": dict(cost_by_model),
        "input_tokens": input_tokens,
        "cached_input_tokens": cached_input_tokens,
        "cache_write_tokens": cache_write_tokens,
        "output_tokens": output_tokens,
        "reasoning_tokens": reasoning_tokens,
        "average_input_by_turn": average_input_by_turn,
        "most_expensive": most_expensive,
    }