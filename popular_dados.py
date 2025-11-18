# popular_dados.py
from db import SessionLocal, QAModel
from embedding import gerar_embedding
from datetime import datetime, UTC
import uuid

dados = [
    {
        "pergunta": "Qual biblioteca usar para embeddings?",
        "resposta": "Você pode usar OpenAI Embeddings ou SentenceTransformers."
    },
    {
        "pergunta": "Como implementar RAG com LlamaIndex?",
        "resposta": "Use LlamaIndex com um índice e uma LLM como o GPT-4."
    }
]

db = SessionLocal()
for item in dados:
    emb = gerar_embedding(f"{item['pergunta']} {item['resposta']}")
    qa = QAModel(
        id=str(uuid.uuid4()),
        pergunta=item["pergunta"],
        resposta=item["resposta"],
        embedding=emb,
        data_criacao=datetime.now(UTC)
    )
    db.add(qa)

db.commit()
db.close()
