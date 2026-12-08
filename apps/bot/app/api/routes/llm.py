"""LLM chat routes."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app.models import ChatRequest, ChatResponse
from app.services.llm_service import get_llm_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/chat", tags=["llm"])


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    """Generate a chat response using the LLM."""
    try:
        service = get_llm_service()
        # Convert ChatMessage objects to dicts
        history_dicts = [
            {"role": msg.role, "content": msg.content}
            for msg in (request.history or [])
        ]
        response_text = service.chat(
            message=request.message,
            history=history_dicts
        )
        return ChatResponse(response=response_text)
    except Exception as e:
        logger.error(f"Chat generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    """Stream chat responses using the LLM."""
    try:
        service = get_llm_service()
        # Convert ChatMessage objects to dicts
        history_dicts = [
            {"role": msg.role, "content": msg.content}
            for msg in (request.history or [])
        ]
        
        async def generate():
            async for chunk in service.chat_stream(
                message=request.message,
                history=history_dicts
            ):
                yield chunk
        
        return StreamingResponse(
            generate(),
            media_type="text/plain"
        )
    except Exception as e:
        logger.error(f"Chat streaming failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
