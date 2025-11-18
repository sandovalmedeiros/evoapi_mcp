#!/usr/bin/env python3
"""
Script para testar as funções MCP da EvoAPI
Arquivo: test_mcp_functions.py
"""

import requests
import os
import json
from dotenv import load_dotenv
from datetime import datetime, timedelta

def get_headers():
    """Retorna headers para autenticação"""
    load_dotenv()
    token = os.getenv('EVO_API_TOKEN', '')
    return {
        'apikey': token,
        'Content-Type': 'application/json'
    }

def test_direct_api_calls():
    """Testa chamadas diretas para a Evolution API"""
    print("🧪 TESTANDO CHAMADAS DIRETAS PARA EVOLUTION API")
    print("=" * 60)
    
    load_dotenv()
    base_url = os.getenv('EVO_BASE_URL', 'http://127.0.0.1:8081')
    instance = os.getenv('EVO_INSTANCE_NAME', 'Agente Sand')
    headers = get_headers()
    
    tests = [
        {
            'name': 'Status da Instância',
            'method': 'GET',
            'url': f'{base_url}/instance/connectionState/{instance}',
            'expected_fields': ['instance']
        },
        {
            'name': 'Buscar Grupos',
            'method': 'GET', 
            'url': f'{base_url}/group/fetchAllGroups/{instance}',
            'expected_fields': None  # Pode retornar lista vazia
        },
        {
            'name': 'Informações da Instância',
            'method': 'GET',
            'url': f'{base_url}/instance/fetchInstances',
            'expected_fields': None
        }
    ]
    
    results = {}
    
    for test in tests:
        print(f"\n🔍 {test['name']}")
        try:
            if test['method'] == 'GET':
                response = requests.get(test['url'], headers=headers, timeout=10)
            else:
                response = requests.post(test['url'], headers=headers, timeout=10)
            
            print(f"   Status: {response.status_code}")
            
            if response.status_code == 200:
                try:
                    data = response.json()
                    print(f"   ✅ Sucesso!")
                    
                    if isinstance(data, list):
                        print(f"   Dados: Lista com {len(data)} itens")
                        if len(data) > 0:
                            print(f"   Exemplo: {str(data[0])[:100]}...")
                    elif isinstance(data, dict):
                        print(f"   Dados: {list(data.keys())}")
                        if test['expected_fields']:
                            for field in test['expected_fields']:
                                if field in data:
                                    print(f"   {field}: {data[field]}")
                    
                    results[test['name']] = {'success': True, 'data': data}
                    
                except json.JSONDecodeError:
                    print(f"   ✅ Sucesso (resposta não JSON)")
                    results[test['name']] = {'success': True, 'data': response.text}
            else:
                print(f"   ❌ Erro {response.status_code}")
                print(f"   Resposta: {response.text[:200]}...")
                results[test['name']] = {'success': False, 'error': response.text}
                
        except Exception as e:
            print(f"   ❌ Erro: {e}")
            results[test['name']] = {'success': False, 'error': str(e)}
    
    return results

def test_send_message(phone_number=None):
    """Testa envio de mensagem"""
    print(f"\n📱 TESTANDO ENVIO DE MENSAGEM")
    print("=" * 60)
    
    if not phone_number:
        phone_number = input("Digite um número para teste (com DDI, ex: 5571999999999): ")
        if not phone_number:
            print("❌ Número não fornecido, pulando teste de envio")
            return False
    
    load_dotenv()
    base_url = os.getenv('EVO_BASE_URL', 'http://127.0.0.1:8081')
    instance = os.getenv('EVO_INSTANCE_NAME', 'Agente Sand')
    headers = get_headers()
    
    message = f"🤖 Teste MCP - {datetime.now().strftime('%H:%M:%S')}"
    
    try:
        url = f'{base_url}/message/sendText/{instance}'
        data = {
            'number': phone_number,
            'text': message
        }
        
        print(f"📤 Enviando para: {phone_number}")
        print(f"📝 Mensagem: {message}")
        print(f"🌐 URL: {url}")
        
        response = requests.post(url, headers=headers, json=data, timeout=15)
        
        print(f"📊 Status: {response.status_code}")
        
        if response.status_code == 201 or response.status_code == 200:
            result = response.json()
            print(f"✅ Mensagem enviada com sucesso!")
            print(f"📋 Detalhes: {result}")
            return True
        else:
            print(f"❌ Erro ao enviar: {response.status_code}")
            print(f"📋 Resposta: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

def generate_report(api_results):
    """Gera relatório dos testes"""
    print(f"\n" + "=" * 60)
    print("📊 RELATÓRIO DE TESTES")
    print("=" * 60)
    
    total_tests = len(api_results)
    successful_tests = sum(1 for result in api_results.values() if result['success'])
    
    print(f"📈 Resumo: {successful_tests}/{total_tests} testes passaram")
    print(f"📡 API Evolution: {'✅ Funcionando' if successful_tests > 0 else '❌ Com problemas'}")
    
    print(f"\n📋 Detalhes:")
    for test_name, result in api_results.items():
        status = "✅ PASSOU" if result['success'] else "❌ FALHOU"
        print(f"   {test_name}: {status}")
        if not result['success']:
            print(f"      Erro: {result['error'][:100]}...")
    
    if successful_tests == total_tests:
        print(f"\n🎉 Todos os testes passaram! O MCP está pronto para uso.")
        print(f"💡 Você pode agora usar as funções MCP via HTTP.")
    elif successful_tests > 0:
        print(f"\n⚠️ Alguns testes passaram. O MCP funciona parcialmente.")
        print(f"💡 Verifique os erros acima para melhorar.")
    else:
        print(f"\n❌ Nenhum teste passou. Verifique a configuração.")
        
    print(f"\n🔧 Configuração atual:")
    load_dotenv()
    print(f"   URL: {os.getenv('EVO_BASE_URL')}")
    print(f"   Instância: {os.getenv('EVO_INSTANCE_NAME')}")
    print(f"   Token: {os.getenv('EVO_API_TOKEN')[:10]}...")

def main():
    """Função principal"""
    print("🚀 INICIANDO TESTES DO MCP EVOAPI")
    print("=" * 60)
    print("Este script vai testar:")
    print("1. Conectividade com Evolution API")
    print("2. Autenticação")
    print("3. Funcionalidades básicas")
    print("4. Envio de mensagem (opcional)")
    print("=" * 60)
    
    # Teste 1: API direta
    api_results = test_direct_api_calls()
    
    # Teste 2: Envio de mensagem (opcional)
    print(f"\n" + "=" * 60)
    send_test = input("Deseja testar envio de mensagem? (s/N): ").lower()
    if send_test in ['s', 'sim', 'y', 'yes']:
        test_send_message()
    
    # Relatório final
    generate_report(api_results)
    
    print(f"\n🎯 PRÓXIMOS PASSOS:")
    print(f"1. Se os testes passaram, seu MCP está funcionando!")
    print(f"2. Use as funções MCP normalmente - elas usarão HTTP")
    print(f"3. Para servidor remoto, altere EVO_BASE_URL no .env")
    print(f"4. Monitore os logs do MCP para debug")

if __name__ == "__main__":
    main()