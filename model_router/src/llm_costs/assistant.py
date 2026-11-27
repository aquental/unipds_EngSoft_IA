from llm_costs.cost_layer import meter_for
from llm_costs.llm import complete


def reply(chat: dict, history: list[dict]) -> dict:
    completion = complete(chat, history)

    return {
        "reply": completion.text,
        "model": completion.model,
        "meter": meter_for([completion]),
    }