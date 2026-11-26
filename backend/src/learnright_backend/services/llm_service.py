"""
LLM Service

Responsible for all interactions with the Large Language Model (currently Groq).
This keeps LLM logic isolated from the rest of the application.
"""

from typing import Optional
import httpx
from loguru import logger

from learnright_backend.core.config import get_settings
from learnright_backend.core.exceptions import LLMServiceException

settings = get_settings()


class LLMService:
    def __init__(self):
        self.api_key = settings.GROQ_API_KEY
        self.model = settings.GROQ_MODEL or "llama-3.3-70b-versatile"
        self.base_url = "https://api.groq.com/openai/v1/chat/completions"

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.4,
        max_tokens: int = 1024,
    ) -> str:
        if not self.api_key or self.api_key.startswith("gsk_your"):
            logger.error("GROQ_API_KEY is missing or still has placeholder value")
            raise LLMServiceException("AI service is not configured properly")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.base_url,
                    json=payload,
                    headers=headers
                )

                if response.status_code == 404:
                    logger.error(f"Groq 404 Error. Model used: {self.model}")
                    raise LLMServiceException(
                        f"Model '{self.model}' not found. Please check GROQ_MODEL in .env"
                    )

                if response.status_code == 401:
                    raise LLMServiceException("Invalid Groq API Key")

                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"].strip()

        except httpx.HTTPStatusError as e:
            logger.error(f"Groq API HTTP error: {e.response.status_code} - {e.response.text}")
            raise LLMServiceException("AI service returned an error")
        except Exception as e:
            logger.error(f"Unexpected LLM error: {str(e)}")
            raise LLMServiceException("AI service is temporarily unavailable")


# Singleton
llm_service = LLMService()