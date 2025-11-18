# verificar_distancias.py
from db import SessionLocal, QAModel
from embedding import gerar_embedding
import numpy as np

texto_teste = "Pergunta: Qual biblioteca usar para embeddings?\nResposta: Você pode usar OpenAI Embeddings ou SentenceTransformers para gerar vetores de texto de alta qualidade."

session = SessionLocal()
emb_teste = gerar_embedding(texto_teste)

for item in session.query(QAModel):
    dist = np.linalg.norm(np.array(item.embedding) - np.array(emb_teste))
    print(f"Pergunta: {item.pergunta}\nDistância: {dist:.4f}\n")
