from openai import OpenAI

from optimize_caching.cost_layer import Completion, completion_from_response
from optimize_caching.prompt import build_input
from optimize_caching.spend_log import log_completion

MODEL = "gpt-5.6-sol"

client = OpenAI()


def build_request(chat: dict, history: list[dict]) -> dict:
    return {"input": build_input(chat, history)}


def complete(chat: dict, history: list[dict]) -> Completion:
    """The one place the chatbot talks to the provider."""
    turn = sum(1 for item in history if item["role"] == "user")

    response = client.responses.create(model=MODEL, **build_request(chat, history))
    completion = completion_from_response(response, MODEL, chat["id"], turn)

    log_completion(completion)
    return completion