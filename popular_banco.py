import uuid
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from db import SessionLocal, QAModel
from embedding import gerar_embedding

def popular_banco():
    db: Session = SessionLocal()

    # Limpa todos os registros existentes
    db.query(QAModel).delete()
    db.commit()

    dados_teste = [
        {
            "pergunta": "Qual biblioteca usar para embeddings?",
            "resposta": "Você pode usar OpenAI Embeddings ou SentenceTransformers para gerar vetores de texto de alta qualidade."
        },
        {
            "pergunta": "Como gerar vetores de texto?",
            "resposta": "Utilize SentenceTransformers ou o modelo text-embedding-ada-002 da OpenAI para criar embeddings eficazes."
        },
        {
            "pergunta": "O que são embeddings?",
            "resposta": "Embeddings são representações vetoriais de textos, úteis para comparação semântica e busca por similaridade."
        }
    ]

    for item in dados_teste:
        emb = gerar_embedding(item["pergunta"] + " " + item["resposta"])

        qa = QAModel(
            id=str(uuid.uuid4()),
            pergunta=item["pergunta"],
            resposta=item["resposta"],
            embedding=emb,
            data_criacao=datetime.now(timezone.utc)
        )
        db.add(qa)

    db.commit()
    db.close()
    print("✅ Banco LIMPO e populado com novos dados de teste.")

if __name__ == "__main__":
    popular_banco()
