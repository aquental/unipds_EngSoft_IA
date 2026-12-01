import os
import uuid

from flask import Flask, jsonify, render_template, request

from optimize_caching import assistant
from optimize_caching.spend_log import load_records, reset_log, summarize

app = Flask(__name__)

# Conversations live in memory for the life of the server process.
CHATS: dict[str, dict] = {}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/")
def chat_page():
    return render_template("chat.html")


@app.post("/api/chats")
def create_chat():
    body = request.get_json(silent=True) or {}
    chat = {
        "id": uuid.uuid4().hex[:8],
        "name": body.get("name") or "Customer",
        "messages": [],
    }
    CHATS[chat["id"]] = chat
    return {"chat_id": chat["id"], "name": chat["name"]}


@app.post("/api/chats/<chat_id>/messages")
def send_message(chat_id):
    chat = CHATS.get(chat_id)
    if chat is None:
        return jsonify({"error": "Conversation not found"}), 404

    body = request.get_json(silent=True) or {}
    message = (body.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Missing message"}), 400

    chat["messages"].append({"role": "user", "content": message})
    result = assistant.reply(chat, chat["messages"])
    chat["messages"].append({"role": "assistant", "content": result["reply"]})

    turn = sum(1 for item in chat["messages"] if item["role"] == "user")
    return {"chat_id": chat_id, "turn": turn, **result}


@app.get("/metrics")
def metrics():
    return summarize(load_records())


@app.post("/metrics/reset")
def metrics_reset():
    reset_log()
    return {"status": "reset"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "3000")), debug=False)