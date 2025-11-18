# evoapi_mcp

Este projeto implementa uma interface de comunicação e serviços via FastMCP, permitindo o envio de mensagens e mídias, bem como a consulta e análise de mensagens de grupos.

## Requisitos

- Python 3.8+
- FFmpeg (deve estar disponível no PATH)
- Dependências Python:
  - `requests`
  - `mcp`
  - `group_controller`
  - `send_sandeco`

## Instalação e Configuração

### 1. Instalação da Ferramenta MCP

#### Claude Desktop

1. Baixe o aplicativo Claude para Desktop a partir do site oficial.
2. Instale o programa conforme o seu sistema operacional (Windows/macOS/Linux).
3. Abra o Claude e vá até as configurações (ícone de engrenagem).
4. Acesse a seção "Ferramentas MCP" e adicione o caminho do script `evoapi_mcp.py` como uma ferramenta local.
5. Certifique-se de que o Python e o FFmpeg estejam no PATH do sistema.

#### Claude Web

1. Acesse a versão Web do Claude.
2. No menu lateral, vá em "Ferramentas".
3. Clique em "Adicionar ferramenta MCP" e forneça a URL do seu serviço MCP (se hospedado remotamente) ou use uma ferramenta conectada via bridge local.
4. Confirme que as permissões de rede permitem conexões HTTP/STDIO.

### 2. Configuração da EVO API para WhatsApp

1. Certifique-se de que o serviço `send_sandeco` esteja funcional e autenticado com uma conta do WhatsApp Business.
2. Configure o serviço de backend `send_sandeco` para escutar os comandos do `evoapi_mcp.py`.
3. Edite o script `send_sandeco.py` se necessário para garantir integração correta com a API de envio de mensagens.
4. Utilize a biblioteca `group_controller` para acessar grupos e mensagens arquivadas, garantindo que o WhatsApp esteja sincronizado.

### 3. Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto com base no template `.env.example` incluído no repositório. Esse arquivo deve conter as configurações sensíveis como tokens de acesso, URLs e credenciais de serviços externos:

```bash
cp .env.example .env
```

Edite o `.env` conforme necessário para o seu ambiente.

## Funcionalidades Principais

### Envio de Mensagens e Mídias

- `send_message_to_group(group_id, message)`
- `send_message_to_phone(cellphone, message)`
- `send_image(recipient, image_path, caption="")`
- `send_audio(recipient, audio_path, caption="")`
- `send_video(recipient, video_path, caption="", crf=28, resolution=None, bitrate=None)`
- `send_document(recipient, document_path, caption="")`
- `send_pdf(recipient, pdf_path, caption="")`

### Manipulação de Mídia

- `compactar_video(...)`: Compacta vídeos usando heurísticas baseadas no tamanho do arquivo.
- `compactar_audio(...)`: Compacta áudios para um tamanho máximo de 160MB.

### Gerenciamento de Grupos

- `get_groups()`: Lista os grupos disponíveis.
- `get_group_messages(group_id, start_date, end_date)`: Recupera mensagens de um grupo em um intervalo de datas.

### Análise e Busca Semântica

- `catalogar_qas(group_id, start_date, end_date)`: Envia mensagens para um endpoint de análise semântica.
- `buscar_qas(consulta, top_k=3)`: Realiza busca semântica entre as perguntas catalogadas.

## Execução

Execute o script diretamente:

```bash
python evoapi_mcp.py
```

A comunicação é realizada via protocolo `stdio`.

## Observações

- O script usa `FastMCP`, uma abstração personalizada baseada em MCP para expor funções como ferramentas.
- As funções decoradas com `@mcp.tool` são automaticamente registradas e expostas.
- O serviço de análise semântica deve estar disponível em `http://localhost:8000`.

## Licença

Este projeto não especifica uma licença. Adicione uma se necessário.

