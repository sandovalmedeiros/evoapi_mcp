# main.py
from fastapi import FastAPI, HTTPException, Body
from pydantic import BaseModel
from sqlalchemy.orm import Session
from db import get_db, init_db
from models import Question, Answer
from openai_utils import extract_qas, get_embedding
from fastapi import Depends
import uuid

app = FastAPI()

class AnalisarRequest(BaseModel):
    grupo: str
    resumo: str

class BuscarRequest(BaseModel):
    consulta: str
    top_k: int = 5

@app.on_event("startup")
def startup():
    init_db()

@app.post("/analisar")
def analisar(req: AnalisarRequest, db: Session = Depends(get_db)):
    try:
        qas = extract_qas(req.resumo, req.grupo)
        for qa in qas:
            q_embedding = get_embedding(qa["pergunta"])
            question = Question(
                id=str(uuid.uuid4()),
                texto=qa["pergunta"],
                grupo=req.grupo,
                autor=qa["autor_pergunta"],
                embedding=q_embedding
            )
            db.add(question)
            db.flush()
            for r, a in zip(qa["respostas"], qa["autores_respostas"]):
                answer = Answer(
                    id=str(uuid.uuid4()),
                    texto=r,
                    autor=a,
                    pergunta_id=question.id
                )
                db.add(answer)
        db.commit()
        return {"status": "ok", "qtd": len(qas)}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/buscar")
def buscar(req: BuscarRequest, db: Session = Depends(get_db)):
    from models import Question
    import numpy as np

    emb = get_embedding(req.consulta)
    results = db.query(Question).order_by(Question.embedding.cosine_distance(emb)).limit(req.top_k).all()
    return [{"pergunta": q.texto, "autor": q.autor, "respostas": [a.texto for a in q.answers]} for q in results]
