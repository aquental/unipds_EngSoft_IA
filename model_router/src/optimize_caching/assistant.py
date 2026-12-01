from optimize_caching.cost_layer import meter_for
from optimize_caching.llm import complete


def reply(chat: dict, history: list[dict]) -> dict:
    completion = complete(chat, history)

    return {
        "reply": completion.text,
        "model": completion.model,
        "meter": meter_for([completion]),
    }