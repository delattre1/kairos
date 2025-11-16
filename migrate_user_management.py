#!/usr/bin/env python3
"""
Database migration script to add user management to the financial agent.
This script adds a users table and user_id column to transactions.
"""

import sqlite3
import shutil
from datetime import datetime
from pathlib import Path


def backup_database(db_path: str) -> str:
    """Create a backup of the database before migration.

    Args:
        db_path: Path to the database file

    Returns:
        Path to the backup file
    """
    backup_path = f"{db_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    shutil.copy2(db_path, backup_path)
    print(f"Database backup created at: {backup_path}")
    return backup_path


def migrate_database(db_path: str):
    """Migrate database to add user management.

    Args:
        db_path: Path to SQLite database file
    """
    print(f"Starting migration for database: {db_path}")

    # Ensure database file exists
    if not Path(db_path).exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")

    # Create backup
    backup_path = backup_database(db_path)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        # Create users table
        print("Creating users table...")
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # Check if user_id column exists in transactions
        cursor.execute("PRAGMA table_info(transactions)")
        columns = [column[1] for column in cursor.fetchall()]

        if 'user_id' not in columns:
            print("Adding user_id column to transactions table...")
            cursor.execute("ALTER TABLE transactions ADD COLUMN user_id INTEGER REFERENCES users(id)")
        else:
            print("user_id column already exists in transactions table")

        # Insert Daniel Delattre user if not exists
        cursor.execute("SELECT id FROM users WHERE name = ?", ("Daniel Delattre",))
        user = cursor.fetchone()

        if not user:
            print("Creating Daniel Delattre user...")
            now = datetime.now().isoformat()
            cursor.execute("""
                INSERT INTO users (name, email, created_at, updated_at)
                VALUES (?, ?, ?, ?)
            """, ("Daniel Delattre", "daniel@example.com", now, now))
            user_id = cursor.lastrowid
            print(f"Created user: Daniel Delattre (ID: {user_id})")
        else:
            user_id = user[0]
            print(f"User already exists: Daniel Delattre (ID: {user_id})")

        # Update existing transactions to belong to Daniel
        cursor.execute("SELECT COUNT(*) FROM transactions WHERE user_id IS NULL")
        orphaned_count = cursor.fetchone()[0]

        if orphaned_count > 0:
            print(f"Assigning {orphaned_count} orphaned transactions to Daniel Delattre...")
            cursor.execute("UPDATE transactions SET user_id = ? WHERE user_id IS NULL", (user_id,))
        else:
            print("No orphaned transactions found")

        conn.commit()

        # Verify migration
        cursor.execute("SELECT COUNT(*) FROM users")
        user_count = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM transactions WHERE user_id IS NOT NULL")
        transactions_with_user = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM transactions")
        total_transactions = cursor.fetchone()[0]

        print(f"\nMigration completed successfully!")
        print(f"- Users in database: {user_count}")
        print(f"- Transactions with user assignment: {transactions_with_user}")
        print(f"- Total transactions: {total_transactions}")
        print(f"- Daniel Delattre user ID: {user_id}")

        return user_id

    except Exception as e:
        conn.rollback()
        print(f"Migration failed: {e}")
        print(f"Database backup available at: {backup_path}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    db_path = "/Users/delattre/Desktop/labs/kairos-finance/data/finances.db"
    migrate_database(db_path)