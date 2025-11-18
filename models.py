# models.py
from sqlalchemy import Column, String, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector
#from sqlalchemy_pgvector.sqlalchemy import Vector
from datetime import datetime
import uuid

Base = declarative_base()

class Question(Base):
    __tablename__ = "questions"
    __table_args__ = {"schema": "agenteqa"}
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    texto = Column(String, nullable=False)
    autor = Column(String, nullable=True)
    grupo = Column(String, nullable=False)
    embedding = Column(Vector(1536), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    answers = relationship("Answer", back_populates="question")

class Answer(Base):
    __tablename__ = "answers"
    __table_args__ = {"schema": "agenteqa"}
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    texto = Column(String, nullable=False)
    autor = Column(String, nullable=True)
    pergunta_id = Column(String, ForeignKey("agenteqa.questions.id"), nullable=False)

    question = relationship("Question", back_populates="answers")
