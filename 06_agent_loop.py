"""
Lesson 10: The Agent Loop (The Real Magic)

A while loop that keeps calling the model until it stops asking for tools.
THE LOOP IS THE AGENT. Without it you have a chatbot that can call one function;
with it you have a system that completes multi-step tasks.

max_steps is your safety net so a stuck agent cannot loop forever.

Run it:
    python 06_agent_loop.py
"""

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()


# === Tools (reused from Lesson 9) ===
def calculate(expression: str) -> str:
    try:
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Error: {e}"


def search_web(query: str) -> str:
    return f"Top result for '{query}': [pretend search result]"


def read_file(path: str) -> str:
    try:
        with open(path, "r") as f:
            return f.read()
    except Exception as e:
        return f"Error: {e}"


tools = [
    {
        "name": "calculate",
        "description": "Evaluate a math expression. Use for any arithmetic.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string", "description": "e.g. '47 * 1238'"}
            },
            "required": ["expression"],
        },
    },
    {
        "name": "search_web",
        "description": "Search the web for current information.",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "description": "Search query"}},
            "required": ["query"],
        },
    },
    {
        "name": "read_file",
        "description": "Read the contents of a local file.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string", "description": "File path"}},
            "required": ["path"],
        },
    },
]

TOOL_FUNCTIONS = {
    "calculate": calculate,
    "search_web": search_web,
    "read_file": read_file,
}


def run_agent(user_message: str, max_steps: int = 10) -> str:
    messages = [{"role": "user", "content": user_message}]

    for step in range(max_steps):
        print(f"\n--- Step {step + 1} ---")

        response = client.messages.create(
            model="claude-opus-4-7",
            max_tokens=2048,
            tools=tools,
            messages=messages,
        )

        # If the model gave a final answer, return it.
        if response.stop_reason == "end_turn":
            text = next(
                (b.text for b in response.content if b.type == "text"), ""
            )
            return text

        # If the model wants tools, execute them all and feed results back.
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
    answer = run_agent(
        "Calculate 15% of 240, then double it, then tell me what you got."
    )
    print(f"\nFinal answer: {answer}")
