# 🚀 Guia Rápido - Primeiros Passos

## Instalação Rápida

```bash
# 1. Criar ambiente virtual
python3 -m venv venv

# 2. Ativar ambiente
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# 3. Instalar dependências
pip install -r requirements.txt
```

## Seu Primeiro Teste (2 minutos)

```bash
# Executar o exemplo básico
locust -f exemplo_basico.py --host https://jsonplaceholder.typicode.com
```

Abra seu navegador em: **http://localhost:8089**

Configure:
- **Number of users**: 10
- **Spawn rate**: 2
- Clique em **Start swarming**

Pronto! Seu primeiro teste está rodando! 🎉

## Roteiro de Aprendizagem

### 📘 Nível 1 - Iniciante
1. Leia o `README.md` completo
2. Execute `exemplo_basico.py`
3. Observe o dashboard web
4. Experimente mudar número de usuários

### 📗 Nível 2 - Intermediário
1. Execute `exemplo_intermediario.py`
2. Entenda o conceito de pesos (@task weights)
3. Observe a distribuição de requisições
4. Modifique os pesos e veja o impacto

### 📕 Nível 3 - Avançado
1. Execute `exemplo_avancado.py`
2. Entenda on_start() e on_stop()
3. Veja como fazer POST, PUT, DELETE
4. Implemente seu próprio teste de API

### 📙 Nível 4 - Especialista
1. Execute `exemplo_ecommerce.py`
2. Entenda múltiplas classes de usuários
3. Analise jornadas sequenciais
4. Crie cenários realistas para seu projeto

## Comandos Úteis

```bash
# Modo interface web
locust -f <arquivo>.py --host <url>

# Modo headless (sem interface)
locust -f <arquivo>.py --headless --users 50 --spawn-rate 5 --run-time 2m --host <url>

# Gerar relatório HTML
locust -f <arquivo>.py --headless --users 100 --run-time 3m --html relatorio.html --host <url>

# Salvar resultados em CSV
locust -f <arquivo>.py --headless --users 100 --run-time 3m --csv resultados --host <url>

# Ajuda
locust --help
```

## Checklist de Aprendizagem

- [ ] Instalei o Locust e dependências
- [ ] Executei meu primeiro teste (exemplo_basico.py)
- [ ] Entendi o que é RPS, Response Time e Failures
- [ ] Executei teste com diferentes números de usuários
- [ ] Compreendi o conceito de wait_time
- [ ] Entendi pesos de tarefas (task weights)
- [ ] Fiz um teste com operações CRUD
- [ ] Criei meu próprio teste customizado
- [ ] Testei uma API real (local)
- [ ] Analisei e interpretei os resultados

## Próximos Passos

1. **Teste sua própria API**:
   - Crie uma API local simples
   - Adapte os exemplos para sua API
   - Execute testes de carga

2. **Aprenda Análise de Performance**:
   - O que é um tempo de resposta aceitável?
   - Como identificar gargalos?
   - Quando escalar a infraestrutura?

3. **Integre com CI/CD**:
   - Automatize testes de performance
   - Defina thresholds (limites aceitáveis)
   - Falhe builds se performance degradar

## Dúvidas Frequentes

**P: Quantos usuários devo simular?**
R: Comece com poucos (10-50) e aumente gradualmente. Depende do seu objetivo e infraestrutura.

**P: Qual wait_time usar?**
R: Depende do comportamento real. APIs: 1-3s. Usuários navegando: 3-10s.

**P: Posso testar qualquer site?**
R: Apenas sites/APIs que você tem permissão! Testes sem autorização podem ser ilegais.

**P: Meu teste está lento/travando**
R: Pode ser limite da sua máquina. Considere usar múltiplas máquinas (modo distribuído).

**P: Como sei se meu sistema passou no teste?**
R: Define SLAs primeiro (ex: 95% requests < 500ms, 0% errors). Compare com resultados.

## Recursos Extras

- 📖 [Documentação Oficial Locust](https://docs.locust.io)
- 🎥 [Vídeos sobre Performance Testing](https://www.youtube.com/results?search_query=locust+load+testing)
- 📚 [Livro: "The Art of Load Testing"](https://www.manning.com)

Boa sorte com seus testes! 🚀

