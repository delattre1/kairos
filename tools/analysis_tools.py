"""Custom tools for financial analysis."""

from claude_agent_sdk import tool
from typing import Any
from database.db_manager import get_db_connection
from database.crud_operations import (
    get_financial_summary,
    get_spending_by_category
)


@tool(
    "get_budget_summary",
    "Get current budget summary with income, expenses, and balance",
    {}
)
async def get_budget_summary_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Calculate and return financial summary.

    Args:
        args: Empty dictionary (no arguments needed)

    Returns:
        Formatted budget summary
    """
    try:
        conn = get_db_connection()

        # Get financial summary for the current user (Daniel Delattre by default)
        summary = get_financial_summary(conn)

        # Format output
        result_text = "💰 Resumo Financeiro:\n\n"

        result_text += f"📥 RECEITAS:\n"
        result_text += f"   Mensal: R$ {summary['monthly_income']:.2f}\n"
        result_text += f"   Única vez: R$ {summary['onetime_income']:.2f}\n"
        result_text += f"   Total: R$ {summary['total_income']:.2f}\n\n"

        result_text += f"📤 DESPESAS:\n"
        result_text += f"   Mensal: R$ {summary['monthly_expenses']:.2f}\n"
        result_text += f"   Única vez: R$ {summary['onetime_expenses']:.2f}\n"
        result_text += f"   Total: R$ {summary['total_expenses']:.2f}\n\n"

        balance = summary['balance']
        balance_icon = "✅" if balance >= 0 else "⚠️"

        result_text += f"{balance_icon} SALDO: R$ {balance:.2f}"

        if balance < 0:
            result_text += "\n\n⚠️ Atenção: Suas despesas estão maiores que suas receitas!"

        return {"content": [{"type": "text", "text": result_text}]}

    except Exception as e:
        error_msg = f"❌ Erro ao calcular resumo financeiro: {str(e)}"
        return {
            "content": [{"type": "text", "text": error_msg}],
            "is_error": True
        }


@tool(
    "get_spending_analysis",
    "Analyze spending by category",
    {}
)
async def get_spending_analysis_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Analyze and return spending patterns.

    Args:
        args: Empty dictionary (no arguments needed)

    Returns:
        Formatted spending analysis by category
    """
    try:
        conn = get_db_connection()

        # Get spending analysis for the current user (Daniel Delattre by default)
        spending = get_spending_by_category(conn)

        if not spending:
            return {
                "content": [{"type": "text", "text": "Nenhuma despesa registrada ainda."}]
            }

        # Calculate total for percentages
        total_spending = sum(item['total_amount'] for item in spending)

        # Format output
        result_text = f"📊 Análise de Gastos por Categoria:\n\n"
        result_text += f"Total de Despesas: R$ {total_spending:.2f}\n\n"

        for i, item in enumerate(spending, 1):
            percentage = (item['total_amount'] / total_spending * 100) if total_spending > 0 else 0
            result_text += f"{i}. {item['category_name']}: R$ {item['total_amount']:.2f} ({percentage:.1f}%)\n"

        # Highlight the highest spending category
        if spending:
            highest = spending[0]
            result_text += f"\n💡 Categoria com maior gasto: {highest['category_name']} (R$ {highest['total_amount']:.2f})"

        return {"content": [{"type": "text", "text": result_text}]}

    except Exception as e:
        error_msg = f"❌ Erro ao analisar gastos: {str(e)}"
        return {
            "content": [{"type": "text", "text": error_msg}],
            "is_error": True
        }
