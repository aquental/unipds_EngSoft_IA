"""Replay a representative conversation against the running chatbot and profile its spend."""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = f"http://localhost:{os.environ.get('PORT', '3000')}"
WORKLOAD = json.loads(Path("workload.json").read_text())
CONVERSATIONS = ["Elena"]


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


def replay(conversation: dict) -> int:
    chat = request("POST", "/api/chats", {"name": conversation["name"]})
    print(f"\n{conversation['name']}")

    passed = 0
    for number, turn in enumerate(conversation["turns"], start=1):
        data = request(
            "POST", f"/api/chats/{chat['chat_id']}/messages", {"message": turn["message"]}
        )
        meter = data["meter"]
        ok = passes(turn, data["reply"])
        if ok:
            passed += 1
        status = "ok" if ok else "MISSED FACT"
        print(
            f"  turn {number}  {data['model']:13} "
            f"{meter['input_tokens']:5} in ({meter['cached_input_tokens']:5} cached)  "
            f"{meter['output_tokens']:4} out  ${meter['cost']:.6f}  {status}"
        )
    return passed


def print_profile(metrics: dict, passed: int, turns: int) -> None:
    models = ", ".join(f"{model} x{calls}" for model, calls in metrics["calls_by_model"].items())
    growth = ", ".join(f"turn {turn}: {tokens}" for turn, tokens in metrics["average_input_by_turn"].items())
    top = metrics["most_expensive"]
    print("\nProfile")
    print(f"  Calls:            {metrics['calls']}")
    print(f"  Models:           {models}")
    print(f"  Input tokens:     {metrics['input_tokens']}  (cached {metrics['cached_input_tokens']}, written {metrics['cache_write_tokens']})")
    print(f"  Avg input/turn:   {growth}")
    print(f"  Output tokens:    {metrics['output_tokens']}  (reasoning {metrics['reasoning_tokens']})")
    print(f"  Cost:             ${metrics['cost']:.6f}  (${metrics['cost_per_call']:.6f} per call)")
    print(f"  Most expensive:   turn {top['turn']}, {top['model']}, ${top['cost']:.6f} ({top['output_tokens']} output tokens)")
    print(f"  Policy facts:     {passed}/{turns} turns stated the required fact")


wait_for_server()
request("POST", "/metrics/reset")

passed = 0
turns = 0
for conversation in WORKLOAD:
    if conversation["name"] in CONVERSATIONS:
        passed += replay(conversation)
        turns += len(conversation["turns"])

print_profile(request("GET", "/metrics"), passed, turns)