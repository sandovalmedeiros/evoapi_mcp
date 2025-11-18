# popular_dados_simulado.py

import uuid
from datetime import datetime, timezone
from db import SessionLocal, QAModel
from embedding import gerar_embedding

DADOS_EXEMPLO = [
    {
        "pergunta": "Qual biblioteca usar para embeddings?",
        "resposta": "Você pode usar OpenAI Embeddings ou SentenceTransformers para gerar vetores de texto de alta qualidade.",
    },
    {
        "pergunta": "Como gerar embeddings com OpenAI?",
        "resposta": "Utilize o modelo 'text-embedding-ada-002' da OpenAI com a API oficial.",
    },
    {
        "pergunta": "O que são embeddings de texto?",
        "resposta": "Embeddings de texto são representações vetoriais que capturam o significado semântico das palavras.",
    }
]

def popular_banco():
    db = SessionLocal()
    try:
        print("🧹 Limpando dados existentes...")
        db.query(QAModel).delete()
        db.commit()

        print("🚀 Inserindo dados simulados...")
        for item in DADOS_EXEMPLO:
            emb = gerar_embedding(f"{item['pergunta']}\n{item['resposta']}")
            qa = QAModel(
                id=str(uuid.uuid4()),
                pergunta=item["pergunta"],
                resposta=item["resposta"],
                embedding=emb,
                data_criacao=datetime.now(timezone.utc)
            )
            db.add(qa)

        db.commit()
        print("✅ Base de dados simulada populada com sucesso.")
    finally:
        db.close()

if __name__ == "__main__":
    popular_banco()
