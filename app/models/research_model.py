
from datetime import datetime, timezone

from app.db.base import Base
from sqlalchemy import String, Text, DateTime 
from sqlalchemy.orm import Mapped, mapped_column  , relationship


class ResearchModel(Base):
    __tablename__ = "research"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    query: Mapped[str] = mapped_column(
        String(1000),
        nullable=False
    )

    answer: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    sources = relationship("SourceModel", back_populates="research"  , cascade = "all , delete-orphan" )
    
