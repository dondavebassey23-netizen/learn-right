"""
Message Processor

Handles incoming WhatsApp messages and decides how to respond.
This is the brain of the WhatsApp bot.
"""

from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from learnright_backend.services.whatsapp_service import whatsapp_service
from learnright_backend.services.student_service import StudentService
from learnright_backend.services.learning_service import LearningService
from learnright_backend.services.content_service import ContentService


class MessageProcessor:
    """
    Processes incoming WhatsApp messages and generates replies.
    """

    def __init__(self, db: AsyncSession):
        self.db = db
        self.student_service = StudentService(db)
        self.learning_service = LearningService(db)
        self.content_service = ContentService(db)

    async def process_incoming_message(
        self,
        from_number: str,
        message_text: str,
        message_id: Optional[str] = None
    ) -> None:
        """
        Main entry point for handling a new WhatsApp message.
        """
        message_text = message_text.strip().lower()
        logger.info(f"Incoming message from {from_number}: {message_text}")

        # Find student by phone number
        student = await self.student_service.get_by_phone(from_number)

        # === Simple Command Handling (MVP) ===

        if message_text in ["hi", "hello", "hey", "start", "menu"]:
            await self._send_welcome(from_number, student)
            return

        if message_text in ["help", "commands"]:
            await self._send_help(from_number)
            return

        if message_text.startswith("learn") or message_text == "topics":
            await self._send_topics(from_number)
            return

        # Default fallback
        await whatsapp_service.send_text_message(
            to=from_number,
            message=(
                "I didn't understand that.\n\n"
                "Type *menu* to see what I can do.\n"
                "Type *topics* to see available subjects."
            )
        )

    async def _send_welcome(self, to: str, student) -> None:
        if student and student.user:
            name = student.user.full_name
        else:
            name = "there"

        message = (
            f"Hello {name}! 👋\n\n"
            "Welcome to *LearnRight*.\n"
            "I help you learn Mathematics step by step.\n\n"
            "Available commands:\n"
            "• *topics* – See available topics\n"
            "• *help* – Show help\n"
            "• *menu* – Show this message again"
        )
        await whatsapp_service.send_text_message(to=to, message=message)

    async def _send_help(self, to: str) -> None:
        message = (
            "*LearnRight Help*\n\n"
            "Here are the things you can do:\n\n"
            "• Type *topics* to see Mathematics topics\n"
            "• Type *menu* to go back to the main menu\n"
            "• Type *help* to see this message\n\n"
            "More features coming soon!"
        )
        await whatsapp_service.send_text_message(to=to, message=message)

    async def _send_topics(self, to: str) -> None:
        topics = await self.content_service.get_all_topics(limit=10)

        if not topics:
            await whatsapp_service.send_text_message(
                to=to,
                message="No topics available at the moment. Please check back later."
            )
            return

        lines = ["*Available Topics:*\n"]
        for i, topic in enumerate(topics, start=1):
            lines.append(f"{i}. {topic.title}")

        lines.append("\nReply with the number or name of the topic you want to learn.")
        await whatsapp_service.send_text_message(to=to, message="\n".join(lines))