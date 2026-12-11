
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from database import initialize_database, save_message, get_last_messages
from llm import generate_reply, stream_reply

app = FastAPI(title="Generative AI Chatbot")

initialize_database()

class ChatInput(BaseModel):
    message: str = Field(min_length=1, max_length=4000)

@app.get("/")
def home():
    return {"message": "Welcome to AI Chatbot"}

@app.post("/chat")
def chat(data: ChatInput):
    save_message("user", data.message)

    messages = get_last_messages(10)
    reply = generate_reply(messages)

    save_message("assistant", reply)

    return {
        "user_message": data.message,
        "assistant_response": reply,
        "history": get_last_messages(10)
    }

@app.post("/chat/stream")
def chat_stream(data: ChatInput):
    save_message("user", data.message)
    messages = get_last_messages(10)

    def response_generator():
        full_response = ""

        for chunk in stream_reply(messages):
            full_response += chunk
            yield chunk

        save_message("assistant", full_response)

    return StreamingResponse(
        response_generator(),
        media_type="text/plain"
    )

app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)
