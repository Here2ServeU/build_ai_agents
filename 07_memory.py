"""
Lesson 11: Long-Term Memory

Short-term memory is the message list in RAM. Long-term memory is facts saved to
a file and reloaded on the next run. This module provides three memory helpers
and wires them in as two agent tools (save_fact, get_facts) on top of the
Lesson 10 loop, so the agent can remember things across sessions.

Run it:
    python 07_memory.py
Then quit and run again, asking "What do you know about me?"
"""

import json
import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

MEMORY_FILE = "agent_memory.json"


# === Long-term memory helpers ===
def load_memory() -> dict:
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {"facts": []}


def save_fact(fact: str) -> str:
    memory = load_memory()
    memory["facts"].append(fact)
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=2)
    return f"Saved: {fact}"


def get_facts() -> str:
    memory = load_memory()
    if not memory["facts"]:
        return "No saved facts yet."
    return "Saved facts:\n" + "\n".join(f"- {f}" for f in memory["facts"])


# === Tool schemas ===
tools = [
    {
        "name": "save_fact",
        "description": "Save an important fact about the user to remember later.",
        "input_schema": {
            "type": "object",
            "properties": {
                "fact": {"type": "string", "description": "The fact to remember"}
            },
            "required": ["fact"],
        },
    },
    {
        "name": "get_facts",
        "description": "Retrieve everything saved about the user from past sessions.",
        "input_schema": {"type": "object", "properties": {}},
    },
]

TOOL_FUNCTIONS = {
    "save_fact": save_fact,
    "get_facts": get_facts,
}

SYSTEM_PROMPT = (
    "You are a helpful assistant with long-term memory. When the user shares "
    "something worth remembering (their name, projects, preferences), call "
    "save_fact. When asked what you know about them, call get_facts first."
)


def run_agent(user_message: str, max_steps: int = 10) -> str:
    messages = [{"role": "user", "content": user_message}]

    for _ in range(max_steps):
        response = client.messages.create(
            model="claude-opus-4-7",
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=tools,
            messages=messages,
        )

        if response.stop_reason == "end_turn":
            return next((b.text for b in response.content if b.type == "text"), "")

        if response.stop_reason == "tool_use":
            messages.append({"role": "assistant", "content": response.content})
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"  [tool] {block.name}({block.input})")
                    result = TOOL_FUNCTIONS[block.name](**block.input)
                    tool_results.append(
                        {
                            "type": "tool_result",
                            "tool_use_id": block.id,
                            "content": result,
                        }
                    )
            messages.append({"role": "user", "content": tool_results})

    return "Hit max steps without finishing."


if __name__ == "__main__":
    print("Memory agent. Type 'quit' to exit.")
    print("Try: 'My name is Emmanuel and I am building EMLink.'")
    print("Then quit, restart, and ask: 'What do you know about me?'\n")
    while True:
        user_input = input("You: ")
        if user_input.lower() == "quit":
            break
        print(f"\nAgent: {run_agent(user_input)}\n")
