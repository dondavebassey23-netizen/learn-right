"""
WhatsApp Service

Handles all communication with the WhatsApp Cloud API.
"""

from typing import Optional, Dict, Any
import httpx
from loguru import logger

from learnright_backend.core.config import get_settings
from learnright_backend.core.exceptions import LearnRightException

settings = get_settings()


class WhatsAppService:
    """
    Service for sending messages via WhatsApp Cloud API.
    """

    def __init__(self):
        self.token = settings.WHATSAPP_TOKEN
        self.phone_number_id = settings.WHATSAPP_PHONE_NUMBER_ID
        self.api_version = settings.WHATSAPP_API_VERSION
        self.base_url = f"https://graph.facebook.com/{self.api_version}/{self.phone_number_id}"

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    async def send_text_message(self, to: str, message: str) -> Dict[str, Any]:
        """
        Send a simple text message to a WhatsApp user.
        `to` should be in international format without '+' (e.g. 2348012345678)
        """
        if not self.token or not self.phone_number_id:
            logger.error("WhatsApp credentials are missing")
            raise LearnRightException(
                message="WhatsApp service is not configured",
                status_code=503
            )

        # Clean the number
        to = to.replace("+", "").replace(" ", "").strip()

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to,
            "type": "text",
            "text": {
                "preview_url": False,
                "body": message
            }
        }

        url = f"{self.base_url}/messages"

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, json=payload, headers=self._get_headers())
                response.raise_for_status()
                data = response.json()
                logger.info(f"WhatsApp message sent to {to}")
                return data

        except httpx.HTTPStatusError as e:
            logger.error(f"WhatsApp API error: {e.response.status_code} - {e.response.text}")
            raise LearnRightException(
                message="Failed to send WhatsApp message",
                status_code=502
            )
        except Exception as e:
            logger.error(f"Unexpected WhatsApp error: {str(e)}")
            raise LearnRightException(
                message="WhatsApp service temporarily unavailable",
                status_code=503
            )

    async def send_template_message(
        self,
        to: str,
        template_name: str,
        language_code: str = "en",
        components: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        Send a pre-approved template message.
        Useful for the first message or notifications.
        """
        to = to.replace("+", "").replace(" ", "").strip()

        payload = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": language_code
                }
            }
        }

        if components:
            payload["template"]["components"] = components

        url = f"{self.base_url}/messages"

        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload, headers=self._get_headers())
            response.raise_for_status()
            return response.json()


# Singleton instance
whatsapp_service = WhatsAppService()