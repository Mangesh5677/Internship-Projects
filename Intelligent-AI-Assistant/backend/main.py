
import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from groq import Groq

load_dotenv()

app = FastAPI(
    title="Intelligent AI Assistant",
    description="RAG, AI Agents and Multi-Agent Application",
    version="1.0.0"
)

class ChatRequest(BaseModel):
    message: str

@app.get("/")
def home():
    return {
        "message": "Welcome to Intelligent AI Assistant",
        "status": "Backend is running"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/chat")
def chat(request: ChatRequest):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="Groq API key is not configured"
        )

    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful AI assistant."
                },
                {
                    "role": "user",
                    "content": request.message
                }
            ]
        )

        answer = response.choices[0].message.content

        return {"answer": answer}

    except Exception:
        raise HTTPException(
            status_code=502,
            detail="AI service request failed"
        )
