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


verbose = client.responses.create(
    model=MODEL,
    input=(
        "Analyze this support ticket in detail. Explain the issue, "
        "urgency, possible causes, and recommended next steps.\n\n"
        f"{ticket}"
    ),
)

structured = client.responses.parse(
    model=MODEL,
    input=[
        {
            "role": "system",
            "content": "Extract the ticket into a short support summary.",
        },
        {
            "role": "user",
            "content": ticket,
        },
    ],
    text_format=TicketSummary,
    max_output_tokens=120,
)

if structured.status == "incomplete":
    reason = (
        structured.incomplete_details.reason
        if structured.incomplete_details
        else "unknown"
    )
    raise ValueError(f"Structured response incomplete: {reason}")

summary = structured.output_parsed

if (
    summary is None
    or not summary.issue.strip()
    or not summary.urgency.strip()
    or not summary.next_action.strip()
):
    raise ValueError("Summary is None or contains empty fields")

print("Verbose response")
print(f"Output tokens: {verbose.usage.output_tokens}")
print(f"Output cost:   ${output_cost(verbose.usage.output_tokens):.6f}")

print("\nStructured response")
print(f"Output tokens: {structured.usage.output_tokens}")
print(f"Output cost:   ${output_cost(structured.usage.output_tokens):.6f}")
print(summary)

verbose_cost = output_cost(verbose.usage.output_tokens)
structured_cost = output_cost(structured.usage.output_tokens)
saved = verbose_cost - structured_cost
print(f"Output cost saved: ${saved:.6f}")