from mcp.server.fastmcp import FastMCP
from group_controller import GroupController
from datetime import datetime
from send_sandeco import SendSandeco
import requests
import os

mcp = FastMCP("evoapi_mcp")

@mcp.tool(name="get_groups")
def get_groups() -> str:
    controller = GroupController()
    groups = controller.fetch_groups()
    return "\n".join([f"Grupo ID: {g.group_id}, Nome: {g.name}" for g in groups])

@mcp.tool(name="get_group_messages")
def get_group_messages(group_id: str, start_date: str, end_date: str) -> str:
    controller = GroupController()
    messages = controller.get_messages(group_id, start_date, end_date)
    formatted = []
    for msg in messages:
        formatted.append(
            f"Mensagem -----------------------------------\n"
            f"Usuário: {msg.push_name}\n"
            f"Data e hora: {datetime.fromtimestamp(msg.message_timestamp).strftime('%d/%m/%Y %H:%M:%S')}\n"
            f"Tipo: {msg.message_type}\n"
            f"Texto: {msg.get_text()}"
        )
    return "\n".join(formatted)

def _send_message(recipient: str, message: str) -> str:
    try:
        SendSandeco().textMessage(recipient, message)
        return "Mensagem enviada com sucesso"
    except Exception as e:
        return f"Erro ao enviar mensagem: {e}"

def _send_media_message(method, recipient: str, file_path: str, caption: str = "") -> str:
    try:
        send = SendSandeco()
        getattr(send, method)(recipient, file_path, caption)
        return f"{method.capitalize()} enviado com sucesso"
    except Exception as e:
        return f"Erro ao enviar {method}: {e}"

@mcp.tool(name="send_message_to_group")
def send_message_to_group(group_id: str, message: str) -> str:
    return _send_message(group_id, message)

@mcp.tool(name="send_message_to_phone")
def send_message_to_phone(cellphone: str, message: str) -> str:
    return _send_message(cellphone, message)

@mcp.tool(name="send_image")
def send_image(recipient: str, image_path: str, caption: str = "") -> str:
    return _send_media_message("image", recipient, image_path, caption)

@mcp.tool(name="send_audio")
def send_audio(recipient: str, audio_path: str, caption: str = "") -> str:
    return _send_media_message("audio", recipient, audio_path, caption)

@mcp.tool(name="send_video")
def send_video(recipient: str, video_path: str, caption: str = "") -> str:
    return _send_media_message("video", recipient, video_path, caption)

@mcp.tool(name="send_document")
def send_document(recipient: str, document_path: str, caption: str = "") -> str:
    return _send_media_message("document", recipient, document_path, caption)

@mcp.tool(name="send_pdf")
def send_pdf(recipient: str, pdf_path: str, caption: str = "") -> str:
    return _send_media_message("PDF", recipient, pdf_path, caption)

@mcp.tool(name="catalogar_qas")
def catalogar_qas(group_id: str, start_date: str, end_date: str) -> str:
    try:
        resumo = get_group_messages(group_id, start_date, end_date)
        response = requests.post("http://localhost:8000/analisar", json={"grupo": group_id, "resumo": resumo}, timeout=30)
        response.raise_for_status()
        return f"✅ {response.json().get('qtd', 0)} perguntas/respostas extraídas e salvas com sucesso."
    except Exception as e:
        return f"❌ Erro ao catalogar Q&As: {str(e)}"

@mcp.tool(name="buscar_qas")
def buscar_qas(consulta: str, top_k: int = 3) -> str:
    try:
        response = requests.post("http://localhost:8000/buscar", json={"consulta": consulta, "top_k": top_k})
        response.raise_for_status()
        resultados = response.json()
        return "\n".join([f"P: {r['pergunta']}\nR: {r['respostas'][0]}" for r in resultados]) or "Nenhum resultado encontrado."
    except Exception as e:
        return f"Erro na busca semântica: {e}"

if __name__ == "__main__":
    mcp.run(transport='stdio')
