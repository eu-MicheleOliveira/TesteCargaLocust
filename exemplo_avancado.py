"""
EXEMPLO AVANÇADO - Teste Completo com Autenticação e CRUD
==========================================================

Este exemplo demonstra conceitos avançados do Locust:
- Ciclo de vida do usuário (on_start, on_stop)
- Autenticação e manutenção de sessão
- Operações CRUD (Create, Read, Update, Delete)
- Correlação de dados entre requisições
- Tratamento de erros

CONCEITOS ABORDADOS:
- on_start(): Executado uma vez quando usuário inicia
- on_stop(): Executado quando usuário para
- POST, PUT, DELETE requests
- Contexto de dados do usuário
- Headers customizados

CENÁRIO:
Simular um usuário completo realizando operações em uma API REST.
"""

from locust import HttpUser, task, between, SequentialTaskSet
import json
import random


class UsuarioAutenticado(HttpUser):
    """
    Usuário que simula um ciclo completo: login, ações, logout
    """
    
    wait_time = between(1, 3)
    
    # Variáveis de instância para armazenar dados do usuário
    token = None
    user_id = None
    post_criado_id = None
    
    def on_start(self):
        """
        on_start: Executado UMA VEZ quando o usuário virtual é criado
        
        Ideal para:
        - Login/Autenticação
        - Configuração inicial
        - Carregar dados necessários
        """
        print("🚀 Novo usuário iniciando...")
        
        # Simula um login (JSONPlaceholder não tem auth real, mas demonstra o conceito)
        self.user_id = random.randint(1, 10)
        self.token = f"fake-token-{self.user_id}"
        
        # Em uma API real, você faria algo como:
        # response = self.client.post("/auth/login", json={
        #     "username": "usuario@exemplo.com",
        #     "password": "senha123"
        # })
        # self.token = response.json()["token"]
        
        print(f"✓ Usuário {self.user_id} autenticado com token: {self.token}")
    
    def on_stop(self):
        """
        on_stop: Executado quando o usuário virtual é destruído
        
        Ideal para:
        - Logout
        - Limpeza de recursos
        - Salvar estatísticas
        """
        print(f"👋 Usuário {self.user_id} encerrando sessão...")
    
    @task(3)
    def criar_post(self):
        """
        Operação CREATE - Criar um novo post
        
        POST é usado para criar novos recursos
        """
        # Dados do novo post
        novo_post = {
            "title": f"Post de teste do usuário {self.user_id}",
            "body": "Este é um post criado durante teste de carga",
            "userId": self.user_id
        }
        
        # Headers customizados (comum em APIs reais)
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"  # Simulando autenticação
        }
        
        with self.client.post(
            "/posts",
            data=json.dumps(novo_post),
            headers=headers,
            catch_response=True,
            name="POST /posts [Criar]"  # Nome customizado no relatório
        ) as response:
            
            if response.status_code == 201:  # 201 = Created
                post_criado = response.json()
                self.post_criado_id = post_criado.get('id')
                response.success()
                print(f"✓ Post criado com ID: {self.post_criado_id}")
            else:
                response.failure(f"Falha ao criar post: {response.status_code}")
    
    @task(5)
    def ler_posts(self):
        """
        Operação READ - Ler posts existentes
        
        GET é usado para buscar/ler recursos
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        
        response = self.client.get(
            f"/users/{self.user_id}/posts",
            headers=headers,
            name="GET /users/X/posts [Listar próprios]"
        )
        
        if response.status_code == 200:
            posts = response.json()
            print(f"📖 Usuário {self.user_id} tem {len(posts)} posts")
    
    @task(2)
    def atualizar_post(self):
        """
        Operação UPDATE - Atualizar um post existente
        
        PUT é usado para atualizar recursos completamente
        PATCH seria para atualização parcial
        """
        # Escolhe um post aleatório para atualizar
        post_id = random.randint(1, 100)
        
        post_atualizado = {
            "id": post_id,
            "title": f"Post atualizado por usuário {self.user_id}",
            "body": "Conteúdo atualizado durante teste de carga",
            "userId": self.user_id
        }
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }
        
        with self.client.put(
            f"/posts/{post_id}",
            data=json.dumps(post_atualizado),
            headers=headers,
            catch_response=True,
            name="PUT /posts/X [Atualizar]"
        ) as response:
            
            if response.status_code == 200:
                response.success()
                print(f"✓ Post {post_id} atualizado")
            else:
                response.failure(f"Falha ao atualizar: {response.status_code}")
    
    @task(1)
    def deletar_post(self):
        """
        Operação DELETE - Deletar um post
        
        DELETE é usado para remover recursos
        """
        # Deleta um post aleatório
        post_id = random.randint(1, 100)
        
        headers = {"Authorization": f"Bearer {self.token}"}
        
        with self.client.delete(
            f"/posts/{post_id}",
            headers=headers,
            catch_response=True,
            name="DELETE /posts/X [Deletar]"
        ) as response:
            
            if response.status_code == 200:
                response.success()
                print(f"🗑️  Post {post_id} deletado")
            else:
                response.failure(f"Falha ao deletar: {response.status_code}")
    
    @task(4)
    def buscar_com_filtros(self):
        """
        Busca com query parameters (filtros)
        """
        headers = {"Authorization": f"Bearer {self.token}"}
        
        # Query parameters na URL
        params = {"userId": self.user_id}
        
        response = self.client.get(
            "/posts",
            params=params,
            headers=headers,
            name="GET /posts?userId=X [Filtrado]"
        )
        
        if response.status_code == 200:
            posts_filtrados = response.json()
            print(f"🔍 Encontrados {len(posts_filtrados)} posts do usuário {self.user_id}")
    
    @task(2)
    def operacao_com_validacao(self):
        """
        Exemplo de validação de resposta mais complexa
        """
        response = self.client.get(f"/posts/1")
        
        if response.status_code == 200:
            post = response.json()
            
            # Validações de conteúdo
            assert "title" in post, "Post deve ter título"
            assert "body" in post, "Post deve ter corpo"
            assert "userId" in post, "Post deve ter userId"
            assert len(post["title"]) > 0, "Título não pode ser vazio"
            
            print(f"✓ Validações passaram para post 1")
        else:
            print(f"✗ Falha na requisição: {response.status_code}")


class UsuarioComFluxoSequencial(HttpUser):
    """
    BONUS: Exemplo de SequentialTaskSet
    
    Às vezes você quer que as tarefas executem em ORDEM específica,
    não aleatoriamente. Use SequentialTaskSet para isso.
    """
    
    wait_time = between(1, 2)
    
    class JornadaUsuario(SequentialTaskSet):
        """
        Define uma sequência fixa de tarefas
        """
        
        @task
        def passo1_listar(self):
            """Primeiro: Listar posts"""
            self.client.get("/posts")
            print("1️⃣ Listou posts")
        
        @task
        def passo2_selecionar(self):
            """Segundo: Selecionar um post"""
            self.client.get("/posts/1")
            print("2️⃣ Selecionou post")
        
        @task
        def passo3_comentarios(self):
            """Terceiro: Ver comentários"""
            self.client.get("/posts/1/comments")
            print("3️⃣ Viu comentários")
        
        @task
        def passo4_voltar(self):
            """Quarto: Voltar para listagem"""
            self.client.get("/posts")
            print("4️⃣ Voltou para listagem")
            
            # Após completar a sequência, para este usuário
            self.interrupt()
    
    tasks = [JornadaUsuario]


"""
COMO EXECUTAR:
==============

1. Testar usuário com operações aleatórias:
   locust -f exemplo_avancado.py --host https://jsonplaceholder.typicode.com

2. Testar apenas o fluxo sequencial:
   locust -f exemplo_avancado.py UsuarioComFluxoSequencial --host https://jsonplaceholder.typicode.com

3. Modo headless:
   locust -f exemplo_avancado.py --headless --users 15 --spawn-rate 3 --run-time 2m --host https://jsonplaceholder.typicode.com


CONCEITOS IMPORTANTES:
======================

1. **on_start()**: 
   - Executado 1x por usuário
   - Use para setup/login

2. **on_stop()**:
   - Executado 1x ao finalizar
   - Use para cleanup/logout

3. **Correlação de dados**:
   - self.post_criado_id mantém dados entre requisições
   - Simula comportamento real (criar, depois usar o ID)

4. **Headers customizados**:
   - Autenticação (Bearer token)
   - Content-Type
   - Qualquer header necessário

5. **catch_response=True**:
   - Permite validação manual
   - response.success() ou response.failure()

6. **name parameter**:
   - Customiza nome no relatório
   - Útil para agrupar endpoints similares


O QUE OBSERVAR:
===============

1. Verifique prints no terminal (ações de cada usuário)
2. No dashboard: distribuição de métodos HTTP
3. Tempos de resposta: POST/PUT geralmente mais lentos que GET
4. Taxa de erros por tipo de operação
5. Comportamento on_start (executado só no início)


EXERCÍCIOS:
===========

1. Adicione um fluxo de "favoritar post" após criar
2. Implemente retry logic para requisições que falham
3. Crie estatísticas customizadas (quantos posts criados)
4. Adicione timeout nas requisições
5. Simule upload de arquivo (multipart/form-data)
6. Crie um fluxo sequencial customizado para seu caso de uso


DICA IMPORTANTE:
================

JSONPlaceholder é uma API fake. Operações POST/PUT/DELETE
retornam sucesso mas não persistem dados realmente.

Para testar com API real:
1. Configure sua própria API local
2. Ajuste as URLs e autenticação
3. Cuidado com testes em produção!
"""

