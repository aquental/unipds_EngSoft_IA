"""Send Elena's first message to the running chatbot and print the meter that comes back."""
import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path

BASE_URL = f"http://localhost:{os.environ.get('PORT', '3000')}"
WORKLOAD = json.loads(Path("workload.json").read_text())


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


def conversation(name: str) -> dict:
    return next(item for item in WORKLOAD if item["name"] == name)


wait_for_server()
request("POST", "/metrics/reset")

elena = conversation("Elena")
chat = request("POST", "/api/chats", {"name": elena["name"]})
first = elena["turns"][0]["message"]
data = request("POST", f"/api/chats/{chat['chat_id']}/messages", {"message": first})

print(f"{elena['name']}: {first[:80]}...")
print(f"Reply ({data['model']}): {' '.join(data['reply'].split())[:100]}...")
print("\nMeter")
for key, value in data["meter"].items():
    shown = f"{value:.6f}" if isinstance(value, float) else value
    print(f"  {key:20} {shown}")