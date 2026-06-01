"""
Lesson 12: The Capstone: A Research Assistant

Everything combined: model + three tools + memory pattern + the agent loop.
Give it a topic; it searches, reads the top results, writes a summary, and
saves it to a Markdown file: all autonomously.

The search_web and read_url tools are stubbed for learning. See 'Where to Go
Next' in the book to swap in a real search API and requests + BeautifulSoup.

Run it:
    python 08_research_agent.py
"""

import re

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()


# === Tools ===
def search_web(query: str) -> str:
    """Production: use a real search API (Brave, Tavily, SerpAPI)."""
    return (
        f"[Search results for: {query}]\n"
        f"1. https://example.com/{query.replace(' ', '-')}-overview\n"
        f"2. https://example.com/{query.replace(' ', '-')}-guide\n"
        f"3. https://example.com/{query.replace(' ', '-')}-trends"
    )


def read_url(url: str) -> str:
    """Production: fetch with requests, parse with BeautifulSoup."""
    return f"[Readable content extracted from: {url}]"


def write_file(filename: str, content: str) -> str:
    with open(filename, "w") as f:
        f.write(content)
    return f"Saved to {filename}"


TOOL_FUNCTIONS = {
    "search_web": search_web,
    "read_url": read_url,
    "write_file": write_file,
}

# === Tool schemas ===
tools = [
    {
        "name": "search_web",
        "description": "Search the web for a topic and return result URLs.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Search query"}},
            "required": ["query"],
        },
    },
    {
        "name": "read_url",
        "description": "Fetch and return the readable content of a URL.",
        "input_schema": {
            "type": "object",
            "properties": {"url": {"type": "string", "description": "URL to read"}},
            "required": ["url"],
        },
    },
    {
        "name": "write_file",
        "description": "Write content to a local file.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "File name to write"},
                "content": {"type": "string", "description": "Content to write"},
            },
            "required": ["filename", "content"],
        },
    },
]

SYSTEM_PROMPT = """You are a research assistant. When given a topic:
1. Search the web for it.
2. Read the top 3 results.
3. Write a 200-word summary.
4. Save it to a file named research_<topic>.md (lowercase, words joined by underscores).
Work autonomously through these steps without asking for confirmation."""


def run_research_agent(topic: str, max_steps: int = 25) -> str:
    messages = [{"role": "user", "content": f"Research: {topic}"}]

    for step in range(max_steps):
        print(f"\n--- Step {step + 1} ---")
        response = client.messages.create(
            model="claude-opus-4-7",
            max_tokens=2048,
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
                    print(f"Calling: {block.name}({block.input})")
                    result = TOOL_FUNCTIONS[block.name](**block.input)
                    print(f"Result: {result[:100]}...")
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
    result = run_research_agent("the rise of AI agents")
    print(f"\n{result}")
