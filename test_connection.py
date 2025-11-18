#!/usr/bin/env python3
"""
Script de teste para verificar conexão com EVO API
Arquivo: test_connection.py
"""

import requests
import os
from dotenv import load_dotenv
import json

def test_evo_connection():
    """Testa conexão com a EVO API"""
    print("🔍 Testando conexão com EVO API...")
    print("=" * 50)
    
    # Carregar variáveis de ambiente
    load_dotenv()
    
    # Obter configurações
    url = os.getenv('EVO_BASE_URL', 'http://127.0.0.1:8081')
    instance = os.getenv('EVO_INSTANCE_NAME', 'Agente Sand')
    token = os.getenv('EVO_API_TOKEN', '')
    instance_token = os.getenv('EVO_INSTANCE_TOKEN', '')
    
    print(f"📡 URL: {url}")
    print(f"🏷️ Instância: {instance}")
    print(f"🔐 Token API: {'✓' if token else '✗'}")
    print(f"🎯 Token Instância: {'✓' if instance_token else '✗'}")
    print("-" * 50)
    
    # Preparar headers
    headers = {
        'Content-Type': 'application/json',
        'Accept': 'application/json'
    }
    
    if token:
        headers['Authorization'] = f'Bearer {token}'
    
    if instance_token:
        headers['X-Instance-Token'] = instance_token
    
    # Testes de endpoints
    tests = [
        {
            'name': 'Status da Instância',
            'endpoint': f'/instance/connectionState/{instance}',
            'method': 'GET'
        },
        {
            'name': 'Informações da Instância', 
            'endpoint': f'/instance/fetchInstances',
            'method': 'GET'
        },
        {
            'name': 'Buscar Grupos',
            'endpoint': f'/group/fetchAllGroups/{instance}',
            'method': 'GET'
        }
    ]
    
    results = []
    
    for test in tests:
        print(f"\n🧪 Testando: {test['name']}")
        try:
            full_url = f"{url}{test['endpoint']}"
            print(f"   URL: {full_url}")
            
            if test['method'] == 'GET':
                response = requests.get(full_url, headers=headers, timeout=10)
            else:
                response = requests.post(full_url, headers=headers, timeout=10)
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"   ✅ Sucesso!")
                    if isinstance(data, dict) and len(data) > 0:
                        # Mostrar algumas chaves principais
                        keys = list(data.keys())[:3]
                        print(f"   Dados: {keys}...")
                    elif isinstance(data, list):
                        print(f"   Dados: Lista com {len(data)} itens")
                    results.append(True)
                except json.JSONDecodeError:
                    print(f"   ✅ Sucesso (resposta não JSON)")
                    print(f"   Resposta: {response.text[:100]}...")
                    results.append(True)
            else:
                print(f"   ❌ Erro HTTP {response.status_code}")
                print(f"   Resposta: {response.text[:200]}...")
                results.append(False)
                
        except requests.exceptions.ConnectionError:
            print(f"   ❌ Erro de conexão - Servidor pode estar offline")
            results.append(False)
        except requests.exceptions.Timeout:
            print(f"   ❌ Timeout - Servidor demorou para responder")
            results.append(False)
        except Exception as e:
            print(f"   ❌ Erro: {e}")
            results.append(False)
    
    # Resumo
    print("\n" + "=" * 50)
    print("📊 RESUMO DOS TESTES")
    print("=" * 50)
    
    passed = sum(results)
    total = len(results)
    
    for i, test in enumerate(tests):
        status = "✅ PASSOU" if results[i] else "❌ FALHOU"
        print(f"{test['name']}: {status}")
    
    print(f"\nResultado: {passed}/{total} testes passaram")
    
    if passed == total:
        print("🎉 Todos os testes passaram! EVO API está funcionando.")
    elif passed > 0:
        print("⚠️ Alguns testes passaram. Verifique configurações.")
    else:
        print("❌ Nenhum teste passou. Verifique se o servidor está rodando.")
    
    return passed == total

if __name__ == "__main__":
    test_evo_connection()