"""
Lesson 8: Your First Tool: A Calculator

The 4-step tool-use dance, written out by hand:
  1. Define the Python function.
  2. Describe it to the LLM as JSON.
  3. Send a question that needs it; the model returns a tool-use request.
  4. Run the function, send the result back, get the final answer.

The LLM never runs code. It only decides which function to call.

Run it:
    python 04_calculator_tool.py
"""

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
client = Anthropic()


# Step 1: Define the actual Python function
def calculate(expression: str) -> str:
    """Evaluate a math expression and return the result."""
    try:
        # Locked-down eval: no builtins, no globals, no locals.
        result = eval(expression, {"__builtins__": {}}, {})
        return str(result)
    except Exception as e:
        return f"Error: {e}"


# Step 2: Describe the tool to the LLM in JSON
tools = [
    {
        "name": "calculate",
        "description": "Evaluate a math expression. Use for any arithmetic.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Math expression like '47 * 1238' or '(3+5)*2'",
                }
            },
            "required": ["expression"],
        },
    }
]

# Step 3: Send a question that needs the tool
messages = [{"role": "user", "content": "What is 47 times 1238?"}]

response = client.messages.create(
    model="claude-opus-4-7",
    max_tokens=1024,
    tools=tools,
    messages=messages,
)

# Step 4: Check if the model wants to use a tool
if response.stop_reason == "tool_use":
    tool_use = next(b for b in response.content if b.type == "tool_use")
    print(f"Model wants to call: {tool_use.name}({tool_use.input})")

    # Execute the tool
    result = calculate(**tool_use.input)
    print(f"Tool returned: {result}")

    # Send the result back
    messages.append({"role": "assistant", "content": response.content})
    messages.append(
        {
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": result,
                }
            ],
        }
    )

    final = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=1024,
        tools=tools,
        messages=messages,
    )
    print(f"\nFinal answer: {final.content[0].text}")
else:
    # The model answered directly without a tool.
    print(response.content[0].text)

# Exercise: ask "What is 15% of 240, then double that, then add 7?"
# This single-step version can only call the tool once. Lesson 10 adds a loop.
