from types import SimpleNamespace
from uuid import uuid4

from openai import OpenAI

MODEL = "gpt-5.6-luna"

client = OpenAI()

# Set RUN_ID to uuid4().hex once for this program run.
RUN_ID = uuid4().hex

STABLE_POLICY = "\n".join(
    (
        f"Policy {number}: Support agents should answer from documented "
        "product behavior, state assumptions clearly, avoid inventing "
        "account details, and give the customer a concrete next action."
    )
    for number in range(1, 180)
)

# Build IMPLICIT_POLICY with RUN_ID and the "implicit" namespace
# before STABLE_POLICY.
IMPLICIT_POLICY = f"Cache experiment: {RUN_ID}:implicit\n{STABLE_POLICY}"

# Build EXPLICIT_POLICY with RUN_ID and the "explicit" namespace
# before STABLE_POLICY.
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


sample_response = SimpleNamespace(
    usage=SimpleNamespace(
        input_tokens=1040,
        input_tokens_details=SimpleNamespace(
            cache_write_tokens=1024,
            cached_tokens=0,
        ),
    ),
)

namespaces_isolated = (
    IMPLICIT_POLICY.startswith(
        f"Cache experiment: {RUN_ID}:implicit\n"
    )
    and EXPLICIT_POLICY.startswith(
        f"Cache experiment: {RUN_ID}:explicit\n"
    )
    and IMPLICIT_POLICY != EXPLICIT_POLICY
)

print(f"Run identifier created:     {bool(RUN_ID)}")
print(f"Policy namespaces isolated: {namespaces_isolated}")
print_cache_usage("sample", sample_response)