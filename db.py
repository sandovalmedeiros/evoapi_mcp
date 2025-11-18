# db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from pgvector.sqlalchemy import Vector
from models import Base
import os
from dotenv import load_dotenv

from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base
#from sqlalchemy_pgvector.sqlalchemy import Vector
from pgvector.sqlalchemy import Vector
from datetime import datetime
import uuid

Base = declarative_base()

class QAModel(Base):
    __tablename__ = "qa"
    __table_args__ = {"schema": "agenteqa"}

    id = Column(UUID(as_uuid=False), primary_key=True)
    pergunta = Column(String, nullable=False)
    resposta = Column(String, nullable=False)
    embedding = Column(Vector(1536), nullable=False)
    data_criacao = Column(DateTime, default=datetime.utcnow)

    
#class QAModel(Base):
#    __tablename__ = "qa"
#    __table_args__ = {"schema": "agenteqa"}

#    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
#    pergunta = Column(String)
#    resposta = Column(String)
#    embedding = Column(Vector(1536))  # <- ESSENCIAL para leitura correta

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")  # Exemplo: postgresql+psycopg2://user:pass@localhost:5433/agente_qa

engine = create_engine(DATABASE_URL)

# Não precisa mais de register_vector
SessionLocal = scoped_session(sessionmaker(bind=engine))

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    Base.metadata.create_all(bind=engine)

__all__ = ["SessionLocal", "QAModel"]

