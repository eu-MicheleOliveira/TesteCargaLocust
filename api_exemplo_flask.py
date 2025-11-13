"""
API EXEMPLO PARA TESTES - Flask
================================

Esta é uma API simples em Flask que você pode usar para praticar
testes de carga localmente.

INSTALAÇÃO:
pip install flask flask-cors

EXECUÇÃO:
python api_exemplo_flask.py

A API estará disponível em: http://localhost:5000

ENDPOINTS DISPONÍVEIS:
- GET    /                    - Informações da API
- GET    /api/produtos        - Listar produtos
- GET    /api/produtos/<id>   - Ver produto específico
- POST   /api/produtos        - Criar produto
- PUT    /api/produtos/<id>   - Atualizar produto
- DELETE /api/produtos/<id>   - Deletar produto
- GET    /api/slow            - Endpoint propositalmente lento (testa timeout)
- GET    /api/random-error    - Endpoint com falhas aleatórias (testa resiliência)
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import time
import random
from datetime import datetime

app = Flask(__name__)
CORS(app)  # Permite CORS para testes

# "Banco de dados" em memória (será resetado ao reiniciar)
produtos = {
    1: {"id": 1, "nome": "Notebook", "preco": 3500.00, "estoque": 10},
    2: {"id": 2, "nome": "Mouse", "preco": 50.00, "estoque": 100},
    3: {"id": 3, "nome": "Teclado", "preco": 150.00, "estoque": 50},
    4: {"id": 4, "nome": "Monitor", "preco": 800.00, "estoque": 25},
    5: {"id": 5, "nome": "Webcam", "preco": 200.00, "estoque": 30},
}

contador_requests = {"total": 0, "get": 0, "post": 0, "put": 0, "delete": 0}
proximo_id = 6


@app.before_request
def contar_requests():
    """Conta requisições para estatísticas"""
    contador_requests["total"] += 1
    contador_requests[request.method.lower()] = contador_requests.get(
        request.method.lower(), 0
    ) + 1


@app.route("/")
def index():
    """Informações sobre a API"""
    return jsonify({
        "nome": "API de Exemplo para Testes de Carga",
        "versao": "1.0.0",
        "descricao": "API simples para praticar testes com Locust",
        "endpoints": {
            "produtos": "/api/produtos",
            "stats": "/api/stats",
            "slow": "/api/slow",
            "random_error": "/api/random-error"
        },
        "timestamp": datetime.now().isoformat(),
        "requests_recebidas": contador_requests["total"]
    })


@app.route("/api/stats")
def stats():
    """Estatísticas da API"""
    return jsonify({
        "total_produtos": len(produtos),
        "requests": contador_requests,
        "uptime": "calcularia tempo de uptime aqui",
        "timestamp": datetime.now().isoformat()
    })


@app.route("/api/produtos", methods=["GET"])
def listar_produtos():
    """Listar todos os produtos"""
    # Simula um pequeno delay de processamento
    time.sleep(0.01)
    
    return jsonify({
        "total": len(produtos),
        "produtos": list(produtos.values())
    })


@app.route("/api/produtos/<int:produto_id>", methods=["GET"])
def obter_produto(produto_id):
    """Obter produto específico por ID"""
    time.sleep(0.005)  # Delay mínimo
    
    if produto_id not in produtos:
        return jsonify({"erro": "Produto não encontrado"}), 404
    
    return jsonify(produtos[produto_id])


@app.route("/api/produtos", methods=["POST"])
def criar_produto():
    """Criar novo produto"""
    global proximo_id
    
    # Simula processamento mais pesado
    time.sleep(0.05)
    
    dados = request.get_json()
    
    # Validação básica
    if not dados or "nome" not in dados or "preco" not in dados:
        return jsonify({"erro": "Dados inválidos. Requerido: nome, preco"}), 400
    
    novo_produto = {
        "id": proximo_id,
        "nome": dados["nome"],
        "preco": dados["preco"],
        "estoque": dados.get("estoque", 0)
    }
    
    produtos[proximo_id] = novo_produto
    proximo_id += 1
    
    return jsonify(novo_produto), 201


@app.route("/api/produtos/<int:produto_id>", methods=["PUT"])
def atualizar_produto(produto_id):
    """Atualizar produto existente"""
    time.sleep(0.03)
    
    if produto_id not in produtos:
        return jsonify({"erro": "Produto não encontrado"}), 404
    
    dados = request.get_json()
    
    if not dados:
        return jsonify({"erro": "Nenhum dado fornecido"}), 400
    
    # Atualiza campos fornecidos
    if "nome" in dados:
        produtos[produto_id]["nome"] = dados["nome"]
    if "preco" in dados:
        produtos[produto_id]["preco"] = dados["preco"]
    if "estoque" in dados:
        produtos[produto_id]["estoque"] = dados["estoque"]
    
    return jsonify(produtos[produto_id])


@app.route("/api/produtos/<int:produto_id>", methods=["DELETE"])
def deletar_produto(produto_id):
    """Deletar produto"""
    time.sleep(0.02)
    
    if produto_id not in produtos:
        return jsonify({"erro": "Produto não encontrado"}), 404
    
    produto_deletado = produtos.pop(produto_id)
    
    return jsonify({
        "mensagem": "Produto deletado com sucesso",
        "produto": produto_deletado
    })


@app.route("/api/slow")
def endpoint_lento():
    """
    Endpoint propositalmente lento para testar timeouts
    Útil para testar como seu teste de carga lida com endpoints lentos
    """
    # Delay de 2-5 segundos
    delay = random.uniform(2, 5)
    time.sleep(delay)
    
    return jsonify({
        "mensagem": "Resposta lenta",
        "delay_segundos": delay,
        "timestamp": datetime.now().isoformat()
    })


@app.route("/api/random-error")
def endpoint_com_erros():
    """
    Endpoint que falha aleatoriamente
    Útil para testar resiliência do sistema
    
    30% de chance de erro 500
    10% de chance de erro 503
    60% de sucesso
    """
    rand = random.random()
    
    if rand < 0.3:
        # 30% - Erro interno do servidor
        return jsonify({"erro": "Erro interno aleatório"}), 500
    elif rand < 0.4:
        # 10% - Serviço indisponível
        return jsonify({"erro": "Serviço temporariamente indisponível"}), 503
    else:
        # 60% - Sucesso
        return jsonify({
            "mensagem": "Requisição bem-sucedida!",
            "numero_sorte": random.randint(1, 100)
        })


@app.route("/api/cpu-intensive")
def endpoint_cpu_intensive():
    """
    Endpoint que consome CPU
    Útil para testar limites de processamento
    """
    # Operação que consome CPU
    resultado = sum([i ** 2 for i in range(10000)])
    
    return jsonify({
        "mensagem": "Operação CPU-intensive concluída",
        "resultado": resultado
    })


@app.errorhandler(404)
def nao_encontrado(e):
    """Handler para 404"""
    return jsonify({"erro": "Endpoint não encontrado"}), 404


@app.errorhandler(500)
def erro_interno(e):
    """Handler para 500"""
    return jsonify({"erro": "Erro interno do servidor"}), 500


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🚀 API de Exemplo para Testes de Carga")
    print("=" * 60)
    print("\n📍 Servidor iniciando em: http://localhost:5000")
    print("\n📚 Endpoints disponíveis:")
    print("   GET    http://localhost:5000/")
    print("   GET    http://localhost:5000/api/produtos")
    print("   GET    http://localhost:5000/api/produtos/<id>")
    print("   POST   http://localhost:5000/api/produtos")
    print("   PUT    http://localhost:5000/api/produtos/<id>")
    print("   DELETE http://localhost:5000/api/produtos/<id>")
    print("   GET    http://localhost:5000/api/slow")
    print("   GET    http://localhost:5000/api/random-error")
    print("   GET    http://localhost:5000/api/stats")
    print("\n💡 Para testar com Locust:")
    print("   locust -f exemplo_basico.py --host http://localhost:5000")
    print("\n⏹️  Pressione CTRL+C para parar o servidor")
    print("=" * 60 + "\n")
    
    # Modo debug desligado para performance melhor em testes
    app.run(debug=False, host="0.0.0.0", port=5000, threaded=True)


"""
EXEMPLO DE TESTE LOCUST PARA ESTA API:
=======================================

Crie um arquivo: teste_api_local.py

```python
from locust import HttpUser, task, between
import json
import random

class UsuarioAPI(HttpUser):
    wait_time = between(1, 3)
    
    @task(5)
    def listar_produtos(self):
        self.client.get("/api/produtos")
    
    @task(3)
    def ver_produto(self):
        produto_id = random.randint(1, 5)
        self.client.get(f"/api/produtos/{produto_id}")
    
    @task(2)
    def criar_produto(self):
        novo_produto = {
            "nome": f"Produto Teste {random.randint(1, 1000)}",
            "preco": random.uniform(10, 1000),
            "estoque": random.randint(1, 100)
        }
        self.client.post("/api/produtos", json=novo_produto)
    
    @task(1)
    def testar_endpoint_lento(self):
        with self.client.get("/api/slow", catch_response=True) as response:
            if response.elapsed.total_seconds() > 6:
                response.failure("Muito lento!")
    
    @task(1)
    def testar_resiliencia(self):
        # Testa endpoint que pode falhar
        with self.client.get("/api/random-error", catch_response=True) as response:
            if response.status_code in [500, 503]:
                # Esperado, não marca como falha
                response.success()
```

Execute:
locust -f teste_api_local.py --host http://localhost:5000


DICAS:
======

1. Execute esta API em um terminal
2. Execute o Locust em outro terminal
3. Observe logs da API enquanto testa
4. Use diferentes números de usuários
5. Observe quando a API começa a ficar lenta


MODIFICAÇÕES SUGERIDAS:
=======================

1. Adicione autenticação (JWT, API Key)
2. Adicione banco de dados real (SQLite, PostgreSQL)
3. Adicione cache (Redis)
4. Adicione rate limiting
5. Adicione logging mais detalhado
"""

