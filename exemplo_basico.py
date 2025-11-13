"""
EXEMPLO BÁSICO - Teste de Carga com Locust
===========================================

Este é o exemplo mais simples possível de um teste com Locust.
Ideal para entender os conceitos fundamentais.

CONCEITOS ABORDADOS:
- Classe HttpUser
- Método @task
- wait_time
- Requisições HTTP GET

OBJETIVO:
Simular usuários acessando uma API pública e listando posts.
"""

from locust import HttpUser, task, between


class UsuarioBasico(HttpUser):
    """
    Classe que representa um usuário virtual realizando testes.
    
    HttpUser: Classe base do Locust que simula um usuário fazendo requisições HTTP.
    Cada instância desta classe representa um usuário único no teste.
    """
    
    # wait_time: Define quanto tempo o usuário "espera" entre cada tarefa
    # between(1, 3): Espera aleatoriamente entre 1 e 3 segundos
    # Isso simula comportamento humano real (ninguém clica instantaneamente)
    wait_time = between(1, 3)
    
    @task
    def listar_posts(self):
        """
        @task: Decorator que marca este método como uma tarefa a ser executada
        
        O Locust executará este método repetidamente enquanto o teste rodar.
        Cada execução representa uma ação do usuário.
        """
        
        # self.client: Cliente HTTP fornecido pelo Locust
        # Automaticamente coleta estatísticas de tempo de resposta, erros, etc.
        
        response = self.client.get("/posts")
        
        # Você pode adicionar validações simples
        if response.status_code == 200:
            print(f"✓ Sucesso! Retornados {len(response.json())} posts")
        else:
            print(f"✗ Erro {response.status_code}")
    
    @task
    def visualizar_post_especifico(self):
        """
        Segunda tarefa: Visualizar um post específico
        
        Esta tarefa será executada com a mesma probabilidade da anterior
        (por padrão, todas as tasks têm peso 1)
        """
        
        # Simula um usuário acessando o post de ID 1
        response = self.client.get("/posts/1")
        
        if response.status_code == 200:
            post = response.json()
            print(f"✓ Post visualizado: {post.get('title', 'Sem título')}")


"""
COMO EXECUTAR ESTE EXEMPLO:
===========================

1. MODO INTERFACE WEB (Recomendado):
   
   locust -f exemplo_basico.py --host https://jsonplaceholder.typicode.com
   
   Depois acesse: http://localhost:8089
   Configure: 10 usuários, spawn rate 2

2. MODO LINHA DE COMANDO:
   
   locust -f exemplo_basico.py --headless --users 10 --spawn-rate 2 --run-time 30s --host https://jsonplaceholder.typicode.com


O QUE OBSERVAR:
===============

No dashboard do Locust você verá:

- Total de requisições feitas
- Tempo médio de resposta
- RPS (Requisições por segundo)
- Número de falhas
- Gráficos de performance em tempo real

EXERCÍCIOS:
===========

1. Mude wait_time para between(5, 10) e observe a diferença no RPS
2. Adicione uma terceira task para GET /posts/2
3. Execute com 50 usuários e compare os resultados
4. Adicione um print do tempo de resposta: print(f"Tempo: {response.elapsed.total_seconds()}s")
"""

