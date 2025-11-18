#!/usr/bin/env python3
"""
Cliente simples para testar funções MCP
Arquivo: mcp_client_test.py
"""

import asyncio
import json
import subprocess
import sys
from datetime import datetime

async def test_mcp_function(function_name, parameters=None):
    """Testa uma função MCP específica"""
    print(f"🧪 Testando função: {function_name}")
    
    if parameters is None:
        parameters = {}
    
    # Comando para chamar a função MCP
    cmd = [
        "python", "-c", f"""
import sys
sys.path.append('.')
from evoapi_mcp import mcp

# Simular chamada da função
if hasattr(mcp, '{function_name}'):
    func = getattr(mcp, '{function_name}')
    try:
        result = func(**{parameters})
        print("RESULTADO:", result)
    except Exception as e:
        print("ERRO:", str(e))
else:
    print("ERRO: Função não encontrada")
"""
    ]
    
    try:
        result = subprocess.run(
            cmd, 
            capture_output=True, 
            text=True, 
            timeout=30,
            cwd="C:\\Curso Sandeco\\Projetos\\evoapi_mcp"
        )
        
        if result.returncode == 0:
            print(f"✅ Sucesso: {result.stdout}")
        else:
            print(f"❌ Erro: {result.stderr}")
            
    except subprocess.TimeoutExpired:
        print(f"⏰ Timeout na função {function_name}")
    except Exception as e:
        print(f"❌ Erro ao executar: {e}")

async def test_all_functions():
    """Testa todas as funções MCP"""
    print("🚀 TESTANDO TODAS AS FUNÇÕES MCP")
    print("=" * 50)
    
    # Lista de funções para testar
    functions_to_test = [
        {
            'name': 'test_http_connection',
            'params': {}
        },
        {
            'name': 'get_groups',
            'params': {}
        },
        # Adicione mais testes conforme necessário
    ]
    
    for func_test in functions_to_test:
        await test_mcp_function(func_test['name'], func_test['params'])
        print("-" * 30)
        await asyncio.sleep(1)

def main():
    """Função principal"""
    print("🎯 Cliente de Teste MCP")
    print("Este script testa as funções MCP diretamente")
    print("=" * 50)
    
    # Verificar se o arquivo existe
    import os
    if not os.path.exists("C:\\Curso Sandeco\\Projetos\\evoapi_mcp\\evoapi_mcp.py"):
        print("❌ Arquivo evoapi_mcp.py não encontrado!")
        return
    
    # Executar testes
    asyncio.run(test_all_functions())

if __name__ == "__main__":
    main()