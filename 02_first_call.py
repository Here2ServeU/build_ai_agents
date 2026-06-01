"""
Lesson 5: Your First API Call

The smallest possible program that makes an LLM talk to you.
Every AI app on earth starts with this exact pattern.

Run it:
    python 02_first_call.py
"""

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()

response = client.messages.create(
    model="claude-opus-4-7",
    max_tokens=1024,
    system="You are a helpful assistant.",
    messages=[
        {"role": "user", "content": "Explain agents in one sentence."}
    ],
)

print(response.content[0].text)

# Exercise: change the system prompt to
# "You are a 10-year-old explaining things to other 10-year-olds."
# Run it again and notice how much the personality changes.
