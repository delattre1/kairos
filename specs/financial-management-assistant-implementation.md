# Financial Management Assistant Implementation Plan

## Problem Statement

Transform the existing `custom_3_calc_agent` calculator project into a comprehensive financial management assistant that helps users track income, expenses, and bills in Portuguese. The system needs to:

1. Store financial commitments (income, bills, expenses) in a SQLite database
2. Provide CRUD operations for financial data
3. Use a terminal-based chat interface powered by Claude SDK
4. Parse natural language inputs in Portuguese to extract financial information
5. Provide financial insights (budget analysis, spending patterns, upcoming bills)

## Technical Stack

- **Language**: Python 3.11+
- **AI Framework**: Claude Agent SDK
- **Database**: SQLite3
- **API Framework**: FastAPI (optional, for future endpoints)
- **Terminal UI**: Rich (for beautiful terminal output)
- **Dependencies**: claude-agent-sdk, rich, sqlite3 (built-in)

## Architecture Overview

### Database Schema

```sql
-- Categories table for organizing transactions
CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Transactions table for storing all financial entries
CREATE TABLE transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
    description TEXT NOT NULL,
    amount REAL NOT NULL CHECK(amount > 0),
    category_id INTEGER,
    due_day INTEGER CHECK(due_day BETWEEN 1 AND 31),
    frequency TEXT NOT NULL CHECK(frequency IN ('one-time', 'monthly', 'yearly')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

-- Default categories
INSERT INTO categories (name, type) VALUES
    ('Salário', 'income'),
    ('Carro', 'expense'),
    ('Conta de Luz', 'expense'),
    ('Conta de Água', 'expense'),
    ('Alimentação', 'expense'),
    ('Transporte', 'expense'),
    ('Outros', 'expense');
```

### Project Structure

```
kairos-finance/
├── financial_agent.py           # Main agent with REPL interface
├── database/
│   ├── __init__.py
│   ├── db_manager.py           # Database connection and initialization
│   └── crud_operations.py      # CRUD functions for transactions
├── models/
│   ├── __init__.py
│   └── schemas.py              # Data models and validation
├── tools/
│   ├── __init__.py
│   ├── transaction_tools.py    # Custom tools for CRUD operations
│   └── analysis_tools.py       # Custom tools for financial analysis
├── prompts/
│   └── FINANCIAL_AGENT_SYSTEM_PROMPT.md
├── pyproject.toml
├── README.md
└── data/
    └── finances.db             # SQLite database file (created at runtime)
```

## Implementation Steps

### Step 1: Database Layer Setup

**File**: `database/db_manager.py`

Create database initialization and connection management:

```python
import sqlite3
from pathlib import Path
from typing import Optional

class DatabaseManager:
    def __init__(self, db_path: str = "data/finances.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection: Optional[sqlite3.Connection] = None

    def connect(self):
        """Establish database connection"""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        return self.connection

    def initialize_schema(self):
        """Create tables and insert default categories"""
        # Execute schema creation SQL from above

    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
```

**File**: `database/crud_operations.py`

Implement CRUD operations:

```python
def add_transaction(conn, transaction_data: dict) -> int:
    """Add a new transaction to the database"""

def get_transactions(conn, filters: dict = None) -> list:
    """Retrieve transactions with optional filters"""

def update_transaction(conn, transaction_id: int, updates: dict) -> bool:
    """Update an existing transaction"""

def delete_transaction(conn, transaction_id: int) -> bool:
    """Delete a transaction"""

def get_financial_summary(conn) -> dict:
    """Calculate total income, expenses, and budget"""

def get_spending_by_category(conn) -> list:
    """Analyze spending grouped by category"""
```

### Step 2: Data Models

**File**: `models/schemas.py`

Define data structures:

```python
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

@dataclass
class Transaction:
    type: str
    description: str
    amount: float
    category_id: Optional[int]
    due_day: Optional[int]
    frequency: str
    id: Optional[int] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def validate(self):
        """Validate transaction data"""
        assert self.type in ['income', 'expense']
        assert self.amount > 0
        assert self.frequency in ['one-time', 'monthly', 'yearly']
        if self.due_day:
            assert 1 <= self.due_day <= 31
```

### Step 3: Custom Tools Creation

**File**: `tools/transaction_tools.py`

Create custom tools using `@tool` decorator:

```python
from claude_agent_sdk import tool
from typing import Any
from database.crud_operations import (
    add_transaction, get_transactions,
    update_transaction, delete_transaction
)

@tool(
    "add_financial_transaction",
    "Add a new income or expense transaction",
    {
        "type": str,
        "description": str,
        "amount": float,
        "category": str,
        "due_day": int,
        "frequency": str
    }
)
async def add_transaction_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Add transaction to database"""
    try:
        # Extract and validate data
        # Call database CRUD function
        # Return success message
    except Exception as e:
        return {"content": [{"type": "text", "text": f"Error: {str(e)}"}], "is_error": True}

@tool(
    "list_financial_transactions",
    "List transactions with optional filters",
    {"category": str, "type": str, "limit": int}
)
async def list_transactions_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Retrieve and format transactions"""

@tool(
    "update_financial_transaction",
    "Update an existing transaction",
    {"transaction_id": int, "field": str, "value": str}
)
async def update_transaction_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Update transaction in database"""

@tool(
    "delete_financial_transaction",
    "Delete a transaction by ID",
    {"transaction_id": int}
)
async def delete_transaction_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Remove transaction from database"""
```

**File**: `tools/analysis_tools.py`

Create analysis tools:

```python
@tool(
    "get_budget_summary",
    "Get current budget summary with income, expenses, and balance",
    {}
)
async def get_budget_summary_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Calculate and return financial summary"""
    try:
        summary = get_financial_summary(db_connection)
        total_income = summary['total_income']
        total_expenses = summary['total_expenses']
        balance = total_income - total_expenses

        result = f"""
        💰 Resumo Financeiro:
        - Receita Total: R$ {total_income:.2f}
        - Despesas Totais: R$ {total_expenses:.2f}
        - Saldo: R$ {balance:.2f}
        """
        return {"content": [{"type": "text", "text": result}]}
    except Exception as e:
        return {"content": [{"type": "text", "text": f"Error: {str(e)}"}], "is_error": True}

@tool(
    "get_spending_analysis",
    "Analyze spending by category",
    {}
)
async def get_spending_analysis_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Analyze and return spending patterns"""
```

### Step 4: Agent System Prompt

**File**: `prompts/FINANCIAL_AGENT_SYSTEM_PROMPT.md`

```markdown
# Financial Management Assistant

## Purpose

You are a personal financial management assistant for Brazilian Portuguese speakers. You help users track their income, expenses, bills, and provide financial insights.

## Capabilities

1. **Add Transactions**: Parse natural language input to add income or expenses
   - Extract amount, description, category, due date, and frequency
   - Examples: "A parcela mensal do meu carro e 1000 reais vence dia 5 todo mes"

2. **List Transactions**: Show all or filtered transactions

3. **Update Transactions**: Modify existing entries

4. **Delete Transactions**: Remove transactions

5. **Financial Analysis**:
   - Calculate current budget (income - expenses)
   - Show spending by category
   - Identify highest expenses

## Instructions

- Always communicate in Portuguese (BR)
- Parse natural language inputs to extract financial data
- For recurring expenses, set frequency to 'monthly' or 'yearly'
- For one-time transactions, set frequency to 'one-time'
- When showing amounts, always use "R$" currency format
- Be friendly, helpful, and provide clear financial insights
- Remember conversation context using session continuity

## Example Interactions

User: "A parcela mensal do meu carro e 1000 reais. vence dia 5 todo mes"
Assistant: Vou adicionar essa despesa mensal do carro.
[Uses add_financial_transaction tool]
Adicionei: Parcela do carro - R$ 1000,00, vence todo dia 5.

User: "Qual meu orcamento atual?"
Assistant: Vou verificar seu orçamento.
[Uses get_budget_summary tool]
Shows income, expenses, and balance.

User: "O que eu mais estou gastando?"
Assistant: Vou analisar seus gastos por categoria.
[Uses get_spending_analysis tool]
Shows spending breakdown by category.
```

### Step 5: Main Agent Implementation

**File**: `financial_agent.py`

Create the main REPL interface similar to calc_agent.py:

```python
#!/usr/bin/env python3
"""
Financial Management Assistant
A terminal-based financial tracking agent with CRUD operations and analysis.
"""

import asyncio
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from claude_agent_sdk import (
    tool, create_sdk_mcp_server, ClaudeSDKClient,
    ClaudeAgentOptions, AssistantMessage, TextBlock, ResultMessage
)
from database.db_manager import DatabaseManager
from tools.transaction_tools import (
    add_transaction_tool, list_transactions_tool,
    update_transaction_tool, delete_transaction_tool
)
from tools.analysis_tools import (
    get_budget_summary_tool, get_spending_analysis_tool
)

console = Console()

def load_system_prompt() -> str:
    """Load system prompt from markdown file"""
    prompt_file = Path(__file__).parent / "prompts" / "FINANCIAL_AGENT_SYSTEM_PROMPT.md"
    with open(prompt_file, "r") as file:
        return file.read().strip()

async def run_financial_repl():
    """Run the financial assistant in REPL mode with session continuity"""

    # Initialize database
    db_manager = DatabaseManager()
    db_manager.connect()
    db_manager.initialize_schema()

    # Create MCP server with custom tools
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

    # Load system prompt
    system_prompt = load_system_prompt()

    # Display startup banner
    console.print(Panel.fit(
        "💰 Assistente Financeiro - Kairos Finance",
        border_style="green",
        subtitle="Digite 'sair' para encerrar"
    ))
    console.print()

    # Session tracking
    current_session_id = None
    total_cost = 0.0

    # Main REPL loop
    while True:
        try:
            user_input = Prompt.ask("[bold green]Você[/bold green]").strip()

            if user_input.lower() in ["sair", "quit", "exit", "q"]:
                if total_cost > 0:
                    console.print(f"[yellow]💰 Custo total da sessão: ${total_cost:.6f}[/yellow]")
                console.print(Panel.fit("👋 Até logo!", border_style="green"))
                break

            if not user_input:
                continue

            # Create agent options with session continuity
            agent_options = ClaudeAgentOptions(
                mcp_servers={"financial": financial_mcp_server},
                allowed_tools=[
                    "mcp__financial__add_financial_transaction",
                    "mcp__financial__list_financial_transactions",
                    "mcp__financial__update_financial_transaction",
                    "mcp__financial__delete_financial_transaction",
                    "mcp__financial__get_budget_summary",
                    "mcp__financial__get_spending_analysis"
                ],
                system_prompt=system_prompt,
                model="claude-sonnet-4-20250514",
                resume=current_session_id
            )

            # Create message generator
            async def create_message_generator():
                yield {
                    "type": "user",
                    "message": {"role": "user", "content": user_input}
                }

            # Query the agent
            async with ClaudeSDKClient(options=agent_options) as client:
                await client.query(create_message_generator())

                async for message in client.receive_response():
                    if isinstance(message, AssistantMessage):
                        for content in message.content:
                            if isinstance(content, TextBlock):
                                console.print(Panel(
                                    content.text,
                                    title="Assistente",
                                    border_style="cyan"
                                ))

                    elif isinstance(message, ResultMessage):
                        if message.session_id:
                            current_session_id = message.session_id
                        if message.total_cost_usd:
                            total_cost += message.total_cost_usd

                console.print()

        except KeyboardInterrupt:
            console.print("\n[yellow]⚠️  Interrompido[/yellow]")
            break
        except Exception as e:
            console.print(f"[red]❌ Erro: {str(e)}[/red]")
            console.print()

    # Cleanup
    db_manager.close()

async def main():
    """Main entry point"""
    await run_financial_repl()

if __name__ == "__main__":
    asyncio.run(main())
```

### Step 6: Update Dependencies

**File**: `pyproject.toml`

```toml
[project]
name = "kairos-finance"
version = "1.0.0"
description = "Personal financial management assistant with Claude SDK"
readme = "README.md"
requires-python = ">=3.11"
dependencies = [
    "claude-agent-sdk",
    "rich>=13.0.0",
    "fastapi>=0.104.0",  # Optional, for future API endpoints
    "uvicorn>=0.24.0",   # Optional, for FastAPI server
]

[tool.uv]
dev-dependencies = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0"
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

### Step 7: Documentation

**File**: `README.md`

Create comprehensive documentation explaining:
- Project overview and features
- Installation instructions
- Usage examples in Portuguese
- Database schema
- Custom tools documentation
- Architecture overview

## Implementation Order

1. **Phase 1: Database Layer** (database/db_manager.py, database/crud_operations.py, models/schemas.py)
2. **Phase 2: Custom Tools** (tools/transaction_tools.py, tools/analysis_tools.py)
3. **Phase 3: System Prompt** (prompts/FINANCIAL_AGENT_SYSTEM_PROMPT.md)
4. **Phase 4: Main Agent** (financial_agent.py)
5. **Phase 5: Configuration** (pyproject.toml, README.md)
6. **Phase 6: Testing** (Create test transactions, verify CRUD operations, test analysis)

## Validation Command

```bash
# Install dependencies
uv sync

# Run the financial assistant
uv run python financial_agent.py

# Test with example interactions in Portuguese:
# 1. Add income: "Meu salario e R$2000"
# 2. Add car payment: "A parcela mensal do meu carro e 1000 reais. vence dia 5 todo mes"
# 3. Add utilities: "Minha conta de luz todos os meses vem 150 reais"
# 4. Add water bill: "minha conta de agua custa 100"
# 5. Check budget: "Qual meu orcamento atual?"
# 6. Analyze spending: "O que eu mais estou gastando?"
```

## Edge Cases and Error Handling

1. **Invalid amounts**: Validate that amounts are positive numbers
2. **Invalid dates**: Ensure due_day is between 1-31
3. **Database errors**: Handle connection failures gracefully
4. **Missing categories**: Create categories on-the-fly if not exists
5. **Natural language parsing**: Handle various Portuguese input formats
6. **Empty database**: Show helpful message when no transactions exist
7. **Concurrent access**: Use proper SQLite locking mechanisms

## Testing Strategy

1. **Unit Tests**:
   - Test CRUD operations independently
   - Test data validation in schemas
   - Test tool parameter parsing

2. **Integration Tests**:
   - Test full workflow: add → list → update → delete
   - Test analysis tools with sample data
   - Test session continuity

3. **Manual Testing**:
   - Test with real Portuguese inputs
   - Verify database persistence
   - Test edge cases (invalid inputs, etc.)

## Success Criteria

- ✅ User can add income and expenses via natural language Portuguese input
- ✅ All CRUD operations work correctly
- ✅ Database persists data between sessions
- ✅ Budget summary shows accurate calculations
- ✅ Spending analysis groups by category correctly
- ✅ Agent maintains conversation context using session continuity
- ✅ Terminal interface is user-friendly with Rich formatting
- ✅ Error handling provides clear feedback in Portuguese

## Relevant Files

The following files from the existing codebase should be used as reference:

1. **custom_3_calc_agent/calc_agent.py** - Reference for:
   - REPL structure and session continuity pattern
   - Tool creation with @tool decorator
   - ClaudeSDKClient usage
   - Rich console formatting
   - Error handling patterns

2. **custom_3_calc_agent/prompts/CALC_AGENT_SYSTEM_PROMPT.md** - Reference for:
   - System prompt structure
   - Instructions format
   - Example interactions

3. **custom_3_calc_agent/pyproject.toml** - Reference for:
   - Dependency configuration
   - Project metadata structure

4. **custom_3_calc_agent/README.md** - Reference for:
   - Documentation style
   - Usage examples format
   - Feature descriptions

## Future Enhancements

1. **FastAPI Endpoints** (Optional):
   - GET /transactions - List all transactions
   - POST /transactions - Add new transaction
   - PUT /transactions/{id} - Update transaction
   - DELETE /transactions/{id} - Delete transaction
   - GET /summary - Get financial summary

2. **Advanced Features**:
   - Export to CSV/Excel
   - Budget alerts when expenses exceed income
   - Recurring transaction reminders
   - Data visualization (charts)
   - Multi-currency support
   - Category customization

3. **Data Analysis**:
   - Spending trends over time
   - Predictions based on historical data
   - Budget recommendations

## Notes

- The agent should gracefully handle Brazilian Portuguese variations
- Database file (finances.db) will be created in the data/ directory
- Session continuity ensures the agent remembers previous interactions
- All monetary values should be displayed with 2 decimal places
- Categories can be expanded beyond the default set
