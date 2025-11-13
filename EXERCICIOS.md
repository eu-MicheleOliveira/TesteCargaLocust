# 📝 Exercícios Práticos - Locust

## Exercícios para Praticar

Este documento contém exercícios práticos organizados por nível de dificuldade para ajudar os alunos a consolidar o aprendizado sobre testes de carga com Locust.

---

## 🟢 Nível Básico

### Exercício 1: Modificando Wait Time
**Objetivo**: Entender como wait_time afeta a carga

1. Abra `exemplo_basico.py`
2. Mude `wait_time = between(1, 3)` para `between(5, 10)`
3. Execute o teste com 10 usuários
4. Compare o RPS (requests per second) com o original

**Pergunta**: Por que o RPS diminuiu?

---

### Exercício 2: Adicionando Nova Tarefa
**Objetivo**: Criar uma nova task

1. No `exemplo_basico.py`, adicione uma nova task que acessa `/users`
2. Execute o teste
3. Observe a distribuição de requisições no dashboard

**Código esperado**:
```python
@task
def listar_usuarios(self):
    response = self.client.get("/users")
    if response.status_code == 200:
        print(f"✓ {len(response.json())} usuários encontrados")
```

---

### Exercício 3: Teste de Stress Simples
**Objetivo**: Encontrar o limite de usuários simultâneos

1. Execute `exemplo_basico.py` com:
   - 10 usuários
   - 50 usuários
   - 100 usuários
   - 500 usuários

2. Anote para cada teste:
   - RPS médio
   - Tempo de resposta médio
   - Taxa de falhas

**Tabela para preencher**:
```
Usuários | RPS | Tempo Resp. (ms) | Falhas (%)
---------|-----|------------------|------------
10       |     |                  |
50       |     |                  |
100      |     |                  |
500      |     |                  |
```

---

## 🟡 Nível Intermediário

### Exercício 4: Trabalhando com Pesos
**Objetivo**: Simular comportamento realista com pesos

**Cenário**: Em um blog, estudos mostram que:
- 50% dos usuários apenas listam posts
- 30% leem posts específicos
- 15% veem comentários
- 5% visualizam perfis de usuários

1. Crie um arquivo `exercicio_blog.py`
2. Implemente as 4 tarefas com os pesos apropriados
3. Execute e valide se a distribuição está correta

**Dica**: Se peso total = 20, então:
- Listar posts: weight = 10
- Ler post: weight = 6
- Ver comentários: weight = 3
- Ver perfil: weight = 1

---

### Exercício 5: Validação de Respostas
**Objetivo**: Adicionar validações de conteúdo

1. Modifique `exemplo_basico.py`
2. Na task `listar_posts`, adicione validações:
   - Verificar se retornou pelo menos 50 posts
   - Verificar se cada post tem campos 'title' e 'body'
   - Marcar como falha se validação não passar

**Código esperado**:
```python
with self.client.get("/posts", catch_response=True) as response:
    if response.status_code == 200:
        posts = response.json()
        if len(posts) >= 50:
            # Validar campos obrigatórios
            for post in posts[:5]:  # Valida primeiros 5
                if 'title' not in post or 'body' not in post:
                    response.failure("Post sem campos obrigatórios")
                    return
            response.success()
        else:
            response.failure(f"Poucos posts: {len(posts)}")
```

---

### Exercício 6: Correlação de Dados
**Objetivo**: Usar dados de uma requisição em outra

**Cenário**: 
1. Listar todos os posts (GET /posts)
2. Pegar um post aleatório da resposta
3. Buscar os comentários desse post (GET /posts/X/comments)

Implemente isso em uma única task que faz as duas requisições correlacionadas.

---

## 🟠 Nível Avançado

### Exercício 7: API Local - CRUD Completo
**Objetivo**: Testar sua própria API

1. Crie uma API REST simples (pode usar Flask/FastAPI)
2. Implemente endpoints:
   - GET /items - listar itens
   - POST /items - criar item
   - GET /items/{id} - buscar item
   - PUT /items/{id} - atualizar item
   - DELETE /items/{id} - deletar item

3. Crie teste Locust que:
   - Cria itens (POST)
   - Guarda os IDs retornados
   - Busca os itens criados (GET)
   - Atualiza alguns (PUT)
   - Deleta outros (DELETE)

**Dica**: Use `self.item_ids = []` para guardar IDs entre requisições

---

### Exercício 8: Fluxo Sequencial Customizado
**Objetivo**: Criar jornada de usuário específica

**Cenário - Sistema de Biblioteca**:
1. Usuário faz login
2. Busca um livro
3. Visualiza detalhes do livro
4. Adiciona aos favoritos
5. Faz logout

Implemente usando `SequentialTaskSet`.

---

### Exercício 9: Múltiplos Perfis de Usuário
**Objetivo**: Simular diferentes tipos de usuários

**Cenário - Rede Social**:
Crie 3 tipos de usuários:

1. **Leitor Passivo** (weight=6):
   - Apenas visualiza feed
   - Não interage

2. **Usuário Ativo** (weight=3):
   - Visualiza feed
   - Curte posts
   - Comenta ocasionalmente

3. **Criador de Conteúdo** (weight=1):
   - Cria novos posts
   - Responde comentários
   - Compartilha conteúdo

Implemente as 3 classes e execute com 100 usuários totais.

---

## 🔴 Nível Especialista

### Exercício 10: Eventos Customizados e Métricas
**Objetivo**: Coletar métricas de negócio

Implemente um teste que rastreie:
- Quantas compras foram concluídas com sucesso
- Valor total de vendas simulado
- Taxa de conversão (compras / visitantes)
- Tempo médio para checkout

**Dica**: Use eventos do Locust:
```python
from locust import events

compras_total = 0
valor_total = 0

@events.request.add_listener
def rastrear_checkout(request_type, name, response, **kwargs):
    global compras_total, valor_total
    if "checkout" in name.lower() and response.status_code == 200:
        compras_total += 1
        # Extrair valor da resposta...

@events.test_stop.add_listener
def mostrar_estatisticas(environment, **kwargs):
    print(f"\n🎯 Estatísticas Finais:")
    print(f"   Total de compras: {compras_total}")
    print(f"   Valor total: R$ {valor_total:.2f}")
```

---

### Exercício 11: Teste de Resiliência
**Objetivo**: Ver como sistema se comporta sob falhas

1. Crie um teste que:
   - Aumenta usuários gradualmente (0 → 100 em 2 min)
   - Mantém carga constante (100 por 5 min)
   - Diminui gradualmente (100 → 0 em 2 min)

2. Use `LoadTestShape` customizado:
```python
from locust import LoadTestShape

class MinhaRampa(LoadTestShape):
    stages = [
        {"duration": 120, "users": 100, "spawn_rate": 10},
        {"duration": 420, "users": 100, "spawn_rate": 10},
        {"duration": 540, "users": 0, "spawn_rate": 10},
    ]
    
    def tick(self):
        run_time = self.get_run_time()
        for stage in self.stages:
            if run_time < stage["duration"]:
                return (stage["users"], stage["spawn_rate"])
        return None
```

---

### Exercício 12: Teste Distribuído
**Objetivo**: Executar teste em múltiplas máquinas

**Setup**:
1. Máquina Master:
   ```bash
   locust -f teste.py --master --host <url>
   ```

2. Máquinas Workers (pode ser múltiplas):
   ```bash
   locust -f teste.py --worker --master-host <ip-do-master>
   ```

3. Execute teste com 1000+ usuários distribuídos

**Pergunta**: Qual a vantagem de usar modo distribuído?

---

## 🎓 Projeto Final

### Projeto Integrador: Sistema Completo de E-Commerce

**Requisitos**:

1. **Criar uma API de E-Commerce** (pode usar API fake/mock):
   - Autenticação
   - Catálogo de produtos
   - Carrinho
   - Checkout
   - Histórico de pedidos

2. **Implementar 4 perfis de usuário**:
   - Visitante anônimo
   - Usuário registrado
   - Comprador frequente
   - Admin (consultas)

3. **Métricas a coletar**:
   - Taxa de conversão
   - Valor médio do pedido
   - Tempo médio de checkout
   - Taxa de abandono de carrinho

4. **Testes de carga**:
   - Teste com 50, 100, 500 usuários
   - Identifique gargalos
   - Proponha melhorias

5. **Documentação**:
   - Relatório com resultados
   - Gráficos de performance
   - Análise de gargalos
   - Recomendações

---

## 📊 Critérios de Avaliação

Para cada exercício, avalie:

- ✅ **Funcionalidade**: O código funciona corretamente?
- ✅ **Boas Práticas**: Usa conceitos do Locust adequadamente?
- ✅ **Comentários**: Código está bem documentado?
- ✅ **Análise**: Resultados foram interpretados corretamente?
- ✅ **Criatividade**: Adicionou algo além do solicitado?

---

## 💡 Dicas Gerais

1. **Comece simples**: Faça funcionar primeiro, otimize depois
2. **Teste localmente**: Use APIs públicas ou localhost
3. **Documente tudo**: Anote comandos, resultados, observações
4. **Questione**: Por que este endpoint é mais lento?
5. **Compare**: Como diferentes números de usuários afetam?

---

## 🆘 Soluções

Soluções para os exercícios estão disponíveis em:
`/solucoes/exercicio_X.py`

**Mas tente fazer sozinho primeiro!** 💪

---

## 📚 Recursos Adicionais

- [Locust Documentation](https://docs.locust.io)
- [HTTP Status Codes](https://httpstatuses.com)
- [REST API Best Practices](https://restfulapi.net)
- [Performance Testing Guide](https://martinfowler.com/articles/performance-testing.html)

Bons estudos! 🚀

