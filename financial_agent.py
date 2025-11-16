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
    create_sdk_mcp_server,
    ClaudeSDKClient,
    ClaudeAgentOptions,
    AssistantMessage,
    TextBlock,
    ToolUseBlock,
    ResultMessage,
)
from database.db_manager import DatabaseManager, set_db_manager, set_current_user_id
from database.crud_operations import get_user_by_id
from tools.transaction_tools import (
    add_transaction_tool,
    list_transactions_tool,
    update_transaction_tool,
    delete_transaction_tool,
)
from tools.analysis_tools import (
    get_budget_summary_tool,
    get_spending_analysis_tool,
)

console = Console()

# Financial assistant display name
ASSISTANT_NAME = "Assistente Financeiro"


def load_system_prompt() -> str:
    """Load system prompt from markdown file.

    Returns:
        System prompt content
    """
    prompt_file = Path(__file__).parent / "prompts" / "FINANCIAL_AGENT_SYSTEM_PROMPT.md"
    with open(prompt_file, "r") as file:
        return file.read().strip()


async def run_financial_repl():
    """Run the financial assistant in REPL mode with session continuity."""

    # Initialize database
    db_manager = DatabaseManager()
    db_manager.connect()
    db_manager.initialize_schema()
    set_db_manager(db_manager)  # Set global instance for tools

    # Initialize user context for Daniel Delattre (user 1)
    current_user_id = 1
    current_user = get_user_by_id(db_manager.connection, current_user_id)

    if not current_user:
        console.print(f"[red]❌ Erro: Usuário com ID {current_user_id} não encontrado[/red]")
        return

    # Set the global current user ID for all tools to use
    set_current_user_id(current_user_id)

    console.print(f"[green]👤 Usuário ativo: {current_user['name']} (ID: {current_user['id']})[/green]")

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
            get_spending_analysis_tool,
        ],
    )

    # Load system prompt and add user context
    base_system_prompt = load_system_prompt()
    system_prompt = f"""
{base_system_prompt}

## Contexto do Usuário

Você está atualmente trabalhando para: **{current_user['name']}** (ID: {current_user['id']})

Todas as operações financeiras (transações, análises, relatórios) devem ser realizadas para este usuário específico. O sistema automaticamente filtra os dados para garantir que você só tenha acesso às informações financeiras deste usuário.

Data de criação da conta: {current_user['created_at']}
"""

    # Display startup banner
    console.print(
        Panel.fit(
            f"💰 {ASSISTANT_NAME}",
            border_style="green",
            subtitle="Digite 'sair' para encerrar",
        )
    )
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
                    console.print(
                        f"[yellow]💰 Custo total da sessão: ${total_cost:.6f}[/yellow]"
                    )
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
                    "mcp__financial__get_spending_analysis",
                ],
                disallowed_tools=[
                    # Disable all built-in tools - financial agent only needs custom tools
                    "Read",
                    "Write",
                    "Edit",
                    "MultiEdit",
                    "NotebookEdit",
                    "Glob",
                    "Grep",
                    "WebFetch",
                    "WebSearch",
                    "TodoWrite",
                    "Task",
                    "ExitPlanMode",
                    "Bash",
                    "BashOutput",
                    "KillShell",
                ],
                system_prompt=system_prompt,
                model="claude-sonnet-4-20250514",
                resume=current_session_id,
            )

            # Create message generator
            async def create_message_generator():
                yield {
                    "type": "user",
                    "message": {"role": "user", "content": user_input},
                }

            # Query the agent
            async with ClaudeSDKClient(options=agent_options) as client:
                await client.query(create_message_generator())

                response_received = False

                async for message in client.receive_response():
                    if isinstance(message, AssistantMessage):
                        for content in message.content:
                            if isinstance(content, TextBlock):
                                console.print(
                                    Panel(
                                        content.text,
                                        title=ASSISTANT_NAME,
                                        border_style="cyan",
                                    )
                                )
                                response_received = True

                            elif isinstance(content, ToolUseBlock):
                                # Show which tool is being used
                                console.print(
                                    Panel(
                                        f"{content.name}",
                                        title="Ferramenta Utilizada",
                                        border_style="yellow",
                                        style="dim",
                                    )
                                )

                    elif isinstance(message, ResultMessage):
                        # Capture session_id for continuity
                        if message.session_id:
                            current_session_id = message.session_id

                        # Track cost
                        if message.total_cost_usd:
                            total_cost += message.total_cost_usd
                            cost_info = f"💰 Custo da consulta: ${message.total_cost_usd:.6f} | Total da sessão: ${total_cost:.6f}"
                            console.print(f"[dim yellow]{cost_info}[/dim yellow]")

                console.print()

                # Show error if no response received
                if not response_received:
                    console.print(
                        "[bold red]❌ Nenhuma resposta recebida do assistente[/bold red]"
                    )
                    console.print()

        except KeyboardInterrupt:
            console.print("\n[yellow]⚠️  Interrompido[/yellow]")
            break
        except EOFError:
            console.print("\n[yellow]⚠️  EOF detectado - encerrando[/yellow]")
            break
        except Exception as e:
            console.print(f"[red]❌ Erro: {str(e)}[/red]")
            console.print()

    # Cleanup
    db_manager.close()


async def main():
    """Main entry point."""
    await run_financial_repl()


if __name__ == "__main__":
    asyncio.run(main())
