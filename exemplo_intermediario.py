"""
EXEMPLO INTERMEDIÁRIO - Teste com Múltiplos Endpoints e Pesos
==============================================================

Este exemplo demonstra conceitos mais avançados:
- Múltiplas tarefas com pesos diferentes
- Simulação de comportamento realista
- Diferentes endpoints de uma API

CONCEITOS ABORDADOS:
- @task(weight) - Distribuição de probabilidade
- Múltiplas tasks
- Navegação entre diferentes recursos
- Validação de respostas

CENÁRIO:
Simular usuários interagindo com uma API de blog, onde algumas
ações são mais comuns que outras (ex: ler posts é mais comum que ler comentários).
"""

from locust import HttpUser, task, between
import random


class UsuarioBlog(HttpUser):
    """
    Simula um usuário navegando em um blog com diferentes padrões de uso.
    """
    
    # Tempo de espera entre ações: 2 a 5 segundos
    wait_time = between(2, 5)
    
    @task(5)  # Peso 5 - Esta tarefa é 5x mais provável de ser executada
    def listar_posts(self):
        """
        Ação mais comum: Listar todos os posts
        
        Peso 5 significa que esta tarefa tem 5x mais chance de ser
        escolhida comparada a uma tarefa com peso 1.
        """
        with self.client.get("/posts", catch_response=True) as response:
            # catch_response=True: Permite marcar manualmente se foi sucesso ou falha
            
            if response.status_code == 200:
                posts = response.json()
                if len(posts) > 0:
                    response.success()  # Marca como sucesso
                    print(f"📋 {len(posts)} posts carregados")
                else:
                    response.failure("Nenhum post retornado")
            else:
                response.failure(f"Status code: {response.status_code}")
    
    @task(3)  # Peso 3 - Moderadamente comum
    def visualizar_post_aleatorio(self):
        """
        Visualizar um post aleatório (simula usuário clicando em posts)
        
        Peso 3: Mais comum que ver comentários, menos comum que listar posts
        """
        # Escolhe um ID aleatório entre 1 e 100
        post_id = random.randint(1, 100)
        
        with self.client.get(f"/posts/{post_id}", catch_response=True) as response:
            if response.status_code == 200:
                post = response.json()
                response.success()
                print(f"📖 Lendo: '{post.get('title', 'Sem título')}'")
            elif response.status_code == 404:
                # 404 pode ser esperado (nem todos os IDs existem)
                response.success()  # Não conta como falha
                print(f"⚠️  Post {post_id} não encontrado")
            else:
                response.failure(f"Erro inesperado: {response.status_code}")
    
    @task(2)  # Peso 2 - Menos comum
    def listar_usuarios(self):
        """
        Listar usuários do blog
        
        Peso 2: Ação menos frequente
        """
        response = self.client.get("/users")
        
        if response.status_code == 200:
            usuarios = response.json()
            print(f"👥 {len(usuarios)} usuários no sistema")
    
    @task(1)  # Peso 1 - Menos comum de todas
    def visualizar_comentarios(self):
        """
        Visualizar comentários de um post aleatório
        
        Peso 1: Ação mais rara (nem todos usuários leem comentários)
        """
        post_id = random.randint(1, 10)
        
        response = self.client.get(f"/posts/{post_id}/comments")
        
        if response.status_code == 200:
            comentarios = response.json()
            print(f"💬 Post {post_id} tem {len(comentarios)} comentários")
    
    @task(1)
    def visualizar_albuns(self):
        """
        Visualizar álbuns (também raro)
        """
        response = self.client.get("/albums")
        
        if response.status_code == 200:
            albuns = response.json()
            print(f"🖼️  {len(albuns)} álbuns disponíveis")


"""
COMO EXECUTAR:
==============

locust -f exemplo_intermediario.py --host https://jsonplaceholder.typicode.com

Ou modo headless:

locust -f exemplo_intermediario.py --headless --users 20 --spawn-rate 5 --run-time 1m --host https://jsonplaceholder.typicode.com


ENTENDENDO OS PESOS:
====================

Com os pesos definidos (5, 3, 2, 1, 1), temos um total de 12.

Probabilidades:
- listar_posts: 5/12 ≈ 41.7%
- visualizar_post_aleatorio: 3/12 = 25%
- listar_usuarios: 2/12 ≈ 16.7%
- visualizar_comentarios: 1/12 ≈ 8.3%
- visualizar_albuns: 1/12 ≈ 8.3%

Isso simula comportamento realista onde usuários fazem mais
de certas ações do que outras.


O QUE OBSERVAR:
===============

1. No Locust Dashboard, observe a distribuição de requisições
2. /posts deve ter ~41% das requisições
3. Tempo de resposta varia por endpoint
4. Algumas requisições podem falhar (normal em testes de carga)


EXERCÍCIOS:
===========

1. Mude os pesos e observe como a distribuição muda
2. Adicione uma nova task com peso 10
3. Use only @task (sem peso) em todas e compare
4. Adicione validação de conteúdo nas respostas
5. Crie um relatório das ações mais rápidas vs mais lentas
"""

