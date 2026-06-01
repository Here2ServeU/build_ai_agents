"""
Lesson 6: Building a Conversational Loop

A chatbot remembers what you said before. That memory is just a Python list
you keep adding to and send back in full on every turn. The LLM itself is
stateless; all "memory" lives in your code.

Run it:
    python 03_chatbot.py
Type 'quit' to exit.
"""

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

messages = []  # our conversation history

print("Chat with Claude. Type 'quit' to exit.\n")

while True:
    user_input = input("You: ")
    if user_input.lower() == "quit":
        break

    # Add the user's message to history
    messages.append({"role": "user", "content": user_input})

    # Exercise: uncomment to watch the history grow every turn.
    # print(f"DEBUG: sending {len(messages)} messages")

    # Send the FULL history each turn
    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        system="You are a helpful assistant.",
        messages=messages,
    )

    assistant_text = response.content[0].text

    # Add the assistant's reply to history
    messages.append({"role": "assistant", "content": assistant_text})

    print(f"\nClaude: {assistant_text}\n")
