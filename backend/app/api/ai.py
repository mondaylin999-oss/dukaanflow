from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.deps import get_current_business, get_current_user
from app.db.session import get_db
from app.models import AIConversation, Business, User
from app.schemas.ai import AIConfirmRequest, AIMessageRequest, ExtractOrderRequest
from app.services.ai.pipeline import confirm_action, handle_message, validate_extraction
from app.services.ai.provider import get_provider

router = APIRouter(prefix="/api/ai", tags=["ai"])

ALLOWED_AUDIO_TYPES = {
    "audio/wav",
    "audio/x-wav",
    "audio/mpeg",
    "audio/mp3",
    "audio/webm",
    "audio/ogg",
    "audio/mp4",
    "audio/m4a",
    "video/webm",
}


@router.get("/status")
def ai_status():
    settings = get_settings()
    return {
        "mode": settings.assistant_mode,
        "label": settings.assistant_mode_label,
        "live_ai_enabled": settings.live_ai_enabled,
        "speech_to_text": "live" if settings.live_ai_enabled else "unavailable",
    }


@router.post("/message")
def ai_message(
    payload: AIMessageRequest,
    business: Business = Depends(get_current_business),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = handle_message(
        db,
        business=business,
        user=user,
        text=payload.text,
        conversation_id=payload.conversation_id,
        language=payload.language,
    )
    db.commit()
    return result


@router.post("/extract-order")
def extract_order(
    payload: ExtractOrderRequest,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    extraction, mode, label = get_provider().extract(payload.text, payload.language)
    extraction = validate_extraction(db, business.id, extraction)
    return {
        "provider_mode": mode,
        "provider_label": label,
        "extraction": extraction.model_dump(mode="json"),
    }


@router.post("/confirm")
def confirm_ai_action(
    payload: AIConfirmRequest,
    business: Business = Depends(get_current_business),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = confirm_action(
        db,
        business=business,
        user=user,
        conversation_id=payload.conversation_id,
        message_id=payload.message_id,
        extraction_override=payload.extraction,
    )
    db.commit()
    return result


@router.post("/transcribe")
async def transcribe_audio(
    file: UploadFile = File(...),
    business: Business = Depends(get_current_business),
    user: User = Depends(get_current_user),
):
    _ = business, user
    settings = get_settings()
    content_type = (file.content_type or "").lower()
    if content_type not in ALLOWED_AUDIO_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported audio type")
    data = await file.read()
    if len(data) > settings.max_audio_size_bytes:
        raise HTTPException(status_code=400, detail="Audio file is too large")
    text, mode, label = get_provider().transcribe(data, file.filename or "audio.webm", content_type)
    return {
        "text": text,
        "provider_mode": mode,
        "provider_label": label,
        "transcription_available": bool(text),
    }


@router.get("/conversations")
def list_conversations(
    business: Business = Depends(get_current_business),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversations = (
        db.query(AIConversation)
        .filter(AIConversation.business_id == business.id, AIConversation.user_id == user.id)
        .order_by(AIConversation.created_at.desc())
        .all()
    )
    return [
        {
            "id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at,
            "message_count": len(conversation.messages),
        }
        for conversation in conversations
    ]
