"""
Lesson 9: Web Search and File Reading

Three tools instead of one: calculate, search_web, read_file. The dispatcher
pattern (TOOL_FUNCTIONS) maps a tool name to a Python function, so whether you
have three tools or three hundred, the dispatch code stays the same.

This is still a one-step flow (call tools once, then answer). Lesson 10 wraps it
in a loop.

Run it:
    python 05_multi_tools.py
"""

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()


# === Tool implementations ===
def calculate(expression: str) -> str:
    """Evaluate a math expression and return the result."""
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Error: {e}"


def search_web(query: str) -> str:
    """Real implementation would use Google, Bing, or Brave API.
    For learning, we fake it. See 'Where to Go Next' to wire a real one."""
    return f"Top result for '{query}': [pretend search result]"


def read_file(path: str) -> str:
    """Read a local text file."""
    try:
        with open(path, "r") as f:
            return f.read()
    except Exception as e:
        return f"Error: {e}"


# === Tool schemas ===
tools = [
    {
        "name": "calculate",
        "description": "Evaluate a math expression. Use for any arithmetic.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Math expression like '47 * 1238'",
                }
            },
            "required": ["expression"],
        },
    },
    {
        "name": "search_web",
        "description": "Search the web for current information.",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"}
            },
            "required": ["query"],
        },
    },
    {
        "name": "read_file",
        "description": "Read the contents of a local file.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "File path"}
            },
            "required": ["path"],
        },
    },
]

# Map names to functions for easy dispatch
TOOL_FUNCTIONS = {
    "calculate": calculate,
    "search_web": search_web,
    "read_file": read_file,
}


def main() -> None:
    messages = [
        {"role": "user", "content": "Search the web for 'AI agents' and tell me the top result."}
    ]

    response = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        tools=tools,
        messages=messages,
    )

    if response.stop_reason == "tool_use":
        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"Calling: {block.name}({block.input})")
                # The dispatcher: look up the function by name and call it.
                result = TOOL_FUNCTIONS[block.name](**block.input)
                print(f"Result: {result}")
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    }
                )

        messages.append({"role": "user", "content": tool_results})

        final = client.messages.create(
            model="claude-opus-4-7",
            max_tokens=1024,
            tools=tools,
            messages=messages,
        )
        print(f"\nFinal answer: {final.content[0].text}")
    else:
        print(response.content[0].text)


if __name__ == "__main__":
    main()

# Exercise: create notes.txt with three sentences about your goals, then run the
# agent with: "Read notes.txt and summarize my goals in one sentence."
