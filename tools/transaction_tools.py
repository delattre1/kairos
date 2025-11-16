"""Custom tools for CRUD operations on transactions."""

from claude_agent_sdk import tool
from typing import Any
from database.db_manager import get_db_connection
from database.crud_operations import (
    add_transaction,
    get_transactions,
    update_transaction,
    delete_transaction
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
    """Add transaction to database.

    Args:
        args: Dictionary containing transaction data

    Returns:
        Success or error message
    """
    try:
        conn = get_db_connection()

        # Prepare transaction data
        transaction_data = {
            'type': args.get('type', 'expense'),
            'description': args.get('description', ''),
            'amount': args.get('amount', 0),
            'category': args.get('category'),
            'due_day': args.get('due_day'),
            'frequency': args.get('frequency', 'one-time')
        }

        # Add transaction for the current user (Daniel Delattre by default)
        transaction_id = add_transaction(conn, transaction_data)

        # Format success message
        amount_str = f"R$ {transaction_data['amount']:.2f}"
        frequency_str = {
            'one-time': 'única vez',
            'monthly': 'mensal',
            'yearly': 'anual'
        }.get(transaction_data['frequency'], transaction_data['frequency'])

        result_text = f"✅ Transação adicionada com sucesso!\n"
        result_text += f"ID: {transaction_id}\n"
        result_text += f"Tipo: {transaction_data['type']}\n"
        result_text += f"Descrição: {transaction_data['description']}\n"
        result_text += f"Valor: {amount_str}\n"
        result_text += f"Frequência: {frequency_str}\n"

        if transaction_data['due_day']:
            result_text += f"Vencimento: dia {transaction_data['due_day']}\n"

        if transaction_data['category']:
            result_text += f"Categoria: {transaction_data['category']}"

        return {"content": [{"type": "text", "text": result_text}]}

    except Exception as e:
        error_msg = f"❌ Erro ao adicionar transação: {str(e)}"
        return {
            "content": [{"type": "text", "text": error_msg}],
            "is_error": True
        }


@tool(
    "list_financial_transactions",
    "List transactions with optional filters",
    {"category": str, "type": str, "limit": int}
)
async def list_transactions_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Retrieve and format transactions.

    Args:
        args: Dictionary containing filter options

    Returns:
        Formatted list of transactions
    """
    try:
        conn = get_db_connection()

        # Prepare filters
        filters = {}
        if args.get('category'):
            filters['category'] = args['category']
        if args.get('type'):
            filters['type'] = args['type']
        if args.get('limit'):
            filters['limit'] = args['limit']

        # Get transactions for the current user (Daniel Delattre by default)
        transactions = get_transactions(conn, filters)

        if not transactions:
            return {
                "content": [{"type": "text", "text": "Nenhuma transação encontrada."}]
            }

        # Format output
        result_text = f"📋 Lista de Transações ({len(transactions)} encontradas):\n\n"

        for t in transactions:
            type_icon = "💰" if t['type'] == 'income' else "💸"
            amount_str = f"R$ {t['amount']:.2f}"
            frequency_str = {
                'one-time': 'única vez',
                'monthly': 'mensal',
                'yearly': 'anual'
            }.get(t['frequency'], t['frequency'])

            result_text += f"{type_icon} ID {t['id']}: {t['description']}\n"
            result_text += f"   Valor: {amount_str} ({frequency_str})\n"

            if t['category_name']:
                result_text += f"   Categoria: {t['category_name']}\n"

            if t['due_day']:
                result_text += f"   Vencimento: dia {t['due_day']}\n"

            result_text += "\n"

        return {"content": [{"type": "text", "text": result_text}]}

    except Exception as e:
        error_msg = f"❌ Erro ao listar transações: {str(e)}"
        return {
            "content": [{"type": "text", "text": error_msg}],
            "is_error": True
        }


@tool(
    "update_financial_transaction",
    "Update an existing transaction",
    {"transaction_id": int, "field": str, "value": str}
)
async def update_transaction_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Update transaction in database.

    Args:
        args: Dictionary containing transaction_id, field, and value

    Returns:
        Success or error message
    """
    try:
        conn = get_db_connection()

        transaction_id = args.get('transaction_id')
        field = args.get('field')
        value = args.get('value')

        if not transaction_id or not field or value is None:
            raise ValueError("transaction_id, field, and value are required")

        # Prepare updates
        updates = {field: value}

        # Update transaction for the current user (Daniel Delattre by default)
        success = update_transaction(conn, transaction_id, updates)

        if success:
            result_text = f"✅ Transação {transaction_id} atualizada com sucesso!\n"
            result_text += f"Campo '{field}' alterado para '{value}'"
            return {"content": [{"type": "text", "text": result_text}]}
        else:
            error_msg = f"❌ Transação {transaction_id} não encontrada"
            return {
                "content": [{"type": "text", "text": error_msg}],
                "is_error": True
            }

    except Exception as e:
        error_msg = f"❌ Erro ao atualizar transação: {str(e)}"
        return {
            "content": [{"type": "text", "text": error_msg}],
            "is_error": True
        }


@tool(
    "delete_financial_transaction",
    "Delete a transaction by ID",
    {"transaction_id": int}
)
async def delete_transaction_tool(args: dict[str, Any]) -> dict[str, Any]:
    """Remove transaction from database.

    Args:
        args: Dictionary containing transaction_id

    Returns:
        Success or error message
    """
    try:
        conn = get_db_connection()

        transaction_id = args.get('transaction_id')

        if not transaction_id:
            raise ValueError("transaction_id is required")

        # Delete transaction for the current user (Daniel Delattre by default)
        success = delete_transaction(conn, transaction_id)

        if success:
            result_text = f"✅ Transação {transaction_id} excluída com sucesso!"
            return {"content": [{"type": "text", "text": result_text}]}
        else:
            error_msg = f"❌ Transação {transaction_id} não encontrada"
            return {
                "content": [{"type": "text", "text": error_msg}],
                "is_error": True
            }

    except Exception as e:
        error_msg = f"❌ Erro ao excluir transação: {str(e)}"
        return {
            "content": [{"type": "text", "text": error_msg}],
            "is_error": True
        }
