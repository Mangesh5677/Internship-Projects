
import os
import uuid
from pathlib import Path
from agent import AIAgent

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel
from groq import Groq
from multi_agent.workflow import MultiAgentWorkflow
from rag.rag_service import RAGService

load_dotenv()

app = FastAPI(
    title="Intelligent AI Assistant",
    description="RAG, AI Agents and Multi-Agent Application",
    version="1.0.0"
)

# Groq configuration
api_key = os.getenv("GROQ_API_KEY")
client = Groq(api_key=api_key) if api_key else None
ai_agent = AIAgent(client) if client else None

# RAG service
rag_service = RAGService()
multi_agent = (
    MultiAgentWorkflow(client, rag_service, ai_agent)
    if client and ai_agent
    else None
)

DOCUMENT_DIR = Path("documents")
DOCUMENT_DIR.mkdir(exist_ok=True)


class ChatRequest(BaseModel):
    message: str


class RAGRequest(BaseModel):
    question: str


@app.get("/")
def home():
    return {
        "message": "Welcome to Intelligent AI Assistant",
        "status": "Backend is running"
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


# Normal AI chat
@app.post("/chat")
def chat(request: ChatRequest):

    if client is None:
        raise HTTPException(500, "Groq API key is not configured")

    try:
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

        return {
            "answer": response.choices[0].message.content
        }

    except Exception:
        raise HTTPException(502, "AI service request failed")


# Upload PDF
@app.post("/rag/upload")
async def upload_pdf(file: UploadFile = File(...)):

    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(400, "Only PDF files are allowed")

    content = await file.read()

    if not content:
        raise HTTPException(400, "Uploaded PDF is empty")

    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(413, "PDF must be 10 MB or smaller")

    file_path = DOCUMENT_DIR / f"{uuid.uuid4()}.pdf"

    try:
        file_path.write_bytes(content)

        result = rag_service.process_pdf(str(file_path))

        return result

    except ValueError as error:
        raise HTTPException(400, str(error))

    except Exception:
        raise HTTPException(500, "PDF processing failed")

    finally:
        if file_path.exists():
            file_path.unlink()


# Ask question using RAG
@app.post("/rag/ask")
def ask_question(request: RAGRequest):

    if client is None:
        raise HTTPException(500, "Groq API key is not configured")

    if not request.question.strip():
        raise HTTPException(400, "Question cannot be empty")

    try:
        context = rag_service.ask_question(request.question)

        if context == "No relevant documents found.":
            return {
                "answer": "No documents have been uploaded yet.",
                "context": []
            }

        response = client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Answer using the provided document context. "
                        "If the answer is not present in the context, "
                        "say that the uploaded documents do not contain "
                        "enough information. Do not invent facts."
                    )
                },
                {
                    "role": "user",
                    "content": (
                        f"Document context:\n{context}\n\n"
                        f"Question: {request.question}"
                    )
                }
            ]
        )

        return {
            "answer": response.choices[0].message.content,
            "context": context
        }

    except Exception:
        raise HTTPException(502, "RAG question processing failed")
@app.post("/agent/chat")
def agent_chat(request: ChatRequest):

    if ai_agent is None:
        raise HTTPException(
            status_code=500,
            detail="Groq API key is not configured"
        )

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:
        answer = ai_agent.run(request.message)

        return {
            "question": request.message,
            "answer": answer
        }

    except Exception as error:
        import traceback

        print("========== AGENT ERROR ==========")
        print(repr(error))
        traceback.print_exc()
        print("=================================")

        raise HTTPException(
            status_code=502,
            detail=str(error)
        )
@app.post("/multi-agent/chat")
def multi_agent_chat(request: ChatRequest):

    if multi_agent is None:
        raise HTTPException(
            status_code=500,
            detail="Multi-agent workflow is not configured"
        )

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:
        result = multi_agent.run(request.message)

        return {
            "question": request.message,
            "selected_agent": result["route"],
            "answer": result["answer"]
        }

    except Exception as error:
        import traceback
        print("MULTI-AGENT ERROR:", repr(error))
        traceback.print_exc()

        raise HTTPException(
            status_code=502,
            detail="Multi-agent workflow failed"
        )