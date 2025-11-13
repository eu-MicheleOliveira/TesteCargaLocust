"""
TESTE LOCUST PARA API LOCAL
============================

Este arquivo testa a API Flask incluída no projeto (api_exemplo_flask.py).

COMO USAR:
1. Em um terminal, execute a API:
   python api_exemplo_flask.py

2. Em outro terminal, execute este teste:
   locust -f teste_api_local.py --host http://localhost:5000

3. Acesse http://localhost:8089 e configure o teste
"""

from locust import HttpUser, task, between, SequentialTaskSet
import json
import random


class UsuarioBasicoAPI(HttpUser):
    """
    Usuário que faz operações básicas de leitura
    Representa ~60% dos usuários
    """
    
    weight = 6
    wait_time = between(1, 3)
    
    @task(5)
    def listar_produtos(self):
        """Ação mais comum: listar todos produtos"""
        with self.client.get("/api/produtos", catch_response=True) as response:
            if response.status_code == 200:
                data = response.json()
                print(f"📋 Listou {data.get('total', 0)} produtos")
                response.success()
            else:
                response.failure(f"Erro ao listar: {response.status_code}")
    
    @task(3)
    def ver_produto_aleatorio(self):
        """Ver detalhes de um produto aleatório"""
        produto_id = random.randint(1, 10)
        
        with self.client.get(
            f"/api/produtos/{produto_id}",
            catch_response=True,
            name="/api/produtos/[id]"
        ) as response:
            if response.status_code == 200:
                produto = response.json()
                print(f"👁️  Visualizou: {produto.get('nome', 'produto')}")
                response.success()
            elif response.status_code == 404:
                # 404 esperado para IDs que não existem
                response.success()
            else:
                response.failure(f"Erro inesperado: {response.status_code}")
    
    @task(1)
    def ver_estatisticas(self):
        """Ver estatísticas da API"""
        response = self.client.get("/api/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"📊 Total de requests: {stats.get('requests', {}).get('total', 0)}")


class UsuarioComOperacoesCRUD(HttpUser):
    """
    Usuário que faz operações de criar/atualizar/deletar
    Representa ~30% dos usuários
    """
    
    weight = 3
    wait_time = between(2, 5)
    
    # Armazena IDs de produtos criados por este usuário
    produtos_criados = []
    
    @task(5)
    def criar_produto(self):
        """Criar um novo produto"""
        novo_produto = {
            "nome": f"Produto Teste {random.randint(1000, 9999)}",
            "preco": round(random.uniform(10, 1000), 2),
            "estoque": random.randint(1, 100)
        }
        
        with self.client.post(
            "/api/produtos",
            json=novo_produto,
            catch_response=True,
            name="POST /api/produtos [Criar]"
        ) as response:
            if response.status_code == 201:
                produto_criado = response.json()
                produto_id = produto_criado.get("id")
                self.produtos_criados.append(produto_id)
                print(f"✅ Produto criado: ID {produto_id} - {produto_criado.get('nome')}")
                response.success()
            else:
                response.failure(f"Falha ao criar: {response.status_code}")
    
    @task(3)
    def atualizar_produto(self):
        """Atualizar um produto (criado por este usuário ou existente)"""
        # Escolhe entre produto próprio ou existente (ID 1-5)
        if self.produtos_criados and random.random() < 0.5:
            produto_id = random.choice(self.produtos_criados)
        else:
            produto_id = random.randint(1, 5)
        
        dados_atualizados = {
            "preco": round(random.uniform(10, 1000), 2),
            "estoque": random.randint(0, 200)
        }
        
        with self.client.put(
            f"/api/produtos/{produto_id}",
            json=dados_atualizados,
            catch_response=True,
            name="PUT /api/produtos/[id] [Atualizar]"
        ) as response:
            if response.status_code == 200:
                print(f"📝 Produto {produto_id} atualizado")
                response.success()
            elif response.status_code == 404:
                response.success()  # Não marca como erro
            else:
                response.failure(f"Erro ao atualizar: {response.status_code}")
    
    @task(1)
    def deletar_produto(self):
        """Deletar um produto"""
        # Preferencialmente deleta produtos que este usuário criou
        if self.produtos_criados:
            produto_id = self.produtos_criados.pop()
        else:
            # Tenta deletar produto aleatório (pode não existir)
            produto_id = random.randint(6, 20)
        
        with self.client.delete(
            f"/api/produtos/{produto_id}",
            catch_response=True,
            name="DELETE /api/produtos/[id] [Deletar]"
        ) as response:
            if response.status_code == 200:
                print(f"🗑️  Produto {produto_id} deletado")
                response.success()
            elif response.status_code == 404:
                response.success()  # Não marca como erro
            else:
                response.failure(f"Erro ao deletar: {response.status_code}")


class UsuarioTestadorResiliencia(HttpUser):
    """
    Usuário que testa endpoints problemáticos
    Representa ~10% dos usuários
    Útil para ver como sistema se comporta sob stress
    """
    
    weight = 1
    wait_time = between(3, 7)
    
    @task(3)
    def testar_endpoint_lento(self):
        """
        Testa endpoint lento
        Verifica se sistema aguenta operações demoradas
        """
        with self.client.get(
            "/api/slow",
            catch_response=True,
            timeout=10  # Timeout de 10 segundos
        ) as response:
            if response.status_code == 200:
                tempo = response.elapsed.total_seconds()
                print(f"🐌 Endpoint lento respondeu em {tempo:.2f}s")
                
                # Falha se muito lento
                if tempo > 8:
                    response.failure(f"Muito lento: {tempo}s")
                else:
                    response.success()
            else:
                response.failure(f"Erro: {response.status_code}")
    
    @task(2)
    def testar_endpoint_com_falhas(self):
        """
        Testa endpoint que falha aleatoriamente
        Verifica resiliência do sistema
        """
        with self.client.get(
            "/api/random-error",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                print("✅ Endpoint random-error: sucesso")
                response.success()
            elif response.status_code in [500, 503]:
                # Erros esperados deste endpoint
                print(f"⚠️  Erro esperado: {response.status_code}")
                response.success()  # Não marca como falha
            else:
                response.failure(f"Erro inesperado: {response.status_code}")
    
    @task(1)
    def testar_cpu_intensive(self):
        """Testa endpoint que consome CPU"""
        with self.client.get("/api/cpu-intensive", catch_response=True) as response:
            if response.status_code == 200:
                tempo = response.elapsed.total_seconds()
                print(f"⚙️  CPU-intensive: {tempo:.2f}s")
                response.success()
            else:
                response.failure(f"Erro: {response.status_code}")


class CompradorCompleto(HttpUser):
    """
    BONUS: Usuário com fluxo sequencial completo
    
    Simula jornada de compra:
    1. Ver lista de produtos
    2. Escolher um produto
    3. Verificar produto escolhido
    4. (Em sistema real: adicionar ao carrinho, checkout)
    """
    
    weight = 1
    wait_time = between(2, 4)
    
    class JornadaCompra(SequentialTaskSet):
        produto_escolhido = None
        
        @task
        def passo1_ver_vitrine(self):
            """Passo 1: Ver todos produtos disponíveis"""
            response = self.client.get("/api/produtos")
            if response.status_code == 200:
                data = response.json()
                produtos = data.get("produtos", [])
                
                if produtos:
                    # "Escolhe" um produto aleatório
                    self.produto_escolhido = random.choice(produtos)
                    print(f"1️⃣ Viu vitrine, interessou-se por: {self.produto_escolhido.get('nome')}")
        
        @task
        def passo2_ver_detalhes(self):
            """Passo 2: Ver detalhes do produto escolhido"""
            if self.produto_escolhido:
                produto_id = self.produto_escolhido.get("id")
                response = self.client.get(f"/api/produtos/{produto_id}")
                if response.status_code == 200:
                    print(f"2️⃣ Vendo detalhes do produto {produto_id}")
        
        @task
        def passo3_verificar_estoque(self):
            """Passo 3: Verificar estoque novamente"""
            if self.produto_escolhido:
                produto_id = self.produto_escolhido.get("id")
                response = self.client.get(f"/api/produtos/{produto_id}")
                
                if response.status_code == 200:
                    produto = response.json()
                    estoque = produto.get("estoque", 0)
                    print(f"3️⃣ Verificou estoque: {estoque} unidades")
        
        @task
        def passo4_finalizar(self):
            """Passo 4: Finalizar (em sistema real seria checkout)"""
            if self.produto_escolhido:
                nome = self.produto_escolhido.get("nome")
                preco = self.produto_escolhido.get("preco")
                print(f"4️⃣ 'Comprou' {nome} por R$ {preco}")
            
            # Encerra a sequência para este usuário
            self.interrupt()
    
    tasks = [JornadaCompra]


"""
COMO EXECUTAR DIFERENTES CENÁRIOS:
===================================

1. TESTE BÁSICO (10 usuários, 1 minuto):
   locust -f teste_api_local.py --headless --users 10 --spawn-rate 2 --run-time 1m --host http://localhost:5000

2. TESTE DE CARGA MÉDIA (50 usuários, 5 minutos):
   locust -f teste_api_local.py --headless --users 50 --spawn-rate 5 --run-time 5m --host http://localhost:5000

3. TESTE DE STRESS (200 usuários):
   locust -f teste_api_local.py --headless --users 200 --spawn-rate 10 --run-time 3m --host http://localhost:5000

4. INTERFACE WEB (mais fácil para iniciantes):
   locust -f teste_api_local.py --host http://localhost:5000
   # Acesse http://localhost:8089

5. TESTE ESPECÍFICO (apenas um tipo de usuário):
   locust -f teste_api_local.py UsuarioBasicoAPI --host http://localhost:5000

6. GERAR RELATÓRIO HTML:
   locust -f teste_api_local.py --headless --users 100 --run-time 2m --html relatorio.html --host http://localhost:5000


O QUE OBSERVAR:
===============

1. **Performance por endpoint**:
   - GET /api/produtos deve ser rápido (< 50ms)
   - POST deve ser um pouco mais lento (< 100ms)
   - /api/slow intencionalmente lento (2-5s)

2. **Distribuição de usuários**:
   - 60% UsuarioBasicoAPI (apenas leitura)
   - 30% UsuarioComOperacoesCRUD (escrita)
   - 10% UsuarioTestadorResiliencia (testes especiais)

3. **Taxa de erro**:
   - Deve ser baixa (< 1%)
   - /api/random-error terá falhas esperadas

4. **Escalabilidade**:
   - Como RPS muda de 10 para 100 usuários?
   - Quando sistema começa a degradar?

5. **Tempo de resposta**:
   - Mediana deve se manter estável
   - p95/p99 podem aumentar sob carga


EXERCÍCIO PROPOSTO:
===================

1. Execute com 10 usuários, anote RPS e tempo de resposta
2. Execute com 50 usuários, compare resultados
3. Execute com 100 usuários, observe degradação
4. Identifique o "breaking point" da API
5. Proponha melhorias (cache, otimizações, etc.)


TABELA PARA PREENCHER:
======================

Usuários | RPS  | Mediana (ms) | p95 (ms) | Erros (%) | Observações
---------|------|--------------|----------|-----------|-------------
10       |      |              |          |           |
50       |      |              |          |           |
100      |      |              |          |           |
200      |      |              |          |           |
500      |      |              |          |           |
"""

