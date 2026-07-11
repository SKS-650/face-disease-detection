"""
AI Chat API routes.

POST /api/v1/chat     — send a message, get a reply
GET  /api/v1/chat/status — check whether GPT is available
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

from app.backend.services.chat_service import chat_service

router = APIRouter()


# ── Schemas ───────────────────────────────────────────────────────────────────
class ChatMessage(BaseModel):
    role: str       # "user" | "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: List[ChatMessage] = []
    language: str = "Auto-detect"
    model: str = "gpt-4o"


class ChatResponse(BaseModel):
    model_config = {"protected_namespaces": ()}

    reply: str
    model_used: str   # actual model name, or "offline"
    is_gpt: bool      # True when GPT responded, False when offline KB was used


class StatusResponse(BaseModel):
    gpt_available: bool
    model: str
    message: str


# ── Status endpoint ───────────────────────────────────────────────────────────
@router.get("/status", response_model=StatusResponse)
def chat_status():
    """
    Frontend polls this to show GPT / offline badge without sending a message.
    """
    online = chat_service.is_online
    return StatusResponse(
        gpt_available=online,
        model="gpt-4o" if online else "offline",
        message=(
            "✅ OpenAI GPT is connected and ready."
            if online
            else "📴 No API key found — using offline knowledge base."
        ),
    )


# ── Chat endpoint ─────────────────────────────────────────────────────────────
@router.post("", response_model=ChatResponse)
@router.post("/", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest):
    """
    Sends a message to the GPT health assistant.
    Falls back to offline keyword KB when API key is absent/invalid.
    """
    if not payload.message or not payload.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    try:
        history_dicts = [
            {"role": m.role, "content": m.content}
            for m in payload.history
        ]
        reply = chat_service.chat(
            message=payload.message.strip(),
            history=history_dicts,
            language=payload.language,
            model=payload.model,
        )

        # Determine which engine actually answered
        is_gpt = (
            chat_service.is_online
            and payload.model != "offline"
            and not reply.startswith("⚠️")        # error replies use offline KB
        )
        model_used = payload.model if is_gpt else "offline"

        return ChatResponse(reply=reply, model_used=model_used, is_gpt=is_gpt)

    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
