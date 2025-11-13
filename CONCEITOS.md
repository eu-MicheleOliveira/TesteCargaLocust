# 📚 Conceitos Fundamentais de Teste de Carga

## O que é Teste de Carga?

Teste de carga é uma técnica de teste de software que avalia o comportamento de um sistema sob uma carga específica de usuários ou transações simultâneas. O objetivo é identificar gargalos, validar capacidade e garantir que o sistema atende aos requisitos de performance.

---

## 🎯 Tipos de Testes de Performance

### 1. Teste de Carga (Load Testing)
- **O que é**: Testar sistema com carga esperada normal e pico
- **Objetivo**: Validar se sistema aguenta carga prevista
- **Exemplo**: E-commerce deve aguentar 10.000 usuários simultâneos

### 2. Teste de Stress (Stress Testing)
- **O que é**: Testar além da capacidade máxima
- **Objetivo**: Encontrar ponto de quebra do sistema
- **Exemplo**: Aumentar usuários até sistema falhar

### 3. Teste de Pico (Spike Testing)
- **O que é**: Aumento súbito e dramático de carga
- **Objetivo**: Ver como sistema reage a picos inesperados
- **Exemplo**: Black Friday, lançamento de produto

### 4. Teste de Resistência (Soak Testing / Endurance)
- **O que é**: Carga constante por período prolongado
- **Objetivo**: Identificar memory leaks, degradação gradual
- **Exemplo**: 1000 usuários por 24 horas

### 5. Teste de Escalabilidade (Scalability Testing)
- **O que é**: Aumentar carga gradualmente
- **Objetivo**: Determinar capacidade de escalar
- **Exemplo**: Como performance muda de 100 para 10.000 usuários

---

## 📊 Métricas Importantes

### Tempo de Resposta (Response Time)
- **Definição**: Tempo entre enviar requisição e receber resposta completa
- **Medidas**:
  - **Mínimo**: Melhor caso
  - **Máximo**: Pior caso
  - **Média**: Tendência geral (pode ser enganosa!)
  - **Mediana (p50)**: 50% das requisições foram mais rápidas
  - **p95**: 95% das requisições foram mais rápidas
  - **p99**: 99% das requisições foram mais rápidas

**Por que p95/p99 são importantes?**
- Média pode esconder problemas
- Alguns usuários terão experiência ruim
- SLAs geralmente usam percentis

**Exemplo**:
```
Se p95 = 500ms:
- 95% dos usuários tiveram resposta < 500ms
- 5% tiveram resposta > 500ms (podem estar insatisfeitos!)
```

### Throughput (Taxa de Transferência)
- **Definição**: Quantidade de trabalho processado por unidade de tempo
- **Medidas**:
  - **RPS**: Requisições por segundo
  - **TPS**: Transações por segundo
  - **RPM**: Requisições por minuto

**Exemplo**: Sistema processa 1000 RPS

### Taxa de Erro (Error Rate)
- **Definição**: Porcentagem de requisições que falharam
- **Tipos de erro**:
  - **4xx**: Erro do cliente (404, 400, 401, etc.)
  - **5xx**: Erro do servidor (500, 503, etc.)
  - **Timeout**: Requisição expirou
  - **Connection Error**: Não conseguiu conectar

**Aceitável**: Geralmente < 0.1% em produção

### Utilização de Recursos
- **CPU**: Porcentagem de uso do processador
- **Memória**: RAM utilizada
- **Disco**: I/O operations
- **Rede**: Bandwidth utilizado
- **Conexões**: Número de conexões ativas

---

## 🎭 Conceitos do Locust

### HttpUser
- Classe base que simula um usuário
- Cada instância = 1 usuário virtual
- Faz requisições HTTP ao sistema testado

```python
class MeuUsuario(HttpUser):
    # Configurações do usuário
    pass
```

### @task
- Marca um método como tarefa a ser executada
- Locust escolhe aleatoriamente entre tasks
- Pode ter peso: `@task(5)` é 5x mais provável

```python
@task(3)  # Peso 3
def minha_tarefa(self):
    self.client.get("/endpoint")
```

### wait_time
- Tempo de espera entre execução de tarefas
- Simula "tempo de pensar" do usuário
- Tipos:
  - `between(min, max)`: Aleatório entre min e max
  - `constant(tempo)`: Sempre o mesmo tempo
  - `constant_pacing(tempo)`: Mantém ritmo constante

```python
wait_time = between(1, 5)  # Espera 1-5 segundos
```

### self.client
- Cliente HTTP fornecido pelo Locust
- Coleta automaticamente estatísticas
- Métodos: get(), post(), put(), delete(), patch()

```python
response = self.client.get("/api/users")
```

### on_start() e on_stop()
- `on_start()`: Executado UMA VEZ quando usuário inicia
- `on_stop()`: Executado UMA VEZ quando usuário termina
- Útil para login/logout, setup/cleanup

```python
def on_start(self):
    # Fazer login
    self.token = self.login()

def on_stop(self):
    # Fazer logout
    self.logout()
```

### catch_response
- Permite controle manual de sucesso/falha
- Útil para validações customizadas

```python
with self.client.get("/api", catch_response=True) as response:
    if response.json()["status"] == "ok":
        response.success()
    else:
        response.failure("Status não é OK")
```

### SequentialTaskSet
- Executa tarefas em ORDEM, não aleatoriamente
- Útil para jornadas de usuário específicas

```python
class Jornada(SequentialTaskSet):
    @task
    def passo1(self):
        # Sempre executa primeiro
        pass
    
    @task
    def passo2(self):
        # Sempre executa segundo
        pass
```

### weight (para classes)
- Define proporção de usuários de cada tipo
- Útil para simular diferentes perfis

```python
class UsuarioComum(HttpUser):
    weight = 8  # 80% dos usuários

class UsuarioAdmin(HttpUser):
    weight = 2  # 20% dos usuários
```

---

## 🔄 Ciclo de Vida de um Teste

```
1. Inicialização
   ↓
2. on_start() [por usuário]
   ↓
3. Loop de execução:
   - Escolhe uma task aleatória (ou sequencial)
   - Executa a task
   - wait_time
   - Repete
   ↓
4. on_stop() [por usuário]
   ↓
5. Finalização e relatório
```

---

## 🎲 Distribuição de Tarefas

### Sem Pesos (Distribuição Uniforme)
```python
@task
def tarefa_a(self): pass  # 33.3%

@task
def tarefa_b(self): pass  # 33.3%

@task
def tarefa_c(self): pass  # 33.3%
```

### Com Pesos (Distribuição Customizada)
```python
@task(5)
def tarefa_a(self): pass  # 50% (5/10)

@task(3)
def tarefa_b(self): pass  # 30% (3/10)

@task(2)
def tarefa_c(self): pass  # 20% (2/10)
```

---

## 📈 Lei de Little

**Fórmula fundamental de teoria de filas:**

```
L = λ × W

Onde:
L = Número de usuários no sistema
λ = Taxa de chegada (throughput)
W = Tempo médio no sistema (response time)
```

**Exemplo Prático**:
- Se você quer 1000 RPS
- E cada requisição leva 500ms (0.5s)
- Você precisa de: L = 1000 × 0.5 = 500 usuários

---

## 🎯 Definindo SLAs

**SLA (Service Level Agreement)**: Acordo de nível de serviço

Exemplos de SLAs:
- ✅ 95% das requisições < 500ms
- ✅ 99% das requisições < 1s
- ✅ Taxa de erro < 0.1%
- ✅ Disponibilidade > 99.9%

### Como Definir SLAs:

1. **Analise requisitos de negócio**:
   - E-commerce: checkout < 2s
   - API de pagamento: < 200ms
   - Dashboard admin: < 5s

2. **Considere expectativas do usuário**:
   - Mobile: espera < 1s
   - Busca: espera < 500ms
   - Relatório complexo: até 10s aceitável

3. **Avalie custo vs benefício**:
   - Melhorar de 100ms para 50ms: muito caro
   - Melhorar de 10s para 1s: essencial

---

## 🚦 Interpretando Resultados

### ✅ Sistema Saudável
- Tempo de resposta consistente
- Taxa de erro < 0.1%
- CPU/Memória estáveis
- Throughput linear com usuários

### ⚠️ Sistema sob Pressão
- Tempo de resposta aumentando gradualmente
- Erros ocasionais (< 1%)
- CPU/Memória alto mas estável
- Throughput começando a platô

### ❌ Sistema Sobrecarregado
- Tempo de resposta crescendo exponencialmente
- Muitos erros (> 5%)
- CPU/Memória em limite
- Timeouts frequentes
- Throughput diminuindo

---

## 🔍 Identificando Gargalos

### Tipos de Gargalos:

1. **CPU Bound**:
   - CPU em 100%
   - Tempo de resposta alto
   - **Solução**: Otimizar código, mais CPUs

2. **Memory Bound**:
   - Memória cheia
   - Swap alto
   - **Solução**: Mais RAM, otimizar uso

3. **I/O Bound**:
   - Disco lento
   - Database queries lentas
   - **Solução**: Caching, otimizar queries, SSD

4. **Network Bound**:
   - Bandwidth saturado
   - Alta latência
   - **Solução**: CDN, compressão, mais bandwidth

5. **Application Bound**:
   - Código ineficiente
   - Algoritmos ruins
   - **Solução**: Profiling, refatoração

---

## 🎨 Padrões de Carga

### Padrão Constante
```
Usuários
  100 |████████████████████████
   50 |
    0 |________________________
         Tempo →
```

### Padrão Rampa (Ramp-up)
```
Usuários
  100 |            ████████████
   50 |      ██████
    0 |██████___________________
         Tempo →
```

### Padrão Pico (Spike)
```
Usuários
  100 |        ██
   50 |      ██  ██
    0 |██████      █████████████
         Tempo →
```

### Padrão Escada (Step)
```
Usuários
  100 |            ████████████
   50 |      ██████
   25 |███████
    0 |________________________
         Tempo →
```

---

## 📋 Checklist de Teste de Carga

Antes de Executar:
- [ ] Ambiente de teste isolado?
- [ ] Dados de teste preparados?
- [ ] Monitoramento configurado?
- [ ] SLAs definidos?
- [ ] Aprovação para teste?

Durante o Teste:
- [ ] Monitorar CPU/Memória/Rede
- [ ] Observar logs de erro
- [ ] Verificar métricas de negócio
- [ ] Anotar anomalias

Após o Teste:
- [ ] Analisar resultados
- [ ] Comparar com SLAs
- [ ] Identificar gargalos
- [ ] Documentar descobertas
- [ ] Propor melhorias

---

## 🧮 Fórmulas Úteis

### Calcular Usuários Necessários
```
Usuários = RPS_desejado × Tempo_resposta_médio
```

### Calcular RPS Esperado
```
RPS = Usuários / (Tempo_resposta + Wait_time)
```

### Taxa de Erro
```
Taxa_erro = (Requisições_falhadas / Total_requisições) × 100
```

### Throughput
```
Throughput = Requisições_sucesso / Tempo_total
```

---

## 💡 Boas Práticas

1. **Comece Pequeno**: 10 usuários, depois escale
2. **Monitore Tudo**: Aplicação E infraestrutura
3. **Use Dados Realistas**: Não teste com dados fake
4. **Simule Comportamento Real**: wait_time, pesos, jornadas
5. **Documente Tudo**: Comandos, resultados, observações
6. **Compare Versões**: Teste antes e depois de mudanças
7. **Automatize**: Integre no CI/CD
8. **Respeite Limites**: Não teste serviços sem permissão

---

## 🚫 Erros Comuns

1. ❌ Testar em produção sem planejamento
2. ❌ Não monitorar o alvo do teste
3. ❌ Ignorar wait_time (usuários robôs)
4. ❌ Usar apenas média (ignorar percentis)
5. ❌ Não documentar condições do teste
6. ❌ Comparar testes em ambientes diferentes
7. ❌ Não validar dados de teste
8. ❌ Ignorar erros intermitentes

---

## 📖 Glossário

- **RPS**: Requests Per Second (Requisições por segundo)
- **Latência**: Tempo de ida de requisição
- **Throughput**: Taxa de processamento
- **Percentil (p95)**: 95% abaixo deste valor
- **SLA**: Service Level Agreement
- **Spawn Rate**: Taxa de criação de usuários
- **Ramp-up**: Período de aumento gradual
- **Soak Test**: Teste prolongado
- **Breaking Point**: Ponto de quebra do sistema

---

## 📚 Referências

- [Locust Documentation](https://docs.locust.io)
- [Performance Testing Guidance](https://martinfowler.com/articles/performance-testing.html)
- [Google SRE Book - Chapter on Load Balancing](https://sre.google/sre-book/load-balancing-frontend/)
- [The Art of Application Performance Testing](https://www.oreilly.com/library/view/the-art-of/9781491900536/)

---

Continue praticando e bons testes! 🚀

