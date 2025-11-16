"""CRUD operations for financial transactions and user management."""

import sqlite3
from typing import Optional
from datetime import datetime


# User Management Functions

def get_user_by_id(conn: sqlite3.Connection, user_id: int) -> Optional[dict]:
    """Get user information by ID.

    Args:
        conn: Database connection
        user_id: User ID to lookup

    Returns:
        User dictionary or None if not found
    """
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email, created_at, updated_at FROM users WHERE id = ?", (user_id,))
    user = cursor.fetchone()

    if user:
        return {
            'id': user[0],
            'name': user[1],
            'email': user[2],
            'created_at': user[3],
            'updated_at': user[4]
        }
    return None


def get_user_by_name(conn: sqlite3.Connection, name: str) -> Optional[dict]:
    """Get user information by name.

    Args:
        conn: Database connection
        name: User name to lookup

    Returns:
        User dictionary or None if not found
    """
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email, created_at, updated_at FROM users WHERE name = ?", (name,))
    user = cursor.fetchone()

    if user:
        return {
            'id': user[0],
            'name': user[1],
            'email': user[2],
            'created_at': user[3],
            'updated_at': user[4]
        }
    return None


def ensure_daniel_user_exists(conn: sqlite3.Connection) -> int:
    """Ensure Daniel Delattre user exists and return user ID.

    Args:
        conn: Database connection

    Returns:
        Daniel Delattre's user ID
    """
    # Check if Daniel exists
    user = get_user_by_name(conn, "Daniel Delattre")

    if user:
        return user['id']

    # Create Daniel if doesn't exist
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    cursor.execute("""
        INSERT INTO users (name, email, created_at, updated_at)
        VALUES (?, ?, ?, ?)
    """, ("Daniel Delattre", "daniel@example.com", now, now))

    conn.commit()
    return cursor.lastrowid


# Category Management Functions

def get_category_id(conn: sqlite3.Connection, category_name: str) -> Optional[int]:
    """Get category ID by name, or create if it doesn't exist.

    Args:
        conn: Database connection
        category_name: Name of the category

    Returns:
        Category ID
    """
    cursor = conn.cursor()

    # Try to find existing category
    cursor.execute("SELECT id FROM categories WHERE name = ?", (category_name,))
    row = cursor.fetchone()

    if row:
        return row[0]

    # Category doesn't exist, create it as 'expense' type by default
    cursor.execute(
        "INSERT INTO categories (name, type) VALUES (?, 'expense')",
        (category_name,)
    )
    conn.commit()
    return cursor.lastrowid


def add_transaction(conn: sqlite3.Connection, transaction_data: dict, user_id: int = None) -> int:
    """Add a new transaction to the database.

    Args:
        conn: Database connection
        transaction_data: Dictionary containing transaction fields
        user_id: User ID to associate with the transaction

    Returns:
        ID of the newly created transaction

    Raises:
        ValueError: If required fields are missing or invalid
    """
    # Extract and validate required fields
    transaction_type = transaction_data.get('type')
    description = transaction_data.get('description')
    amount = transaction_data.get('amount')
    frequency = transaction_data.get('frequency', 'one-time')

    if not transaction_type or transaction_type not in ['income', 'expense']:
        raise ValueError(f"Invalid transaction type: {transaction_type}")

    if not description:
        raise ValueError("Description is required")

    if not amount or amount <= 0:
        raise ValueError(f"Amount must be positive: {amount}")

    if frequency not in ['one-time', 'monthly', 'yearly']:
        raise ValueError(f"Invalid frequency: {frequency}")

    # Use provided user_id or default to Daniel's user_id
    if user_id is None:
        user_id = ensure_daniel_user_exists(conn)

    # Get or create category
    category_id = None
    category_name = transaction_data.get('category')
    if category_name:
        category_id = get_category_id(conn, category_name)

    # Get optional due_day
    due_day = transaction_data.get('due_day')
    if due_day and (due_day < 1 or due_day > 31):
        raise ValueError(f"Due day must be between 1 and 31: {due_day}")

    # Insert transaction
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO transactions
        (type, description, amount, category_id, due_day, frequency, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (transaction_type, description, amount, category_id, due_day, frequency, user_id))

    conn.commit()
    return cursor.lastrowid


def get_transactions(conn: sqlite3.Connection, filters: Optional[dict] = None, user_id: int = None) -> list:
    """Retrieve transactions with optional filters.

    Args:
        conn: Database connection
        filters: Optional dictionary of filters (category, type, limit)
        user_id: User ID to filter transactions (defaults to Daniel's ID)

    Returns:
        List of transaction dictionaries
    """
    filters = filters or {}

    # Use provided user_id or default to Daniel's user_id
    if user_id is None:
        user_id = ensure_daniel_user_exists(conn)

    query = """
        SELECT
            t.id, t.type, t.description, t.amount, t.due_day, t.frequency,
            t.created_at, t.updated_at, c.name as category_name, t.user_id
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE t.user_id = ?
    """
    params = [user_id]

    # Apply additional filters
    if filters.get('category'):
        query += " AND c.name = ?"
        params.append(filters['category'])

    if filters.get('type'):
        query += " AND t.type = ?"
        params.append(filters['type'])

    query += " ORDER BY t.created_at DESC"

    if filters.get('limit'):
        query += " LIMIT ?"
        params.append(filters['limit'])

    cursor = conn.cursor()
    cursor.execute(query, params)

    transactions = []
    for row in cursor.fetchall():
        transactions.append({
            'id': row[0],
            'type': row[1],
            'description': row[2],
            'amount': row[3],
            'due_day': row[4],
            'frequency': row[5],
            'created_at': row[6],
            'updated_at': row[7],
            'category_name': row[8],
            'user_id': row[9]
        })

    return transactions


def update_transaction(conn: sqlite3.Connection, transaction_id: int, updates: dict, user_id: int = None) -> bool:
    """Update an existing transaction.

    Args:
        conn: Database connection
        transaction_id: ID of transaction to update
        updates: Dictionary of fields to update
        user_id: User ID to verify ownership (defaults to Daniel's ID)

    Returns:
        True if update was successful, False otherwise

    Raises:
        ValueError: If updates are invalid
    """
    if not updates:
        raise ValueError("No updates provided")

    # Use provided user_id or default to Daniel's user_id
    if user_id is None:
        user_id = ensure_daniel_user_exists(conn)

    # Build update query dynamically
    allowed_fields = ['type', 'description', 'amount', 'due_day', 'frequency']
    set_clauses = []
    params = []

    for field, value in updates.items():
        if field == 'category':
            # Handle category specially
            category_id = get_category_id(conn, value)
            set_clauses.append("category_id = ?")
            params.append(category_id)
        elif field in allowed_fields:
            set_clauses.append(f"{field} = ?")
            params.append(value)

    if not set_clauses:
        raise ValueError("No valid fields to update")

    # Add updated_at timestamp and WHERE conditions
    set_clauses.append("updated_at = CURRENT_TIMESTAMP")
    params.extend([transaction_id, user_id])

    query = f"UPDATE transactions SET {', '.join(set_clauses)} WHERE id = ? AND user_id = ?"

    cursor = conn.cursor()
    cursor.execute(query, params)
    conn.commit()

    return cursor.rowcount > 0


def delete_transaction(conn: sqlite3.Connection, transaction_id: int, user_id: int = None) -> bool:
    """Delete a transaction.

    Args:
        conn: Database connection
        transaction_id: ID of transaction to delete
        user_id: User ID to verify ownership (defaults to Daniel's ID)

    Returns:
        True if deletion was successful, False otherwise
    """
    # Use provided user_id or default to Daniel's user_id
    if user_id is None:
        user_id = ensure_daniel_user_exists(conn)

    cursor = conn.cursor()
    cursor.execute("DELETE FROM transactions WHERE id = ? AND user_id = ?", (transaction_id, user_id))
    conn.commit()

    return cursor.rowcount > 0


def get_financial_summary(conn: sqlite3.Connection, user_id: int = None) -> dict:
    """Calculate total income, expenses, and budget for a specific user.

    Args:
        conn: Database connection
        user_id: User ID to filter summaries (defaults to Daniel's ID)

    Returns:
        Dictionary with total_income, total_expenses, and balance
    """
    # Use provided user_id or default to Daniel's user_id
    if user_id is None:
        user_id = ensure_daniel_user_exists(conn)

    cursor = conn.cursor()

    # Calculate total monthly income
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE type = 'income' AND frequency = 'monthly' AND user_id = ?
    """, (user_id,))
    monthly_income = cursor.fetchone()[0]

    # Calculate total one-time income
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE type = 'income' AND frequency = 'one-time' AND user_id = ?
    """, (user_id,))
    onetime_income = cursor.fetchone()[0]

    # Calculate total monthly expenses
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE type = 'expense' AND frequency = 'monthly' AND user_id = ?
    """, (user_id,))
    monthly_expenses = cursor.fetchone()[0]

    # Calculate total one-time expenses
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM transactions
        WHERE type = 'expense' AND frequency = 'one-time' AND user_id = ?
    """, (user_id,))
    onetime_expenses = cursor.fetchone()[0]

    return {
        'monthly_income': monthly_income,
        'onetime_income': onetime_income,
        'total_income': monthly_income + onetime_income,
        'monthly_expenses': monthly_expenses,
        'onetime_expenses': onetime_expenses,
        'total_expenses': monthly_expenses + onetime_expenses,
        'balance': (monthly_income + onetime_income) - (monthly_expenses + onetime_expenses)
    }


def get_spending_by_category(conn: sqlite3.Connection, user_id: int = None) -> list:
    """Analyze spending grouped by category for a specific user.

    Args:
        conn: Database connection
        user_id: User ID to filter spending analysis (defaults to Daniel's ID)

    Returns:
        List of dictionaries with category_name and total_amount
    """
    # Use provided user_id or default to Daniel's user_id
    if user_id is None:
        user_id = ensure_daniel_user_exists(conn)

    cursor = conn.cursor()

    cursor.execute("""
        SELECT c.name, SUM(t.amount) as total
        FROM transactions t
        LEFT JOIN categories c ON t.category_id = c.id
        WHERE t.type = 'expense' AND t.user_id = ?
        GROUP BY c.name
        ORDER BY total DESC
    """, (user_id,))

    spending = []
    for row in cursor.fetchall():
        spending.append({
            'category_name': row[0] or 'Sem categoria',
            'total_amount': row[1]
        })

    return spending
