from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from db import get_db, QAModel
from embedding import gerar_embedding
from sqlalchemy import select
import numpy as np
import logging


app = FastAPI()

# Define um limite de distância vetorial (quanto menor, mais próximo)
DISTANCE_THRESHOLD = 0.7  # ajuste conforme necessário

class AnalisarRequest(BaseModel):
    resumo: str

@app.post("/awp")
def analisar(req: AnalisarRequest, db: Session = Depends(get_db)):
    texto = req.resumo
    embedding = gerar_embedding(texto)
    print("\n🔹 Embedding gerado para entrada:", embedding[:5], "...")  # mostra os primeiros valores

    logging.basicConfig(level=logging.INFO)
    logging.info(f"Texto recebido: {texto}")
    
    query = db.query(QAModel)
    resultados = []

    texto = req.resumo
    print(f"Texto recebido: {texto}")

    for registro in query:
        if registro.embedding is None:
            continue
        dist = np.linalg.norm(np.array(registro.embedding) - np.array(embedding))
        print(f"🧪 Comparando com: {registro.pergunta} | Distância: {dist:.4f}")

        # 🖨️ LOG DE DEPURAÇÃO
        print(f"Pergunta: {registro.pergunta}")
        print(f"Distância: {dist}")

        if dist <= DISTANCE_THRESHOLD:
            resultados.append({
                "id": str(registro.id),
                "pergunta": registro.pergunta,
                "resposta": registro.resposta,
                "distancia": round(dist, 4)
            })
            
    if not resultados:
        print("⚠️ Nenhuma resposta relevante encontrada.")
        return {"message": "Sem resposta"}

    melhores = sorted(resultados, key=lambda x: x["distancia"])
    print("✅ Melhor resultado:", melhores[0])
    return {"resposta": melhores[0]["resposta"], "distancia": melhores[0]["distancia"]}

