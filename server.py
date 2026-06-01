"""
Lesson 13: Browser Interface backend.

A tiny Flask server that bridges the browser (index.html) to the Claude API.
Keeps full conversation history per request so the web agent has short-term
memory.

Run it:
    python server.py
Then open index.html in your browser.
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

app = Flask(__name__)
CORS(app)  # allow the browser to call us

SYSTEM_PROMPT = "You are a helpful AI agent built from scratch with the Claude API."


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_message = data.get("message", "")
    # Optional: the browser may send prior turns for short-term memory.
    history = data.get("history", [])

    messages = history + [{"role": "user", "content": user_message}]

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=messages,
    )

    reply = response.content[0].text
    return jsonify({"reply": reply})


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# Convenience: serve index.html directly from Flask during development so you
# can visit http://localhost:5000/ instead of opening the file manually.
@app.route("/")
def index():
    return send_from_directory(".", "index.html")


if __name__ == "__main__":
    app.run(port=5000, debug=True)
