from mcp.server.fastmcp import FastMCP
from group_controller import GroupController
from datetime import datetime
from send_sandeco import SendSandeco
import requests
import os
import subprocess
from typing import Optional

# Carregar variáveis de ambiente
from dotenv import load_dotenv
load_dotenv()

# Configurações HTTP usando suas variáveis existentes
EVO_BASE_URL = os.getenv('EVO_BASE_URL', 'http://127.0.0.1:8081')
EVO_API_TOKEN = os.getenv('EVO_API_TOKEN', '')
EVO_INSTANCE_TOKEN = os.getenv('EVO_INSTANCE_TOKEN', '')
EVO_INSTANCE_NAME = os.getenv('EVO_INSTANCE_NAME', 'Agente Sand')
EVOAPI_TIMEOUT = int(os.getenv('EVOAPI_TIMEOUT', '30'))

# Headers para requisições HTTP
def get_headers():
    headers = {
        'Content-Type': 'application/json',
        'User-Agent': 'EvoAPI-MCP/1.0',
        'Accept': 'application/json'
    }
    
    # Evolution API v2.3.0 geralmente usa 'apikey' no header
    if EVO_API_TOKEN:
        headers['apikey'] = EVO_API_TOKEN
    
    return headers

# Cliente HTTP para comunicação com servidor remoto
class EvoAPIHTTPClient:
    def __init__(self):
        self.base_url = EVO_BASE_URL.rstrip('/')
        self.headers = get_headers()
        self.timeout = EVOAPI_TIMEOUT
        self.instance_name = EVO_INSTANCE_NAME
        
        print(f"🔧 Cliente HTTP configurado:")
        print(f"   URL: {self.base_url}")
        print(f"   Instância: {self.instance_name}")
        print(f"   Token API: {'✓' if EVO_API_TOKEN else '✗'}")
        print(f"   Token Instância: {'✓' if EVO_INSTANCE_TOKEN else '✗'}")
    
    def get_groups_remote(self):
        """Busca grupos via HTTP - Evolution API v2.3.0"""
        try:
            # Endpoint correto para Evolution API v2.3.0 com parâmetro obrigatório
            params = {'getParticipants': 'false'}  # ou 'true' se quiser participantes
            response = requests.get(
                f"{self.base_url}/group/fetchAllGroups/{self.instance_name}",
                headers=self.headers,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Erro ao buscar grupos remotos: {e}")
            return None
    
    def get_messages_remote(self, group_id: str, start_date: str, end_date: str):
        """Busca mensagens via HTTP - Evolution API v2.3.0"""
        try:
            # Endpoint para buscar mensagens na Evolution API
            endpoint = f"{self.base_url}/chat/findMessages/{self.instance_name}"
            params = {
                'where': f'{{"remoteJid": "{group_id}"}}',
                'limit': 1000
            }
            response = requests.get(
                endpoint,
                headers=self.headers,
                params=params,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Erro ao buscar mensagens remotas: {e}")
            return None
    
    def send_message_remote(self, recipient: str, message: str, message_type: str = "text"):
        """Envia mensagem via HTTP - Evolution API v2.3.0"""
        try:
            endpoint = f"{self.base_url}/message/sendText/{self.instance_name}"
            data = {
                'number': recipient,
                'text': message
            }
            response = requests.post(
                endpoint,
                headers=self.headers,
                json=data,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Erro ao enviar mensagem remota: {e}")
            return None
    
    def send_media_remote(self, recipient: str, file_path: str, media_type: str, caption: str = ""):
        """Envia mídia via HTTP - Evolution API v2.3.0"""
        try:
            # Determinar endpoint baseado no tipo de mídia
            if media_type == 'audio':
                endpoint = f"{self.base_url}/message/sendWhatsAppAudio/{self.instance_name}"
            else:
                endpoint = f"{self.base_url}/message/sendMedia/{self.instance_name}"
            
            # Preparar arquivo
            with open(file_path, 'rb') as file:
                files = {'attachment': file}
                data = {
                    'number': recipient,
                    'caption': caption if caption else ''
                }
                
                # Headers sem Content-Type para multipart
                headers = {k: v for k, v in self.headers.items() if k != 'Content-Type'}
                
                response = requests.post(
                    endpoint,
                    headers=headers,
                    files=files,
                    data=data,
                    timeout=self.timeout * 2
                )
                response.raise_for_status()
                return response.json()
                
        except Exception as e:
            print(f"Erro ao enviar mídia remota: {e}")
            return None

# Instanciar cliente HTTP
http_client = EvoAPIHTTPClient()

mcp = FastMCP("evoapi_mcp")

def compactar_video(input_path: str, output_path: str, target_crf: int = 28, resolution: str = None, bitrate: str = None):
    """
    Compacta um vídeo usando FFmpeg somente se o tamanho for maior que 200MB.
    Usa heurística automática para resolução/bitrate se não especificados.
    """
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Arquivo não encontrado: {input_path}")

    original_size = os.path.getsize(input_path)

    if original_size <= 200 * 1024 * 1024:
        return input_path  # sem compactar

    print("Compactação iniciada: vídeo maior que 200MB. Isso pode levar algum tempo...")

    if not resolution:
        if original_size > 300 * 1024 * 1024:
            resolution = "640:360"
        elif original_size > 150 * 1024 * 1024:
            resolution = "854:480"
        else:
            resolution = "1280:720"

    if not bitrate:
        bitrate = "800k" if original_size > 150 * 1024 * 1024 else "1M"

    command = [
        "ffmpeg",
        "-i", input_path,
        "-vcodec", "libx264",
        "-crf", str(target_crf),
        "-preset", "slow",
        "-vf", f"scale={resolution}",
        "-b:v", bitrate,
        output_path
    ]

    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"Erro ao compactar vídeo: {result.stderr}")

    if os.path.getsize(output_path) > 200 * 1024 * 1024:
        raise ValueError("Vídeo compactado ainda excede 200MB. Tente um CRF mais alto ou reduza a resolução/bitrate.")

    return output_path

def compactar_audio(input_path: str, output_path: str, bitrate: str = "96k"):
    """
    Compacta um arquivo de áudio usando FFmpeg para reduzir seu tamanho.
    """
    if not os.path.isfile(input_path):
        raise FileNotFoundError(f"Arquivo de áudio não encontrado: {input_path}")

    original_size = os.path.getsize(input_path)
    if original_size <= 160 * 1024 * 1024:
        return input_path  # sem compactar

    print("Compactação iniciada: áudio maior que 160MB. Isso pode levar algum tempo...")

    command = [
        "ffmpeg",
        "-i", input_path,
        "-b:a", bitrate,
        output_path
    ]

    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    if result.returncode != 0:
        raise RuntimeError(f"Erro ao compactar áudio: {result.stderr}")

    if os.path.getsize(output_path) > 160 * 1024 * 1024:
        raise ValueError("Áudio compactado ainda excede 160MB. Tente um bitrate mais baixo.")

    return output_path

@mcp.tool(name="get_groups")
def get_groups() -> str:
    """Busca grupos localmente ou via HTTP"""
    try:
        # Tentar primeiro via HTTP se não for a URL padrão local
        if EVO_BASE_URL != 'http://127.0.0.1:8081':
            remote_groups = http_client.get_groups_remote()
            if remote_groups:
                if isinstance(remote_groups, list):
                    return "\n".join([f"Grupo ID: {g.get('id', 'N/A')}, Nome: {g.get('subject', g.get('name', 'N/A'))}" for g in remote_groups])
                else:
                    return f"Resposta do servidor: {remote_groups}"
        
        # Fallback para método local
        controller = GroupController()
        groups = controller.fetch_groups()
        return "\n".join([f"Grupo ID: {g.group_id}, Nome: {g.name}" for g in groups])
    except Exception as e:
        return f"Erro ao buscar grupos: {e}"

@mcp.tool(name="get_group_messages")
def get_group_messages(group_id: str, start_date: str, end_date: str) -> str:
    """Busca mensagens localmente ou via HTTP"""
    try:
        # Tentar primeiro via HTTP se não for a URL padrão local
        if EVO_BASE_URL != 'http://127.0.0.1:8081':
            remote_messages = http_client.get_messages_remote(group_id, start_date, end_date)
            if remote_messages:
                formatted = []
                messages = remote_messages.get('messages', remote_messages) if isinstance(remote_messages, dict) else remote_messages
                for msg in messages:
                    formatted.append(
                        f"Mensagem -----------------------------------\n"
                        f"Usuário: {msg.get('pushName', msg.get('user', 'N/A'))}\n"
                        f"Data e hora: {msg.get('messageTimestamp', msg.get('timestamp', 'N/A'))}\n"
                        f"Tipo: {msg.get('messageType', msg.get('type', 'N/A'))}\n"
                        f"Texto: {msg.get('message', msg.get('text', 'N/A'))}"
                    )
                return "\n".join(formatted)
        
        # Fallback para método local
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
    except Exception as e:
        return f"Erro ao buscar mensagens: {e}"

def _send_message(recipient: str, message: str) -> str:
    """Envia mensagem localmente ou via HTTP"""
    try:
        # Tentar primeiro via HTTP se não for a URL padrão local
        if EVO_BASE_URL != 'http://127.0.0.1:8081':
            result = http_client.send_message_remote(recipient, message)
            if result:
                return f"Mensagem enviada com sucesso via HTTP: {result.get('message', 'OK')}"
        
        # Fallback para método local
        SendSandeco().textMessage(recipient, message)
        return "Mensagem enviada com sucesso (local)"
    except Exception as e:
        return f"Erro ao enviar mensagem: {e}"

def _send_media_message(method: str, recipient: str, file_path: str, caption: str = "") -> str:
    """Envia mídia localmente ou via HTTP"""
    try:
        # Tentar primeiro via HTTP se não for a URL padrão local
        if EVO_BASE_URL != 'http://127.0.0.1:8081':
            result = http_client.send_media_remote(recipient, file_path, method, caption)
            if result:
                return f"{method.capitalize()} enviado com sucesso via HTTP: {result.get('message', 'OK')}"
        
        # Fallback para método local
        send = SendSandeco()
        getattr(send, method)(recipient, file_path, caption)
        return f"{method.capitalize()} enviado com sucesso (local)"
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
    try:
        temp_path = os.path.join(os.path.dirname(audio_path), "audio_compactado.mp3")
        compactado = compactar_audio(audio_path, temp_path)
        return _send_media_message("audio", recipient, compactado, caption)
    except Exception as e:
        return f"Erro ao enviar áudio: {e}"

@mcp.tool(name="send_video")
def send_video(recipient: str, video_path: str, caption: str = "", crf: int = 28, resolution: str = None, bitrate: str = None) -> str:
    try:
        temp_path = os.path.join(os.path.dirname(video_path), "video_compactado.mp4")
        compactado = compactar_video(video_path, temp_path, crf, resolution, bitrate)
        return _send_media_message("video", recipient, compactado, caption)
    except Exception as e:
        return f"Erro ao processar/enviar vídeo: {e}"

@mcp.tool(name="send_document")
def send_document(recipient: str, document_path: str, caption: str = "") -> str:
    return _send_media_message("document", recipient, document_path, caption)

@mcp.tool(name="send_pdf")
def send_pdf(recipient: str, pdf_path: str, caption: str = "") -> str:
    return _send_media_message("PDF", recipient, pdf_path, caption)

@mcp.tool(name="catalogar_qas")
def catalogar_qas(group_id: str, start_date: str, end_date: str) -> str:
    """Cataloga Q&As usando servidor configurado ou local"""
    try:
        resumo = get_group_messages(group_id, start_date, end_date)
        
        # Usar URL configurada para análise (pode ser diferente da EVO_BASE_URL)
        catalog_url = f"{EVO_BASE_URL}/analisar" if EVO_BASE_URL != 'http://127.0.0.1:8081' else "http://localhost:8000/analisar"
        
        response = requests.post(
            catalog_url,
            json={"grupo": group_id, "resumo": resumo},
            headers=get_headers(),
            timeout=EVOAPI_TIMEOUT
        )
        response.raise_for_status()
        return f"✅ {response.json().get('qtd', 0)} perguntas/respostas extraídas e salvas com sucesso."
    except Exception as e:
        return f"❌ Erro ao catalogar Q&As: {str(e)}"

@mcp.tool(name="buscar_qas")
def buscar_qas(consulta: str, top_k: int = 3) -> str:
    """Busca Q&As usando servidor configurado ou local"""
    try:
        # Usar URL configurada para busca (pode ser diferente da EVO_BASE_URL)
        search_url = f"{EVO_BASE_URL}/buscar" if EVO_BASE_URL != 'http://127.0.0.1:8081' else "http://localhost:8000/buscar"
        
        response = requests.post(
            search_url,
            json={"consulta": consulta, "top_k": top_k},
            headers=get_headers(),
            timeout=EVOAPI_TIMEOUT
        )
        response.raise_for_status()
        resultados = response.json()
        return "\n".join([f"P: {r['pergunta']}\nR: {r['respostas'][0]}" for r in resultados]) or "Nenhum resultado encontrado."
    except Exception as e:
        return f"Erro na busca semântica: {e}"

# Função de teste de conectividade
@mcp.tool(name="test_http_connection")
def test_http_connection() -> str:
    """Testa conectividade com servidor HTTP configurado"""
    try:
        # Testar endpoint de status da Evolution API v2.3.0
        response = requests.get(
            f"{EVO_BASE_URL}/instance/connectionState/{EVO_INSTANCE_NAME}",
            headers=get_headers(),
            timeout=10
        )
        if response.status_code == 200:
            result = response.json()
            state = result.get('instance', {}).get('state', 'N/A')
            return f"✅ Conexão HTTP bem-sucedida com {EVO_BASE_URL}\nStatus da instância: {state}"
        else:
            return f"⚠️ Servidor respondeu com status {response.status_code}\nResposta: {response.text[:200]}"
    except Exception as e:
        return f"❌ Erro de conexão HTTP: {e}"

if __name__ == "__main__":
    print(f"🚀 Iniciando EvoAPI MCP...")
    print(f"📡 URL Base: {EVO_BASE_URL}")
    print(f"🏷️ Instância: {EVO_INSTANCE_NAME}")
    print(f"🔐 Token API: {'Configurado' if EVO_API_TOKEN else 'Não configurado'}")
    print(f"🎯 Token Instância: {'Configurado' if EVO_INSTANCE_TOKEN else 'Não configurado'}")
    print(f"⏱️ Timeout: {EVOAPI_TIMEOUT}s")
    print(f"{'='*50}")
    
    mcp.run(transport='stdio')