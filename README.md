# Kairos Finance - Assistente Financeiro Pessoal

Um assistente de gerenciamento financeiro baseado em terminal, desenvolvido com Claude Agent SDK e Python. Ajuda você a rastrear receitas, despesas e contas em português brasileiro.

## Recursos

### 💰 Gerenciamento de Transações
- **Adicionar receitas e despesas**: Parse de linguagem natural em português
- **Operações CRUD**: Criar, ler, atualizar e deletar transações
- **Categorização**: Organização automática por categorias
- **Transações recorrentes**: Suporte para despesas mensais, anuais ou únicas
- **Datas de vencimento**: Rastreamento de quando as contas vencem

### 📊 Análise Financeira
- **Resumo do orçamento**: Visualização de receitas totais, despesas e saldo
- **Análise por categoria**: Identificação dos maiores gastos
- **Relatórios detalhados**: Informações completas sobre sua saúde financeira

### 💬 Interface REPL Interativa
- **Continuidade de sessão**: Lembra de todas as conversas anteriores
- **Terminal rico**: Interface colorida e formatada com Rich
- **Rastreamento de custos**: Monitoramento de uso da API
- **Comunicação em português**: Interface totalmente em PT-BR

## Instalação

### Pré-requisitos
- Python 3.11 ou superior
- uv (gerenciador de pacotes Python) ou pip

### Passos de Instalação

```bash
# Clone o repositório (se aplicável)
cd kairos-finance

# Instale as dependências com uv
uv sync

# Alternativa: Instale com pip
pip install -r requirements.txt
```

## Uso

### Iniciar o Assistente Financeiro

```bash
uv run python financial_agent.py
```

### Exemplos de Interações

**Adicionar Receita:**
```
Você: Meu salario e R$2000
🤖 Assistente: Vou adicionar sua receita mensal.
✅ Transação adicionada com sucesso!
```

**Adicionar Despesas Recorrentes:**
```
Você: A parcela mensal do meu carro e 1000 reais. vence dia 5 todo mes
🤖 Assistente: Vou registrar a parcela do seu carro.
✅ Adicionado: Parcela do carro - R$ 1000,00, vence todo dia 5.
```

**Adicionar Contas:**
```
Você: Minha conta de luz todos os meses vem 150 reais
🤖 Assistente: Registrando sua conta de luz mensal.

Você: minha conta de agua custa 100
🤖 Assistente: Conta de água adicionada.
```

**Verificar Orçamento:**
```
Você: Qual meu orcamento atual?
🤖 Assistente:
💰 Resumo Financeiro:

📥 RECEITAS:
   Mensal: R$ 2000.00
   Total: R$ 2000.00

📤 DESPESAS:
   Mensal: R$ 1250.00
   Total: R$ 1250.00

✅ SALDO: R$ 750.00
```

**Análise de Gastos:**
```
Você: O que eu mais estou gastando?
🤖 Assistente:
📊 Análise de Gastos por Categoria:

1. Carro: R$ 1000.00 (80.0%)
2. Conta de Luz: R$ 150.00 (12.0%)
3. Conta de Água: R$ 100.00 (8.0%)

💡 Categoria com maior gasto: Carro (R$ 1000.00)
```

## Estrutura do Projeto

```
kairos-finance/
├── financial_agent.py           # Agente principal com interface REPL
├── database/
│   ├── __init__.py
│   ├── db_manager.py           # Gerenciamento de conexão do banco
│   └── crud_operations.py      # Funções CRUD para transações
├── models/
│   ├── __init__.py
│   └── schemas.py              # Modelos de dados e validação
├── tools/
│   ├── __init__.py
│   ├── transaction_tools.py    # Ferramentas customizadas para CRUD
│   └── analysis_tools.py       # Ferramentas para análise financeira
├── prompts/
│   └── FINANCIAL_AGENT_SYSTEM_PROMPT.md
├── data/
│   └── finances.db             # Arquivo de banco SQLite
├── pyproject.toml
└── README.md
```

## Esquema do Banco de Dados

### Tabela Categories
Organiza as transações em categorias.

| Campo      | Tipo      | Descrição                    |
|------------|-----------|------------------------------|
| id         | INTEGER   | Chave primária               |
| name       | TEXT      | Nome da categoria            |
| type       | TEXT      | 'income' ou 'expense'        |
| created_at | TIMESTAMP | Data de criação              |

### Tabela Transactions
Armazena todas as entradas financeiras.

| Campo       | Tipo      | Descrição                         |
|-------------|-----------|-----------------------------------|
| id          | INTEGER   | Chave primária                    |
| type        | TEXT      | 'income' ou 'expense'             |
| description | TEXT      | Descrição da transação            |
| amount      | REAL      | Valor em reais                    |
| category_id | INTEGER   | Referência à categoria            |
| due_day     | INTEGER   | Dia do vencimento (1-31)          |
| frequency   | TEXT      | 'one-time', 'monthly', 'yearly'   |
| created_at  | TIMESTAMP | Data de criação                   |
| updated_at  | TIMESTAMP | Data da última atualização        |

## Ferramentas Customizadas

O assistente utiliza seis ferramentas customizadas criadas com o decorador `@tool`:

1. **add_financial_transaction**: Adiciona receitas ou despesas
2. **list_financial_transactions**: Lista transações com filtros opcionais
3. **update_financial_transaction**: Atualiza transações existentes
4. **delete_financial_transaction**: Exclui transações
5. **get_budget_summary**: Calcula resumo do orçamento
6. **get_spending_analysis**: Analisa gastos por categoria

## Implementação Técnica

### Servidor MCP

```python
financial_mcp_server = create_sdk_mcp_server(
    name="financial",
    version="1.0.0",
    tools=[
        add_transaction_tool,
        list_transactions_tool,
        update_transaction_tool,
        delete_transaction_tool,
        get_budget_summary_tool,
        get_spending_analysis_tool
    ]
)
```

### Recursos do ClaudeSDKClient

- **Continuidade de Sessão**: Usa retomada de sessão para manter contexto
- **Prompt de sistema customizado**: Especializado para tarefas financeiras
- **Integração de ferramentas**: Acesso perfeito a funções customizadas
- **Gerenciamento de estado**: Captura e reutiliza session_id para histórico
- **Tratamento de erros**: Tratamento gracioso de erros de cálculo e conversão

## Comandos de Saída

Para sair do assistente:
- Digite `sair`
- Digite `quit`
- Digite `exit`
- Digite `q`
- Pressione `Ctrl+C`

## Tratamento de Erros

O assistente lida com várias condições de erro:
- Valores de transação inválidos
- Datas de vencimento inválidas
- Erros de conexão de banco de dados
- Categorias ausentes (cria automaticamente)
- Entradas malformadas

Todos os erros são exibidos com mensagens úteis em português.

## Dependências

- `claude-agent-sdk`: SDK do Agente Claude
- `rich`: Saída de terminal bonita e formatação
- `fastapi`: Framework web (opcional, para endpoints futuros)
- `uvicorn`: Servidor ASGI (opcional)
- `sqlite3`: Banco de dados (built-in do Python)

## Melhorias Futuras

### Endpoints FastAPI (Opcional)
- GET /transactions - Listar todas as transações
- POST /transactions - Adicionar nova transação
- PUT /transactions/{id} - Atualizar transação
- DELETE /transactions/{id} - Deletar transação
- GET /summary - Obter resumo financeiro

### Recursos Avançados
- Exportar para CSV/Excel
- Alertas de orçamento quando despesas excedem receitas
- Lembretes de transações recorrentes
- Visualização de dados (gráficos)
- Suporte multi-moeda
- Personalização de categorias

### Análise de Dados
- Tendências de gastos ao longo do tempo
- Previsões baseadas em dados históricos
- Recomendações de orçamento

## Licença

Este projeto é de código aberto e está disponível sob a licença MIT.

## Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou enviar pull requests.

---

**Desenvolvido com Claude Agent SDK** 🤖
