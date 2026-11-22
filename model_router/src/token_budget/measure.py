import tiktoken
from openai import OpenAI

MODEL = "gpt-5.6-luna"
MAX_HISTORY_TOKENS = 30

client = OpenAI()
encoding = tiktoken.get_encoding("o200k_base")


def count_tokens(text: str) -> int:
    return len(encoding.encode(text))


def message_tokens(message: dict) -> int:
    return (
        count_tokens(message["role"])
        + count_tokens(message["content"])
    )


def history_tokens(messages: list[dict]) -> int:
    return sum(message_tokens(message) for message in messages)


system_message = {
    "role": "system",
    "content": "You are a concise technical support assistant.",
}

history = [
    {
        "role": "user",
        "content": "I'm configuring a PostgreSQL database for an analytics app.",
    },
    {
        "role": "assistant",
        "content": "Start by identifying your most frequent queries and their filters.",
    },
    {
        "role": "user",
        "content": "Most queries filter by customer_id and created_at.",
    },
    {
        "role": "assistant",
        "content": "A composite index may help if those columns appear together often.",
    },
    {
        "role": "user",
        "content": "Writes are frequent too, around 500 inserts per second.",
    },
    {
        "role": "assistant",
        "content": "Account for index maintenance because each insert must update it.",
    },
    {
        "role": "user",
        "content": "What should I measure before adding the index?",
    },
]

print(f"Full history:    {history_tokens(history)} tokens")


def trim_history(
    history: list[dict],
    token_budget: int,
) -> list[dict]:
    kept = []
    used = 0

    for message in reversed(history):
        tokens = message_tokens(message)

        if used + tokens > token_budget:
            continue

        kept.append(message)
        used += tokens

    return list(reversed(kept))


trimmed_history = trim_history(
    history,
    MAX_HISTORY_TOKENS,
)

print(f"Trimmed history: {history_tokens(trimmed_history)} tokens")
print(f"Messages kept:   {len(trimmed_history)} of {len(history)}")
print(f"Tokens saved:    {history_tokens(history) - history_tokens(trimmed_history)}")

# Create a response with client.responses.create(), passing MODEL and an input list containing system_message followed by the expanded trimmed_history.
# Print a blank line after the history metrics.
# Print response.output_text.
response = client.responses.create(
    model=MODEL,
    input=[system_message, *trimmed_history],
)

print()
print(response.output_text)