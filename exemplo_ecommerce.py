"""
EXEMPLO REALISTA - E-Commerce
==============================

Este exemplo simula o comportamento de usuários em um e-commerce,
demonstrando um cenário próximo do mundo real.

CONCEITOS ABORDADOS:
- Jornada completa do usuário
- Correlação complexa de dados
- Diferentes perfis de usuário
- Métricas de negócio

CENÁRIO:
Simular diferentes tipos de usuários em uma loja online:
- Navegadores (só olham)
- Compradores (finalizam compra)
- Pesquisadores (buscam produtos específicos)
"""

from locust import HttpUser, task, between, SequentialTaskSet
import random
import json


class NavegadorCasual(HttpUser):
    """
    Usuário que apenas navega, não compra
    
    Representa ~70% dos visitantes de um e-commerce real
    """
    
    weight = 7  # 70% dos usuários serão deste tipo
    wait_time = between(2, 8)  # Navegam mais devagar
    
    @task(5)
    def ver_vitrine(self):
        """
        Ver produtos em destaque na página inicial
        """
        response = self.client.get("/products")
        
        if response.status_code == 200:
            produtos = response.json()
            print(f"👀 Navegador viu {len(produtos)} produtos na vitrine")
    
    @task(3)
    def ver_produto_aleatorio(self):
        """
        Clicar em um produto aleatório para ver detalhes
        """
        produto_id = random.randint(1, 20)
        response = self.client.get(f"/products/{produto_id}")
        
        if response.status_code == 200:
            produto = response.json()
            print(f"🔍 Visualizou: {produto.get('title', 'produto')}")
    
    @task(2)
    def ver_categorias(self):
        """
        Navegar por categorias
        """
        categorias = ["electronics", "jewelery", "men's clothing", "women's clothing"]
        categoria = random.choice(categorias)
        
        response = self.client.get(f"/products/category/{categoria}")
        
        if response.status_code == 200:
            produtos = response.json()
            print(f"📂 Categoria '{categoria}': {len(produtos)} produtos")
    
    @task(1)
    def buscar_produto(self):
        """
        Simular uma busca (em API real teria endpoint de busca)
        """
        # Simula pesquisa olhando todos produtos
        response = self.client.get("/products?limit=5")
        
        if response.status_code == 200:
            print("🔎 Realizou uma busca")


class CompradorDecidido(HttpUser):
    """
    Usuário que entra para comprar
    
    Representa ~20% dos visitantes, mas gera a receita
    Segue um fluxo sequencial até o checkout
    """
    
    weight = 2  # 20% dos usuários
    wait_time = between(1, 4)  # Mais rápidos, sabem o que querem
    
    # Dados da sessão de compra
    carrinho = []
    total_carrinho = 0
    
    class JornadaDeCompra(SequentialTaskSet):
        """
        Fluxo sequencial: Buscar → Adicionar → Carrinho → Checkout
        """
        
        def on_start(self):
            """Inicializa o carrinho vazio"""
            self.user.carrinho = []
            self.user.total_carrinho = 0
            print("🛍️  Novo comprador chegou!")
        
        @task
        def buscar_produto(self):
            """
            PASSO 1: Buscar produto desejado
            """
            response = self.client.get("/products")
            
            if response.status_code == 200:
                produtos = response.json()
                # "Decide" comprar os primeiros 2 produtos
                self.user.produtos_interesse = produtos[:2]
                print(f"🎯 Comprador encontrou produtos de interesse")
        
        @task
        def ver_detalhes_produto(self):
            """
            PASSO 2: Ver detalhes dos produtos de interesse
            """
            if hasattr(self.user, 'produtos_interesse'):
                for produto in self.user.produtos_interesse:
                    produto_id = produto.get('id')
                    
                    response = self.client.get(
                        f"/products/{produto_id}",
                        name="GET /products/X [Detalhes]"
                    )
                    
                    if response.status_code == 200:
                        print(f"📱 Vendo detalhes: {produto.get('title', 'produto')[:30]}...")
        
        @task
        def adicionar_ao_carrinho(self):
            """
            PASSO 3: Adicionar produtos ao carrinho
            
            Em API real, seria POST /cart
            """
            if hasattr(self.user, 'produtos_interesse'):
                for produto in self.user.produtos_interesse:
                    # Simula adicionar ao carrinho (JSONPlaceholder não tem cart real)
                    carrinho_item = {
                        "productId": produto.get('id'),
                        "quantity": random.randint(1, 3)
                    }
                    
                    # Em API real:
                    # response = self.client.post("/cart", json=carrinho_item)
                    
                    self.user.carrinho.append(carrinho_item)
                    self.user.total_carrinho += produto.get('price', 0) * carrinho_item['quantity']
                
                print(f"🛒 Carrinho: {len(self.user.carrinho)} itens - Total: R${self.user.total_carrinho:.2f}")
        
        @task
        def visualizar_carrinho(self):
            """
            PASSO 4: Revisar carrinho antes de finalizar
            """
            # Em API real: GET /cart
            print(f"👁️  Revisando carrinho com {len(self.user.carrinho)} itens")
            
            # Simula ver o carrinho
            self.client.get("/carts/1", name="GET /carts/X [Visualizar]")
        
        @task
        def finalizar_compra(self):
            """
            PASSO 5: Fazer checkout (finalizar compra)
            """
            if len(self.user.carrinho) > 0:
                # Dados do checkout
                checkout_data = {
                    "userId": random.randint(1, 10),
                    "date": "2024-01-01",
                    "products": self.user.carrinho
                }
                
                # Em API real: POST /checkout ou POST /orders
                with self.client.post(
                    "/carts",
                    json=checkout_data,
                    catch_response=True,
                    name="POST /carts [Checkout]"
                ) as response:
                    
                    if response.status_code in [200, 201]:
                        response.success()
                        print(f"✅ COMPRA FINALIZADA! {len(self.user.carrinho)} itens - R${self.user.total_carrinho:.2f}")
                    else:
                        response.failure(f"Falha no checkout: {response.status_code}")
            
            # Após finalizar, encerra este fluxo
            self.interrupt()
    
    tasks = [JornadaDeCompra]


class PesquisadorComparativo(HttpUser):
    """
    Usuário que compara preços e características
    
    Representa ~10% dos visitantes
    Acessa muitos produtos mas raramente compra
    """
    
    weight = 1  # 10% dos usuários
    wait_time = between(3, 6)
    
    @task(3)
    def comparar_produtos_mesma_categoria(self):
        """
        Ver vários produtos da mesma categoria para comparar
        """
        categorias = ["electronics", "jewelery"]
        categoria = random.choice(categorias)
        
        response = self.client.get(f"/products/category/{categoria}")
        
        if response.status_code == 200:
            produtos = response.json()
            
            # "Compara" os 3 primeiros
            for produto in produtos[:3]:
                produto_id = produto.get('id')
                self.client.get(f"/products/{produto_id}")
            
            print(f"⚖️  Comparou {min(3, len(produtos))} produtos em {categoria}")
    
    @task(2)
    def verificar_reviews(self):
        """
        Verificar avaliações (em e-commerce real)
        
        Aqui simula acessando dados do produto múltiplas vezes
        """
        produto_id = random.randint(1, 20)
        
        # Acessa o produto
        response = self.client.get(f"/products/{produto_id}")
        
        if response.status_code == 200:
            print(f"⭐ Verificou reviews do produto {produto_id}")
    
    @task(1)
    def salvar_favorito(self):
        """
        Salvar produto como favorito para depois
        
        Em API real: POST /wishlist ou PUT /users/X/favorites
        """
        produto_id = random.randint(1, 20)
        
        # Simula salvar favorito
        favorito = {
            "userId": random.randint(1, 10),
            "productId": produto_id
        }
        
        # Em API real seria POST /favorites
        print(f"❤️  Salvou produto {produto_id} nos favoritos")


"""
CONFIGURAÇÃO MULTI-CLASSE:
==========================

Quando você tem múltiplas classes HttpUser, o Locust distribui
os usuários virtuais entre elas baseado no atributo 'weight':

- NavegadorCasual: weight = 7 (70%)
- CompradorDecidido: weight = 2 (20%)
- PesquisadorComparativo: weight = 1 (10%)

Total = 10 weights

Se você iniciar com 100 usuários:
- 70 serão NavegadorCasual
- 20 serão CompradorDecidido
- 10 serão PesquisadorComparativo

Isso simula tráfego realista!


COMO EXECUTAR:
==============

IMPORTANTE: Este exemplo usa API do fakestoreapi.com

1. Interface Web:
   locust -f exemplo_ecommerce.py --host https://fakestoreapi.com

2. Headless com muitos usuários:
   locust -f exemplo_ecommerce.py --headless --users 100 --spawn-rate 10 --run-time 3m --host https://fakestoreapi.com

3. Testar apenas Compradores:
   locust -f exemplo_ecommerce.py CompradorDecidido --host https://fakestoreapi.com


MÉTRICAS IMPORTANTES PARA E-COMMERCE:
======================================

1. **Taxa de Conversão**:
   - Compradores / Total de visitantes
   - No nosso caso: 20% (configurado pelo weight)

2. **Abandono de Carrinho**:
   - Quantos adicionam itens mas não finalizam
   - Monitore falhas no checkout

3. **Tempo de Checkout**:
   - Quanto tempo leva a jornada completa
   - Veja no relatório do Locust

4. **Produtos Mais Visualizados**:
   - Quais endpoints /products/X têm mais hits

5. **Performance sob Carga**:
   - Sistema aguenta 100 usuários simultâneos?
   - E 1000? 10000?


O QUE OBSERVAR NO DASHBOARD:
=============================

1. **Distribuição de Requisições**:
   - GET /products deve ser a mais comum
   - POST /carts (checkout) deve ser ~20%

2. **Tempos de Resposta**:
   - Visualização deve ser rápida (< 200ms)
   - Checkout pode ser mais lento (< 1s)

3. **Gargalos**:
   - Qual endpoint fica lento primeiro?
   - Onde começam os erros?

4. **RPS (Requisições/segundo)**:
   - Quantas transações o sistema processa?

5. **Taxa de Falha**:
   - Checkouts falhando = perda de receita!


EXERCÍCIOS AVANÇADOS:
=====================

1. **Adicione Carrinho Abandonado**:
   - Usuário que adiciona mas não finaliza
   
2. **Simule Promoções/Black Friday**:
   - Aumente o weight de CompradorDecidido para 5
   - Reduza wait_time para simular urgência
   
3. **Teste de Stress**:
   - Aumente usuários até o sistema falhar
   - Identifique o limite (breaking point)

4. **Métricas Customizadas**:
   - Conte quantas compras foram finalizadas
   - Calcule valor médio do carrinho
   
5. **Adicione Autenticação Real**:
   - Login antes de comprar
   - Mantém sessão com cookies

6. **Teste Mobile vs Desktop**:
   - Adicione User-Agent diferente
   - Compare performance


CENÁRIOS REALISTAS ADICIONAIS:
===============================

a) **Lançamento de Produto**:
   - Alta carga em produto específico
   - Simule todos acessando /products/1

b) **Horário de Pico**:
   - Aumente spawn-rate gradualmente
   - Simule horário de almoço

c) **Checkout Lento**:
   - Adicione time.sleep(2) no checkout
   - Observe filas se formando

d) **Integração com Pagamento**:
   - Adicione etapa de pagamento
   - Simule falhas de gateway (5% erros)


DICAS PRO:
==========

1. **Use eventos do Locust para métricas**:
   ```python
   from locust import events
   
   checkouts_sucesso = 0
   
   @events.request.add_listener
   def incrementa_checkout(request_type, name, **kwargs):
       global checkouts_sucesso
       if "Checkout" in name and kwargs.get("exception") is None:
           checkouts_sucesso += 1
   ```

2. **Perfis de Carga Customizados**:
   - Use LoadTestShape para simular padrões específicos
   - Ex: pico às 12h, baixa às 3h da manhã

3. **Monitore Backend**:
   - Use ferramentas como Grafana em paralelo
   - Correlacione RPS com uso de CPU/memória

4. **Testes Contínuos**:
   - Integre no CI/CD
   - Alerte se performance degrada


BOA SORTE COM OS TESTES! 🚀
"""

