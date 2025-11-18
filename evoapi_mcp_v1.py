#Path: evoapi_mcp\evoapi_mcp.py

from mcp.server.fastmcp import FastMCP
from group_controller import GroupController
from datetime import datetime
from send_sandeco import SendSandeco
import requests

# Inicializa o servidor FastMCP com nome "evoapi_mcp"
# O nome do servidor é utilizado para identificar a instância do MCP
mcp = FastMCP("evoapi_mcp")

@mcp.tool(name="get_groups")
def get_groups() -> str:
    """
    Recupera e retorna uma lista formatada de grupos do WhatsApp disponíveis.

    Esta ferramenta permite ao agente obter os grupos cadastrados, exibindo
    informações relevantes como o ID do grupo e seu nome, em formato textual.
    A resposta pode ser usada para seleção posterior de um grupo para envio
    de mensagens.

    Returns:
        str: Lista de grupos no formato:
            "Grupo ID: <id>, Nome: <nome>\n"
    """
    controller = GroupController()
    groups = controller.fetch_groups()

    string_groups = ""
    for grupo in groups:
        string_groups += f"Grupo ID: {grupo.group_id}, Nome: {grupo.name}\n"

    return string_groups

@mcp.tool(name="get_group_messages")
def get_group_messages(group_id: str, start_date: str, end_date: str) -> str:
    """
    Recupera as mensagens enviadas em um grupo do WhatsApp dentro de um intervalo de datas especificado.

    Esta ferramenta permite ao agente acessar o histórico de conversas de um grupo,
    retornando as mensagens publicadas entre `start_date` e `end_date`, com detalhes 
    como remetente, horário, tipo da mensagem e conteúdo textual.

    Args:
        group_id (str): Identificador único do grupo do WhatsApp.
        start_date (str): Data e hora de início no formato 'YYYY-MM-DD HH:MM:SS'.
        end_date (str): Data e hora de término no formato 'YYYY-MM-DD HH:MM:SS'.

    Returns:
        str: Lista de mensagens formatadas, com os campos:
            - Usuário
            - Data e hora
            - Tipo da mensagem
            - Texto

        Cada mensagem é separada por um delimitador visual.
    """
    controller = GroupController()
    messages = controller.get_messages(group_id, start_date, end_date)
    
    messages_string = ""
    for message in messages:
        messages_string += f"Mensagem -----------------------------------\n"
        messages_string += f"Usuário: {message.push_name}\n"
        messages_string += f"Data e hora: {datetime.fromtimestamp(message.message_timestamp).strftime('%d/%m/%Y %H:%M:%S')}\n"
        messages_string += f"Tipo: {message.message_type}\n"
        messages_string += f"Texto: {message.get_text()}\n"

    return messages_string

def _send_message(recipient: str, message: str) -> str:
    """
    Método privado que encapsula a lógica comum de envio de mensagens.

    Args:
        recipient (str): ID do destinatário (grupo ou número de telefone)
        message (str): Conteúdo da mensagem

    Returns:
        str: Mensagem de sucesso ou erro
    """
    send = SendSandeco()
    try:
        send.textMessage(recipient, message)
        return "Mensagem enviada com sucesso"
    except Exception as e:
        return f"Erro ao enviar mensagem: {e}"

@mcp.tool(name="send_message_to_group")
def send_message_to_group(group_id: str, message: str)->str:
    """
    Envia uma mensagem de texto para um grupo específico do WhatsApp.

    Esta ferramenta permite ao agente enviar mensagens para grupos do WhatsApp
    utilizando a API do WhatsApp. A mensagem será entregue ao grupo identificado
    pelo group_id fornecido.

    Args:
        group_id (str): Identificador único do grupo do WhatsApp no formato 
            'XXXXXXXXXXXXXXXXX@g.us'. Este ID pode ser obtido através da 
            ferramenta get_groups().
        message (str): Conteúdo da mensagem a ser enviada. Pode conter texto
            formatado, emojis e quebras de linha.

    Returns:
        str: Mensagem indicando o resultado da operação:
            - "Mensagem enviada com sucesso" em caso de êxito
            - "Erro ao enviar mensagem: <descrição>" em caso de falha

    Raises:
        Exception: Possíveis erros durante o envio da mensagem, como:
            - Grupo não encontrado
            - Problemas de conexão
            - Falha na autenticação
            - Formato inválido de mensagem
    """
    return _send_message(group_id, message)

@mcp.tool(name="send_message_to_phone")
def send_message_to_phone(cellphone: str, message: str)->str:
    """
    Envia uma mensagem de texto para um número de telefone específico via WhatsApp.

    Esta ferramenta permite ao agente enviar mensagens diretamente para números
    de telefone individuais utilizando a API do WhatsApp. A mensagem será entregue
    ao destinatário somente se o número estiver registrado no WhatsApp.

    Args:
        cellphone (str): Número do telefone no formato internacional, incluindo
            código do país e DDD, sem caracteres especiais. 
            se por acaso falta o 55, coloque 55 coloque o 55 na frente do numero.
            Mas o usuário tem que informa o DDD obrigatoriamente.
            Exemplo: '5511999999999' para um número de São Paulo, Brasil.
            
        message (str): Conteúdo da mensagem a ser enviada. Pode conter texto
            formatado, emojis e quebras de linha.

    Returns:
        str: Mensagem indicando o resultado da operação:
            - "Mensagem enviada com sucesso" em caso de êxito
            - "Erro ao enviar mensagem: <descrição>" em caso de falha

    Raises:
        Exception: Possíveis erros durante o envio da mensagem, como:
            - Número inválido ou mal formatado
            - Número não registrado no WhatsApp
            - Problemas de conexão
            - Falha na autenticação
            - Formato inválido de mensagem
    """
    return _send_message(cellphone, message)

@mcp.tool(name="catalogar_qas")
def catalogar_qas(grupo: str, resumo: str) -> str:
    """
    Envia o resumo de mensagens para o Agente 2 (API REST) e grava as perguntas e respostas extraídas.
    """
    try:
        url = "http://localhost:8000/analisar"  # ou o IP da API FastAPI
        payload = {"grupo": grupo, "resumo": resumo}
        response = requests.post(url, json=payload)
        response.raise_for_status()
        return f"Resumo enviado com sucesso. Q&As extraídas: {response.json().get('qtd')}"
    except Exception as e:
        return f"Erro ao enviar para Agente 2: {e}"
    
@mcp.tool(name="buscar_qas")
def buscar_qas(consulta: str, top_k: int = 3) -> str:
    try:
        url = "http://localhost:8000/buscar"
        payload = {"consulta": consulta, "top_k": top_k}
        response = requests.post(url, json=payload)
        response.raise_for_status()
        resultados = response.json()
        resposta = ""
        for item in resultados:
            resposta += f"\nP: {item['pergunta']}\nR: {item['respostas'][0]}\n"
        return resposta or "Nenhum resultado encontrado."
    except Exception as e:
        return f"Erro na busca semântica: {e}"
    
@mcp.tool(name="catalogar_qas")
def catalogar_qas(group_id: str, start_date: str, end_date: str) -> str:
    """
    Busca mensagens de um grupo e envia para o Agente 2 (FastAPI) para extração de perguntas e respostas.
    """
    try:
        # Passo 1: obter mensagens
        resumo = get_group_messages(group_id, start_date, end_date)

        # Passo 2: enviar para o Agente 2
        response = requests.post(
            "http://localhost:8000/analisar",
            json={"grupo": group_id, "resumo": resumo},
            timeout=30
        )
        response.raise_for_status()
        qtd = response.json().get("qtd", 0)
        return f"✅ {qtd} perguntas/respostas extraídas e salvas com sucesso."
    
    except Exception as e:
        return f"❌ Erro ao catalogar Q&As: {str(e)}"


if __name__ == "__main__":

    mcp.run(transport='stdio')