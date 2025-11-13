# Teste de Carga com Locust
## Material Acadêmico - Introdução a Testes de Performance

### 📚 Sobre este Projeto

Este projeto contém exemplos práticos de testes de carga utilizando **Locust**, uma ferramenta open-source para testes de carga e performance escrita em Python.

### 🎯 Objetivos de Aprendizagem

- Entender conceitos de teste de carga
- Aprender a criar scripts de teste com Locust
- Simular múltiplos usuários concorrentes
- Analisar métricas de performance
- Identificar gargalos em aplicações web

### 📋 Pré-requisitos

- Python 3.7 ou superior
- Conhecimentos básicos de Python
- Compreensão de HTTP e APIs REST

### 🚀 Instalação

1. Clone ou baixe este repositório
2. Crie um ambiente virtual (recomendado):
```bash
python3 -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

3. Instale as dependências:
```bash
pip install -r requirements.txt
```

### 📖 Exemplos Incluídos

#### 1. **exemplo_basico.py**
- ✅ Conceitos fundamentais do Locust
- ✅ Estrutura básica de um teste
- ✅ Requisições HTTP simples
- **Ideal para**: Primeira experiência com Locust

#### 2. **exemplo_intermediario.py**
- ✅ Múltiplos endpoints
- ✅ Pesos de tarefas (task weights)
- ✅ Simulação de comportamento real
- **Ideal para**: Entender distribuição de carga

#### 3. **exemplo_avancado.py**
- ✅ Autenticação
- ✅ Correlação de dados entre requisições
- ✅ Eventos de ciclo de vida
- ✅ Métodos HTTP diversos (POST, PUT, DELETE)
- **Ideal para**: Testes de APIs completas

#### 4. **exemplo_ecommerce.py**
- ✅ Cenário realista de e-commerce
- ✅ Fluxo de usuário completo
- ✅ Sequência de tarefas
- **Ideal para**: Entender jornadas de usuário

### 🎮 Como Executar

#### Modo Interface Web (Recomendado para Iniciantes)

```bash
# Exemplo básico
locust -f exemplo_basico.py

# Exemplo específico
locust -f exemplo_intermediario.py
```

Depois acesse: **http://localhost:8089**

Na interface web você poderá:
- Definir número de usuários
- Definir taxa de spawn (usuários por segundo)
- Especificar a URL do host alvo
- Visualizar gráficos em tempo real

#### Modo Headless (Linha de Comando)

```bash
# Executar sem interface web
locust -f exemplo_basico.py --headless \
  --users 10 \
  --spawn-rate 2 \
  --run-time 1m \
  --host https://jsonplaceholder.typicode.com
```

Parâmetros:
- `--users`: Número total de usuários simulados
- `--spawn-rate`: Quantos usuários criar por segundo
- `--run-time`: Duração do teste (ex: 1m, 30s, 1h)
- `--host`: URL base da aplicação a testar

### 📊 Entendendo os Resultados

#### Métricas Principais:

1. **RPS (Requests Per Second)**: Requisições por segundo que o servidor consegue processar
2. **Response Time**: Tempo que o servidor leva para responder
   - **Median**: Valor do meio (50% das requisições)
   - **95th percentile**: 95% das requisições foram mais rápidas que este valor
3. **Failures**: Requisições que falharam
4. **Users**: Número de usuários simultâneos

#### Interpretando os Dados:

- ✅ **Bom**: Tempo de resposta consistente, poucos erros
- ⚠️ **Atenção**: Tempo de resposta aumentando, alguns erros ocasionais
- ❌ **Problema**: Muitos erros, timeouts, tempos de resposta altos

### 🧪 APIs Públicas para Teste

Os exemplos usam APIs públicas para facilitar o aprendizado:

1. **JSONPlaceholder**: https://jsonplaceholder.typicode.com
   - API fake para testes
   - Não requer autenticação
   
2. **HTTPBin**: https://httpbin.org
   - Serviço de teste HTTP
   - Útil para testar diferentes métodos

⚠️ **IMPORTANTE**: Sempre respeite as políticas de uso das APIs. Não faça testes agressivos em serviços públicos sem permissão!

### 📝 Boas Práticas

1. **Comece pequeno**: Teste com poucos usuários primeiro
2. **Incremente gradualmente**: Aumente a carga progressivamente
3. **Monitore o alvo**: Observe CPU, memória, banco de dados
4. **Use wait_time**: Simule comportamento humano realista
5. **Documente resultados**: Mantenha registro dos testes

### 🔧 Configuração Avançada

#### Arquivo locust.conf (opcional)

Crie um arquivo `locust.conf` para configurações padrão:

```conf
locustfile = exemplo_basico.py
host = https://jsonplaceholder.typicode.com
users = 10
spawn-rate = 2
run-time = 1m
```

Execute simplesmente com:
```bash
locust
```

### 📚 Recursos Adicionais

- **Documentação Oficial**: https://docs.locust.io
- **Conceitos de Performance Testing**: https://martinfowler.com/articles/performance-testing.html
- **HTTP Status Codes**: https://httpstatuses.com

### 🤝 Exercícios Propostos

1. Modifique os exemplos para testar uma API local própria
2. Crie um teste que simule falhas (50x errors)
3. Compare performance com diferentes números de usuários
4. Adicione validação de resposta nos testes
5. Crie relatórios customizados usando eventos do Locust

### 💡 Dicas para Alunos

- Leia os comentários no código com atenção
- Execute cada exemplo e observe o comportamento
- Experimente alterar parâmetros (wait_time, weight)
- Use o modo web para visualização interativa
- Questione: "O que acontece se eu mudar X?"

### ⚖️ Considerações Éticas

Testes de carga devem ser realizados:
- ✅ Em ambientes de teste/desenvolvimento próprios
- ✅ Com autorização explícita
- ✅ Respeitando limites de APIs públicas
- ❌ NUNCA em produção sem planejamento
- ❌ NUNCA como ataque (DDoS)

### 📞 Suporte

Para dúvidas sobre este material acadêmico, consulte:
- Documentação dos exemplos
- Professor/Instrutor responsável
- Documentação oficial do Locust

---

**Desenvolvido para fins educacionais** 🎓

