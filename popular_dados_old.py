import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from db import SessionLocal, QAModel
from embedding import gerar_embedding

# Dados fictícios
dados_qa = [
    {
        "pergunta": "Como implementar RAG com LlamaIndex?",
        "resposta": "Você pode usar o LlamaIndex com um índice baseado em documentos e uma LLM como o GPT-4.",
    },
    {
        "pergunta": "Qual biblioteca usar para embeddings?",
        "resposta": "Recomenda-se usar SentenceTransformers ou OpenAI Embeddings.",
    },
    {
        "pergunta": "Como armazenar vetores no PostgreSQL?",
        "resposta": "Utilize a extensão pgvector e defina colunas como 'vector(1536)'.",
    }
]

def popular_banco():
    db: Session = SessionLocal()
    try:
        for item in dados_qa:
            emb = gerar_embedding(f"{item['pergunta']} {item['resposta']}")
            qa = QAModel(
                id=str(uuid.uuid4()),
                pergunta=item["pergunta"],
                resposta=item["resposta"],
                embedding=emb,
                data_criacao=datetime.now()
            )
            db.add(qa)
        db.commit()
        print("✅ Banco populado com dados fictícios.")
    finally:
        db.close()

if __name__ == "__main__":
    popular_banco()
