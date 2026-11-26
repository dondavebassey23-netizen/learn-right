"""
WhatsApp Webhook Router

Handles verification and incoming messages from Meta.
"""

from fastapi import APIRouter, Request, Query, HTTPException, status
from loguru import logger

from learnright_backend.core.config import get_settings
from learnright_backend.api.deps import DBSession
from learnright_backend.services.message_processor import MessageProcessor

settings = get_settings()
router = APIRouter()


@router.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(..., alias="hub.mode"),
    hub_challenge: str = Query(..., alias="hub.challenge"),
    hub_verify_token: str = Query(..., alias="hub.verify_token"),
):
    """
    Webhook verification endpoint required by Meta.
    """
    if hub_mode == "subscribe" and hub_verify_token == settings.WHATSAPP_VERIFY_TOKEN:
        logger.info("WhatsApp webhook verified successfully")
        return int(hub_challenge)

    logger.warning("WhatsApp webhook verification failed")
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Verification failed")


@router.post("/webhook")
async def receive_message(
    request: Request,
    db: DBSession,
):
    """
    Receive incoming WhatsApp messages.
    """
    body = await request.json()
    logger.debug(f"Incoming WhatsApp webhook: {body}")

    try:
        # Extract message data from Meta's payload structure
        entry = body.get("entry", [])[0]
        changes = entry.get("changes", [])[0]
        value = changes.get("value", {})
        messages = value.get("messages")

        if not messages:
            # This can be a status update, ignore
            return {"status": "ok"}

        message = messages[0]
        from_number = message.get("from")          # e.g. 2348012345678
        message_type = message.get("type")
        message_id = message.get("id")

        if message_type != "text":
            # For MVP we only handle text messages
            return {"status": "ok"}

        message_text = message.get("text", {}).get("body", "")

        # Process the message
        processor = MessageProcessor(db)
        await processor.process_incoming_message(
            from_number=from_number,
            message_text=message_text,
            message_id=message_id
        )

    except Exception as e:
        logger.exception(f"Error processing WhatsApp message: {e}")

    # Always return 200 quickly to Meta
    return {"status": "ok"}