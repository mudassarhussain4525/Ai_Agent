import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from openai import OpenAI
from dotenv import load_dotenv
import json

load_dotenv()

app = Flask(__name__)
CORS(app)

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),  # env se lo
    base_url="https://api.groq.com/openai/v1"
)

MODEL = "llama-3.1-8b-instant"

# simple memory
history = [
    {"role": "system", "content": "You are a helpful AI assistant."}
]


@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message")

    history.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model=MODEL,
        messages=history
    )

    reply = response.choices[0].message.content

    history.append({"role": "assistant", "content": reply})

    return jsonify({"reply": reply})


@app.route("/clear", methods=["POST"])
def clear():
    """Reset conversation history."""
    global history
    history = [
        {"role": "system", "content": "You are a helpful AI assistant."}
    ]
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    app.run(debug=True)