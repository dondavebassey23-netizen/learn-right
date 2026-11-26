"""
Base class for all SQLAlchemy models.

All database models in the project should inherit from this Base class.
"""

from sqlalchemy.orm import DeclarativeBase, declared_attr


class Base(DeclarativeBase):
    """
    Base class for SQLAlchemy models.
    
    This class provides common functionality that every model can inherit.
    """

    # Generate __tablename__ automatically from the class name
    # Example: class Student(Base) → table name = "students"
    @declared_attr.directive
    def __tablename__(cls) -> str:
        return cls.__name__.lower() + "s"