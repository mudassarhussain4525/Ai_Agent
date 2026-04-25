"""
=============================================================
  AI AGENT - Advanced Programming Assignment
  Groq API (OpenAI Compatible)
=============================================================
"""
import os
import json
import math
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

# ─────────────────────────────────────────────
# 1. CLIENT SETUP
# ─────────────────────────────────────────────
client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"), # ⚠️ yahan NEW key lagao
    base_url="https://api.groq.com/openai/v1",
)

MODEL = "llama-3.1-8b-instant"


# ─────────────────────────────────────────────
# 2. TOOLS
# ─────────────────────────────────────────────

def get_current_time():
    now = datetime.now()
    return f"Current date & time: {now.strftime('%A, %d %B %Y — %I:%M %p')}"


def calculator(expression):
    try:
        allowed = {k: getattr(math, k) for k in dir(math) if not k.startswith("_")}
        allowed["abs"] = abs
        result = eval(expression, {"__builtins__": {}}, allowed)
        return f"Result: {result}"
    except Exception as e:
        return f"Error: {str(e)}"


def get_weather(city):
    data = {
        "karachi": "Sunny 34°C",
        "lahore": "Cloudy 28°C",
        "islamabad": "Rainy 22°C",
    }
    return data.get(city.lower(), "City not found")


def word_count(text):
    return f"Words: {len(text.split())}, Characters: {len(text)}"


# ─────────────────────────────────────────────
# 3. TOOL SCHEMA
# ─────────────────────────────────────────────

tools = [
    {
        "type": "function",
        "function": {
            "name": "calculator",
            "description": "Solve math expressions",
            "parameters": {
                "type": "object",
                "properties": {
                    "expression": {"type": "string"}
                },
                "required": ["expression"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get weather",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string"}
                },
                "required": ["city"]
            }
        }
    }
]


# ─────────────────────────────────────────────
# 4. TOOL EXECUTOR
# ─────────────────────────────────────────────

def execute_tool(name, args):
    if name == "calculator":
        return calculator(args["expression"])
    elif name == "get_weather":
        return get_weather(args["city"])
    return "Unknown tool"


# ─────────────────────────────────────────────
# 5. AGENT LOOP
# ─────────────────────────────────────────────

def run_agent(user_input, history):
    history.append({"role": "user", "content": user_input})

    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=history,
            tools=tools,
            tool_choice="auto"
        )

        msg = response.choices[0].message

        # Tool call
        if msg.tool_calls:
            history.append({
                "role": "assistant",
                "tool_calls": msg.tool_calls
            })

            for call in msg.tool_calls:
                name = call.function.name
                args = json.loads(call.function.arguments)

                result = execute_tool(name, args)

                history.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": result
                })
        else:
            history.append({"role": "assistant", "content": msg.content})
            print("\nAI:", msg.content)
            break


# ─────────────────────────────────────────────
# 6. MAIN
# ─────────────────────────────────────────────

def main():
    history = [
        {
            "role": "system",
            "content": "You are an AI agent. Use tools when needed."
        }
    ]

    print("AI Agent Started (type 'exit' to quit)\n")

    while True:
        user = input("You: ")

        if user.lower() in ["exit", "quit"]:
            break

        run_agent(user, history)


if __name__ == "__main__":
    main()