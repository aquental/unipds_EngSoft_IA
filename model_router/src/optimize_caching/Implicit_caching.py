from uuid import uuid4

from openai import OpenAI

MODEL = "gpt-5.6-luna"

client = OpenAI()

# Identify this experiment independently from previous runs.
RUN_ID = uuid4().hex

# Build a long, stable policy prefix shared by all questions.
STABLE_POLICY = "\n".join(
    (
        f"Policy {number}: Support agents should answer from documented "
        "product behavior, state assumptions clearly, avoid inventing "
        "account details, and give the customer a concrete next action."
    )
    for number in range(1, 180)
)

# Use distinct prefixes for the implicit and explicit experiments.
IMPLICIT_POLICY = f"Cache experiment: {RUN_ID}:implicit\n{STABLE_POLICY}"
EXPLICIT_POLICY = f"Cache experiment: {RUN_ID}:explicit\n{STABLE_POLICY}"

questions = [
    "How should I respond when a customer cannot export a report?",
    "How should I respond when a customer cannot reset a password?",
    "How should I respond when a customer sees a duplicate invoice?",
]


def cache_usage(response) -> dict:
    """Extract the input token counts reported by the response."""
    details = response.usage.input_tokens_details

    # Default missing or empty cache counters to zero.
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
    """Print and return the token counts for a labeled request."""
    usage = cache_usage(response)

    print(
        f"{label:10} "
        f"write={usage['write']:5}  "
        f"read={usage['read']:5}  "
        f"ordinary={usage['ordinary']:4}  "
        f"total_input={usage['total']:5}"
    )

    return usage


print("Implicit caching")

for index, question in enumerate(questions, start=1):
    # Reuse the policy prefix and cache key while changing the question.
    response = client.responses.create(
        model=MODEL,
        prompt_cache_key=f"course-u4:{RUN_ID}:implicit",
        input=f"{IMPLICIT_POLICY}\n\nQuestion: {question}",
    )

    # Print the implicit response usage with the matching request label.
    print_cache_usage(f"request {index}", response)


# Print the explicit caching heading on a new line.
print("\nExplicit stable-prefix caching")

# Number the questions starting at one.
for index, question in enumerate(questions, start=1):
    # Use MODEL, the explicit cache key, and explicit caching mode.
    response = client.responses.create(
        model=MODEL,
        prompt_cache_key=f"course-u4:{RUN_ID}:explicit",
        prompt_cache_options={
            "mode": "explicit",
        },
        # Pass one user message with separate policy and question text blocks.
        input=[
            {
                "type": "message",
                "role": "user",
                "content": [
                    # Attach the explicit cache breakpoint to the policy block.
                    {
                        "type": "input_text",
                        "text": EXPLICIT_POLICY,
                        "prompt_cache_breakpoint": {
                            "mode": "explicit",
                        },
                    },
                    # Include the current question without a breakpoint.
                    {
                        "type": "input_text",
                        "text": f"Question: {question}",
                    },
                ],
            },
        ],
    )

    # Print the explicit response usage with the matching request label.
    print_cache_usage(f"request {index}", response)