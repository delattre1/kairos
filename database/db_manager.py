"""Database connection and initialization management."""

import sqlite3
from pathlib import Path
from typing import Optional


class DatabaseManager:
    """Manages SQLite database connection and schema initialization."""

    def __init__(self, db_path: str = "data/finances.db"):
        """Initialize database manager with path.

        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection: Optional[sqlite3.Connection] = None

    def connect(self):
        """Establish database connection with row factory."""
        self.connection = sqlite3.connect(self.db_path)
        self.connection.row_factory = sqlite3.Row
        return self.connection

    def initialize_schema(self):
        """Create tables and insert default categories if they don't exist."""
        if not self.connection:
            raise RuntimeError("Database connection not established. Call connect() first.")

        cursor = self.connection.cursor()

        # Create categories table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                type TEXT NOT NULL CHECK(type IN ('income', 'expense')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create transactions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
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
            )
        """)

        # Insert default categories if they don't exist
        default_categories = [
            ('Salário', 'income'),
            ('Carro', 'expense'),
            ('Conta de Luz', 'expense'),
            ('Conta de Água', 'expense'),
            ('Alimentação', 'expense'),
            ('Transporte', 'expense'),
            ('Outros', 'expense'),
        ]

        for name, category_type in default_categories:
            cursor.execute(
                "INSERT OR IGNORE INTO categories (name, type) VALUES (?, ?)",
                (name, category_type)
            )

        self.connection.commit()

    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None


# Global database manager instance for tools to access
_db_manager: Optional[DatabaseManager] = None

# Global current user ID for tools to access
_current_user_id: Optional[int] = None


def get_db_connection() -> sqlite3.Connection:
    """Get the global database connection.

    Returns:
        Active database connection

    Raises:
        RuntimeError: If database is not initialized
    """
    global _db_manager
    if _db_manager is None or _db_manager.connection is None:
        raise RuntimeError("Database not initialized. Initialize DatabaseManager first.")
    return _db_manager.connection


def set_db_manager(manager: DatabaseManager):
    """Set the global database manager instance.

    Args:
        manager: DatabaseManager instance to use globally
    """
    global _db_manager
    _db_manager = manager


def get_current_user_id() -> int:
    """Get the global current user ID.

    Returns:
        Current user ID

    Raises:
        RuntimeError: If user ID is not set
    """
    global _current_user_id
    if _current_user_id is None:
        raise RuntimeError("Current user ID not set. Call set_current_user_id() first.")
    return _current_user_id


def set_current_user_id(user_id: int):
    """Set the global current user ID.

    Args:
        user_id: User ID to use for all operations
    """
    global _current_user_id
    _current_user_id = user_id
