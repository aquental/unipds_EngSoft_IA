import uuid
from datetime import datetime, timezone
from pathlib import Path

POLICY = (Path(__file__).parent / "data" / "policy.md").read_text()

RULES = (
    "You are the Helios Cloud support assistant. Answer thoroughly: restate the "
    "customer's question, explain every policy section that could apply in full, "
    "list every option available to the customer, and finish with a summary of "
    "everything you said."
)


def build_input(chat: dict, history: list[dict]) -> list[dict]:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    header = (
        f"Current time: {now}\n"
        f"Customer name: {chat['name']}\n"
        f"Conversation: {chat['id']}\n"
        f"Request: {uuid.uuid4().hex}"
    )
    return [
        {"role": "developer", "content": f"{header}\n\n{POLICY}\n\n{RULES}"},
        *history,
    ]