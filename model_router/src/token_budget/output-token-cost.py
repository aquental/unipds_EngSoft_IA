from pydantic import BaseModel
from openai import OpenAI

MODEL = "gpt-5.6-luna"
OUTPUT_RATE = 6.00 / 1_000_000

client = OpenAI()

class TicketSummary(BaseModel):
    issue: str
    urgency: str
    next_action: str

ticket = """
A customer says exports have failed three times since this morning.
They can still use the rest of the dashboard, but a report is due today.
They already retried the export and refreshed the browser.
"""

def output_cost(tokens: int) -> float:
    return tokens * OUTPUT_RATE

# Verbose (texto livre)
verbose = client.responses.create(
    model=MODEL,
    input=(
        "Analyze this support ticket in detail. Explain the issue, "
        "urgency, possible causes, and recommended next steps.\n\n"
        f"{ticket}"
    ),
)

print("=== Verbose ===")
print(f"Output tokens: {verbose.usage.output_tokens}")
print(f"Output cost:   ${output_cost(verbose.usage.output_tokens):.6f}")
print(verbose.output_text[:400] + "..." if len(verbose.output_text) > 400 else verbose.output_text)

# Structured
structured = client.responses.parse(
    model=MODEL,
    input=(
        "Extract a concise summary of this support ticket.\n\n"
        f"{ticket}"
    ),
    text_format=TicketSummary,
)

print("\n=== Structured ===")
print(f"Output tokens: {structured.usage.output_tokens}")
print(f"Output cost:   ${output_cost(structured.usage.output_tokens):.6f}")
print(structured.output_parsed)

diff = verbose.usage.output_tokens - structured.usage.output_tokens
print(f"\nToken difference: {diff}")
print(f"Cost difference:  ${output_cost(diff):.6f}")