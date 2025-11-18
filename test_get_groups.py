#!/usr/bin/env python3
"""
Script para testar a função get_groups do MCP
Arquivo: test_get_groups.py
"""

import sys
import os
sys.path.append('.')

# Importar as funções do MCP
from dotenv import load_dotenv
load_dotenv()

def test_get_groups_function():
    """Testa a função get_groups diretamente"""
    print("🧪 TESTANDO FUNÇÃO get_groups")
    print("=" * 50)
    
    try:
        # Importar a função get_groups do módulo MCP
        from evoapi_mcp import get_groups
        
        print("📡 Executando get_groups...")
        result = get_groups()
        
        print("✅ Resultado:")
        print("-" * 30)
        print(result)
        print("-" * 30)
        
        # Analisar resultado
        if "Erro" in result:
            print("❌ Erro encontrado na função")
        elif "Grupo ID:" in result:
            lines = result.split('\n')
            group_count = len([line for line in lines if "Grupo ID:" in line])
            print(f"✅ Sucesso! {group_count} grupos encontrados")
            
            if "via HTTP" in result:
                print("🌐 Função usou conexão HTTP")
            else:
                print("💻 Função usou conexão local")
        else:
            print("⚠️ Resultado inesperado")
            
    except ImportError as e:
        print(f"❌ Erro ao importar função: {e}")
        print("💡 Certifique-se de que o MCP está no diretório correto")
    except Exception as e:
        print(f"❌ Erro ao executar função: {e}")

def test_direct_http_call():
    """Testa chamada HTTP direta para comparação"""
    print("\n🌐 TESTANDO CHAMADA HTTP DIRETA")
    print("=" * 50)
    
    import requests
    
    try:
        url = os.getenv('EVO_BASE_URL', 'http://127.0.0.1:8081')
        instance = os.getenv('EVO_INSTANCE_NAME', 'Agente Sand')
        token = os.getenv('EVO_API_TOKEN', '')
        
        headers = {'apikey': token}
        params = {'getParticipants': 'false'}
        
        response = requests.get(
            f"{url}/group/fetchAllGroups/{instance}",
            headers=headers,
            params=params,
            timeout=10
        )
        
        if response.status_code == 200:
            groups = response.json()
            print(f"✅ HTTP direto: {len(groups)} grupos encontrados")
            
            # Mostrar primeiros grupos
            for i, group in enumerate(groups[:3]):
                print(f"   {i+1}. {group.get('subject', 'N/A')} ({group.get('size', 0)} participantes)")
            
            if len(groups) > 3:
                print(f"   ... e mais {len(groups) - 3} grupos")
                
        else:
            print(f"❌ HTTP direto falhou: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Erro na chamada HTTP: {e}")

def main():
    """Função principal"""
    print("🚀 TESTE DA FUNÇÃO get_groups")
    print("Este script testa a função MCP get_groups de duas formas:")
    print("1. Chamando a função MCP diretamente")
    print("2. Fazendo chamada HTTP direta para comparação")
    print("=" * 60)
    
    # Verificar se estamos no diretório correto
    if not os.path.exists('evoapi_mcp.py'):
        print("❌ Arquivo evoapi_mcp.py não encontrado!")
        print("💡 Execute este script no diretório do projeto MCP")
        return
    
    # Teste 1: Função MCP
    test_get_groups_function()
    
    # Teste 2: HTTP direto
    test_direct_http_call()
    
    print(f"\n📋 RESUMO:")
    print(f"Se ambos os testes mostraram os mesmos grupos,")
    print(f"sua função MCP get_groups está funcionando corretamente!")

if __name__ == "__main__":
    main()