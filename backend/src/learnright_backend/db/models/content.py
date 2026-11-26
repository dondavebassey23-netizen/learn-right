"""
Content-related models (for future expansion).
For MVP we mostly use static JSON files, but this prepares us for dynamic content.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import String, Text, Integer, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from learnright_backend.db.base import Base


class Topic(Base):
    """
    Represents a learning topic (e.g. Linear Equations).
    """

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    topic_id: Mapped[str] = mapped_column(String(100), unique=True, index=True)  # slug
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    subject: Mapped[str] = mapped_column(String(50), default="mathematics")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    difficulty: Mapped[str] = mapped_column(String(30), default="beginner")  # beginner | intermediate | advanced
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now()
    )