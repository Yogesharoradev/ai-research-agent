from sqlalchemy import  Integer, String, Text , ForeignKey
from app.db.base import Base
from sqlalchemy.orm import Mapped, mapped_column , relationship





class SourceModel(Base):
    __tablename__ = "source"

    id : Mapped[int] = mapped_column(primary_key=True ,  autoincrement=True)
    research_id : Mapped[int] = mapped_column(Integer, ForeignKey("research.id") , nullable=False )
    title : Mapped[str] = mapped_column(String(255), nullable=False)
    url : Mapped[str] = mapped_column(String(2083), nullable=False)
    content : Mapped[str] = mapped_column(Text, nullable=False)

    research = relationship("ResearchModel", back_populates="sources")