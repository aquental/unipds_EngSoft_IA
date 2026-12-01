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
    cost_by_model = defaultdict(float)
    calls_by_model = defaultdict(int)
    input_by_turn = defaultdict(list)
    for record in records:
        cost_by_model[record["model"]] += record["cost"]
        calls_by_model[record["model"]] += 1
        input_by_turn[record["turn"]].append(record["input_tokens"])

    most_expensive = max(records, key=lambda record: record["cost"], default=None)
    cost = sum(record["cost"] for record in records)

    return {
        "calls": len(records),
        "cost": cost,
        "cost_per_call": cost / len(records) if records else 0.0,
        "input_tokens": sum(record["input_tokens"] for record in records),
        "cached_input_tokens": sum(record["cached_input_tokens"] for record in records),
        "cache_write_tokens": sum(record["cache_write_tokens"] for record in records),
        "output_tokens": sum(record["output_tokens"] for record in records),
        "reasoning_tokens": sum(record["reasoning_tokens"] for record in records),
        "cost_by_model": dict(cost_by_model),
        "calls_by_model": dict(calls_by_model),
        "average_input_by_turn": {
            turn: round(sum(values) / len(values))
            for turn, values in sorted(input_by_turn.items())
        },
        "most_expensive": most_expensive,
    }