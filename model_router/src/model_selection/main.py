"""Replay a representative conversation with and without routing and compare the two."""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = f"http://localhost:{os.environ.get('PORT', '3000')}"
WORKLOAD = json.loads(Path("workload.json").read_text())
CONVERSATIONS = ["Elena"]
MODES = ["baseline", "optimized"]


def request(method: str, path: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        f"{BASE_URL}{path}", data=data, method=method,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as response:
        return json.loads(response.read())


def wait_for_server(timeout_seconds: int = 60) -> None:
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        try:
            request("GET", "/health")
            return
        except (urllib.error.URLError, ConnectionError):
            time.sleep(1)
    raise SystemExit(f"The chatbot is not answering at {BASE_URL}.")


def passes(turn: dict, reply: str) -> bool:
    """A correct reply states the policy fact the customer's message calls for."""
    text = reply.lower()
    return all(
        any(phrase in text for phrase in alternatives)
        for alternatives in turn["required_terms"]
    )


def replay(conversation: dict, mode: str) -> int:
    chat = request("POST", "/api/chats", {"name": conversation["name"]})
    print(f"  {conversation['name']}")

    passed = 0
    for number, turn in enumerate(conversation["turns"], start=1):
        data = request(
            "POST", f"/api/chats/{chat['chat_id']}/messages?mode={mode}",
            {"message": turn["message"]},
        )
        meter = data["meter"]
        ok = passes(turn, data["reply"])
        passed += ok
        print(
            f"    turn {number}  {data['model']:13} "
            f"{meter['input_tokens']:5} in  {meter['output_tokens']:4} out  "
            f"${meter['cost']:.6f}  {'ok' if ok else 'MISSED FACT'}"
            f"{'  fallback' if data['fallback'] else ''}"
        )
    return passed


def print_summary(mode: str, metrics: dict, passed: int, turns: int) -> None:
    calls = ", ".join(f"{model} x{count}" for model, count in metrics["calls_by_model"].items())
    costs = ", ".join(f"{model} ${cost:.6f}" for model, cost in metrics["cost_by_model"].items())
    print(f"\n{mode.capitalize()} summary")
    print(f"  Calls:            {metrics['calls']}  ({calls})")
    print(f"  Cost:             ${metrics['cost']:.6f}  ({costs})")
    print(f"  Policy facts:     {passed}/{turns} turns stated the required fact")


wait_for_server()
request("POST", "/metrics/reset")

costs = {}
for mode in MODES:
    print(f"\nReplaying in {mode} mode")
    passed = 0
    turns = 0
    for conversation in WORKLOAD:
        if conversation["name"] in CONVERSATIONS:
            passed += replay(conversation, mode)
            turns += len(conversation["turns"])

    metrics = request("GET", f"/metrics?mode={mode}")
    print_summary(mode, metrics, passed, turns)
    costs[mode] = metrics["cost"]

saved = costs["baseline"] - costs["optimized"]
percent = saved / costs["baseline"] * 100 if costs["baseline"] else 0.0
print(f"\nRouting + fallback: ${costs['baseline']:.6f} -> ${costs['optimized']:.6f}  (saved ${saved:.6f}, {percent:.1f}%)")
