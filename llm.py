
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-flash-latest")

client = None

if API_KEY:
    client = genai.Client(
        api_key=API_KEY,
        http_options=types.HttpOptions(api_version="v1beta")
    )

SYSTEM_PROMPT = """
You are a helpful AI chatbot.
Give clear, friendly and accurate answers.
If you do not know something, say so.
Never invent facts.
"""

def fallback_response(message):
    return "AI mode is unavailable. You said: " + message

def build_prompt(messages):
    conversation = SYSTEM_PROMPT + "\n\n"

    for item in messages[-10:]:
        conversation += item["role"] + ": "
        conversation += item["content"] + "\n"

    conversation += "assistant:"
    return conversation

def generate_reply(messages):
    if client is None:
        return fallback_response(messages[-1]["content"])

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=build_prompt(messages),
            config=types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=512
            )
        )

        if not response.text:
            return "I could not generate a response. Please try again."

        return response.text

    except Exception:
        return "AI service is temporarily unavailable. Please try again."

def stream_reply(messages):
    if client is None:
        yield fallback_response(messages[-1]["content"])
        return

    try:
        stream = client.models.generate_content_stream(
            model=MODEL_NAME,
            contents=build_prompt(messages),
            config=types.GenerateContentConfig(
                temperature=0.7,
                max_output_tokens=512
            )
        )

        for chunk in stream:
            if chunk.text:
                yield chunk.text

    except Exception:
        yield "AI service is temporarily unavailable."
