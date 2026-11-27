from uuid import uuid4

from openai import OpenAI

MODEL = "gpt-5.6-luna"

WRITE_MULTIPLIER = 1.25
READ_MULTIPLIER = 0.10
ORDINARY_MULTIPLIER = 1.00

client = OpenAI()

RUN_ID = uuid4().hex

STABLE_POLICY = "\n".join(
    (
        f"Policy {number}: Support agents should answer from documented "
        "product behavior, state assumptions clearly, avoid inventing "
        "account details, and give the customer a concrete next action."
    )
    for number in range(1, 180)
)

IMPLICIT_POLICY = f"Cache experiment: {RUN_ID}:implicit\n{STABLE_POLICY}"
EXPLICIT_POLICY = f"Cache experiment: {RUN_ID}:explicit\n{STABLE_POLICY}"

questions = [
    "How should I respond when a customer cannot export a report?",
    "How should I respond when a customer cannot reset a password?",
    "How should I respond when a customer sees a duplicate invoice?",
]


def cache_usage(response) -> dict:
    details = response.usage.input_tokens_details

    write = getattr(details, "cache_write_tokens", 0) or 0
    read = getattr(details, "cached_tokens", 0) or 0
    total = response.usage.input_tokens
    ordinary = max(0, total - read - write)

    return {
        "write": write,
        "read": read,
        "ordinary": ordinary,
        "total": total,
    }


def print_cache_usage(label: str, response) -> dict:
    usage = cache_usage(response)

    print(
        f"{label:10} "
        f"write={usage['write']:5}  "
        f"read={usage['read']:5}  "
        f"ordinary={usage['ordinary']:4}  "
        f"total_input={usage['total']:5}"
    )

    return usage


def billed_units(totals: dict) -> float:
    # Apply the configured multiplier to each input token category.
    return (
        totals["write"] * WRITE_MULTIPLIER
        + totals["read"] * READ_MULTIPLIER
        + totals["ordinary"] * ORDINARY_MULTIPLIER
    )


# Keep independent totals for each experiment.
implicit_totals = {"write": 0, "read": 0, "ordinary": 0, "total": 0}
explicit_totals = {"write": 0, "read": 0, "ordinary": 0, "total": 0}

print("Implicit caching")

for index, question in enumerate(questions, start=1):
    response = client.responses.create(
        model=MODEL,
        prompt_cache_key=f"course-u4:{RUN_ID}:implicit",
        input=f"{IMPLICIT_POLICY}\n\nQuestion: {question}",
    )

    usage = print_cache_usage(f"request {index}", response)

    # Accumulate usage across implicit requests.
    for field in implicit_totals:
        implicit_totals[field] += usage[field]

print("\nExplicit stable-prefix caching")

for index, question in enumerate(questions, start=1):
    response = client.responses.create(
        model=MODEL,
        prompt_cache_key=f"course-u4:{RUN_ID}:explicit",
        prompt_cache_options={
            "mode": "explicit",
        },
        input=[
            {
                "type": "message",
                "role": "user",
                "content": [
                    {
                        "type": "input_text",
                        "text": EXPLICIT_POLICY,
                        "prompt_cache_breakpoint": {
                            "mode": "explicit",
                        },
                    },
                    {
                        "type": "input_text",
                        "text": f"Question: {question}",
                    },
                ],
            },
        ],
    )

    usage = print_cache_usage(f"request {index}", response)

    # Accumulate usage across explicit requests.
    for field in explicit_totals:
        explicit_totals[field] += usage[field]

# Compare weighted input units using the configured multipliers.
print("\nBilled input units (1.00 = one ordinary input token)")
print(f"Implicit: {billed_units(implicit_totals):.2f}")
print(f"Explicit: {billed_units(explicit_totals):.2f}")
print(f"No cache: {implicit_totals['total'] * ORDINARY_MULTIPLIER:.2f}")