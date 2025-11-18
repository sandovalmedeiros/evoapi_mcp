# openai_utils.py
import openai
import os
import json
from typing import List
from dotenv import load_dotenv

load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

MODEL_QA = "gpt-4o"
MODEL_EMBEDDING = "text-embedding-3-small"


def extract_qas(resumo: str, grupo: str) -> List[dict]:
    prompt = f"""
A seguir está um resumo de mensagens do grupo '{grupo}'.
Extraia todas as perguntas feitas e associe suas respectivas respostas.
Retorne um JSON com este formato:

[
  {{
    "pergunta": "...",
    "autor_pergunta": "...",
    "respostas": ["...", "..."],
    "autores_respostas": ["...", "..."]
  }}
]

Resumo:
{resumo}
"""
    response = openai.ChatCompletion.create(
        model=MODEL_QA,
        messages=[{"role": "user", "content": prompt}]
    )
    content = response.choices[0].message.content
    return json.loads(content)

def get_embedding(texto: str) -> List[float]:
    response = openai.Embedding.create(
        input=texto,
        model=MODEL_EMBEDDING
    )
    return response["data"][0]["embedding"]
