#!/usr/bin/env python3
"""
Teste diferentes formatos de autenticação EVO API
Arquivo: test_auth_formats.py
"""

import requests
import os
from dotenv import load_dotenv
from urllib.parse import quote

def test_auth_formats():
    """Testa diferentes formatos de autenticação"""
    print("🔐 Testando formatos de autenticação EVO API...")
    print("=" * 60)
    
    # Carregar variáveis
    load_dotenv()
    url = os.getenv('EVO_BASE_URL', 'http://127.0.0.1:8081')
    instance = os.getenv('EVO_INSTANCE_NAME', 'Agente Sand')
    token = os.getenv('EVO_API_TOKEN', '')
    instance_token = os.getenv('EVO_INSTANCE_TOKEN', '')
    
    # Endpoint simples para teste
    endpoint = f"{url}/instance/connectionState/{quote(instance)}"
    
    # Diferentes formatos de autenticação para testar
    auth_formats = [
        {
            'name': 'Bearer Token (Authorization)',
            'headers': {
                'Authorization': f'Bearer {token}',
                'Content-Type': 'application/json'
            }
        },
        {
            'name': 'API Key Header (X-API-Key)',
            'headers': {
                'X-API-Key': token,
                'Content-Type': 'application/json'
            }
        },
        {
            'name': 'API Key Header (apikey)',
            'headers': {
                'apikey': token,
                'Content-Type': 'application/json'
            }
        },
        {
            'name': 'Token como Query Parameter',
            'headers': {'Content-Type': 'application/json'},
            'url_suffix': f'?apikey={token}'
        },
        {
            'name': 'Instance Token + API Token',
            'headers': {
                'Authorization': f'Bearer {token}',
                'X-Instance-Token': instance_token,
                'Content-Type': 'application/json'
            }
        },
        {
            'name': 'Apenas Instance Token',
            'headers': {
                'Authorization': f'Bearer {instance_token}',
                'Content-Type': 'application/json'
            }
        },
        {
            'name': 'Instance Token como X-API-Key',
            'headers': {
                'X-API-Key': instance_token,
                'Content-Type': 'application/json'
            }
        },
        {
            'name': 'Basic Auth (base64 encoded)',
            'headers': {
                'Authorization': f'Basic {token}',
                'Content-Type': 'application/json'
            }
        },
        {
            'name': 'Token direto (sem Bearer)',
            'headers': {
                'Authorization': token,
                'Content-Type': 'application/json'
            }
        },
        {
            'name': 'EVO API Key Format',
            'headers': {
                'evo-api-key': token,
                'Content-Type': 'application/json'
            }
        }
    ]
    
    print(f"🎯 Testando endpoint: {endpoint}")
    print(f"🔑 API Token: {token[:10]}...")
    print(f"🎫 Instance Token: {instance_token[:10]}...")
    print("-" * 60)
    
    for i, auth_format in enumerate(auth_formats, 1):
        print(f"\n{i:2d}. {auth_format['name']}")
        
        try:
            test_url = endpoint + auth_format.get('url_suffix', '')
            
            response = requests.get(
                test_url,
                headers=auth_format['headers'],
                timeout=10
            )
            
            print(f"    Status: {response.status_code}")
            
            if response.status_code == 200:
                print(f"    ✅ SUCESSO! Este formato funciona!")
                try:
                    data = response.json()
                    print(f"    Dados: {str(data)[:100]}...")
                except:
                    print(f"    Resposta: {response.text[:100]}...")
                return auth_format
            
            elif response.status_code == 401:
                print(f"    ❌ Não autorizado")
            elif response.status_code == 403:
                print(f"    ❌ Proibido")
            elif response.status_code == 404:
                print(f"    ⚠️ Endpoint não encontrado")
            else:
                print(f"    ⚠️ Código: {response.status_code}")
                
            # Mostrar detalhes do erro se houver
            if response.status_code >= 400:
                try:
                    error_data = response.json()
                    if 'message' in error_data:
                        print(f"    Erro: {error_data['message']}")
                except:
                    pass
                    
        except Exception as e:
            print(f"    ❌ Erro de conexão: {e}")
    
    print(f"\n" + "=" * 60)
    print("❌ Nenhum formato de autenticação funcionou!")
    print("💡 Sugestões:")
    print("   1. Verifique se os tokens estão corretos no .env")
    print("   2. Verifique a documentação da EVO API")
    print("   3. Teste sem autenticação (endpoint público)")
    print("   4. Verifique se a instância está ativa")
    
    return None

def test_no_auth():
    """Testa sem autenticação para ver se há endpoints públicos"""
    print(f"\n🌐 Testando endpoints sem autenticação...")
    
    load_dotenv()
    url = os.getenv('EVO_BASE_URL', 'http://127.0.0.1:8081')
    
    public_endpoints = [
        '/health',
        '/status',
        '/ping',
        '/info',
        '/version',
        '/',
        '/docs',
        '/swagger'
    ]
    
    for endpoint in public_endpoints:
        try:
            response = requests.get(f"{url}{endpoint}", timeout=5)
            if response.status_code == 200:
                print(f"✅ {endpoint}: Status {response.status_code}")
                return True
            elif response.status_code != 404:
                print(f"⚠️ {endpoint}: Status {response.status_code}")
        except:
            pass
    
    print("❌ Nenhum endpoint público encontrado")
    return False

if __name__ == "__main__":
    working_auth = test_auth_formats()
    
    if not working_auth:
        test_no_auth()
        
        print(f"\n📋 PRÓXIMOS PASSOS:")
        print(f"1. Verifique a documentação da sua EVO API")
        print(f"2. Confirme os tokens no arquivo .env") 
        print(f"3. Teste via Postman/Insomnia primeiro")
        print(f"4. Verifique se a instância 'Agente Sand' existe e está ativa")