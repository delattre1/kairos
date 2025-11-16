#!/usr/bin/env python3
"""Validation script to test core functionality."""

import asyncio
import sys
from database.db_manager import DatabaseManager, set_db_manager
from database.crud_operations import (
    add_transaction,
    get_transactions,
    get_financial_summary,
    get_spending_by_category,
    delete_transaction
)


async def validate_system():
    """Run validation tests."""
    print("🧪 Starting validation tests...\n")

    # Initialize database
    print("1️⃣ Initializing database...")
    db_manager = DatabaseManager("data/test_finances.db")
    db_manager.connect()
    db_manager.initialize_schema()
    set_db_manager(db_manager)
    conn = db_manager.connection
    print("✅ Database initialized\n")

    # Test 1: Add income
    print("2️⃣ Adding income (salary)...")
    try:
        income_id = add_transaction(conn, {
            'type': 'income',
            'description': 'Salário',
            'amount': 2000.0,
            'category': 'Salário',
            'frequency': 'monthly'
        })
        print(f"✅ Income added with ID: {income_id}\n")
    except Exception as e:
        print(f"❌ Failed to add income: {e}\n")
        return False

    # Test 2: Add car payment
    print("3️⃣ Adding car payment...")
    try:
        car_id = add_transaction(conn, {
            'type': 'expense',
            'description': 'Parcela do carro',
            'amount': 1000.0,
            'category': 'Carro',
            'due_day': 5,
            'frequency': 'monthly'
        })
        print(f"✅ Car payment added with ID: {car_id}\n")
    except Exception as e:
        print(f"❌ Failed to add car payment: {e}\n")
        return False

    # Test 3: Add electricity bill
    print("4️⃣ Adding electricity bill...")
    try:
        luz_id = add_transaction(conn, {
            'type': 'expense',
            'description': 'Conta de luz',
            'amount': 150.0,
            'category': 'Conta de Luz',
            'frequency': 'monthly'
        })
        print(f"✅ Electricity bill added with ID: {luz_id}\n")
    except Exception as e:
        print(f"❌ Failed to add electricity bill: {e}\n")
        return False

    # Test 4: Add water bill
    print("5️⃣ Adding water bill...")
    try:
        agua_id = add_transaction(conn, {
            'type': 'expense',
            'description': 'Conta de água',
            'amount': 100.0,
            'category': 'Conta de Água',
            'frequency': 'monthly'
        })
        print(f"✅ Water bill added with ID: {agua_id}\n")
    except Exception as e:
        print(f"❌ Failed to add water bill: {e}\n")
        return False

    # Test 5: List all transactions
    print("6️⃣ Listing all transactions...")
    try:
        transactions = get_transactions(conn)
        print(f"✅ Found {len(transactions)} transactions:")
        for t in transactions:
            print(f"   - {t['description']}: R$ {t['amount']:.2f} ({t['frequency']})")
        print()
    except Exception as e:
        print(f"❌ Failed to list transactions: {e}\n")
        return False

    # Test 6: Get financial summary
    print("7️⃣ Getting financial summary...")
    try:
        summary = get_financial_summary(conn)
        print(f"✅ Financial Summary:")
        print(f"   Total Income: R$ {summary['total_income']:.2f}")
        print(f"   Total Expenses: R$ {summary['total_expenses']:.2f}")
        print(f"   Balance: R$ {summary['balance']:.2f}")
        print()

        # Validate the numbers
        expected_income = 2000.0
        expected_expenses = 1250.0
        expected_balance = 750.0

        if (summary['total_income'] == expected_income and
            summary['total_expenses'] == expected_expenses and
            summary['balance'] == expected_balance):
            print("✅ Financial calculations are correct!\n")
        else:
            print(f"❌ Financial calculations are incorrect!")
            print(f"   Expected: Income={expected_income}, Expenses={expected_expenses}, Balance={expected_balance}")
            print(f"   Got: Income={summary['total_income']}, Expenses={summary['total_expenses']}, Balance={summary['balance']}\n")
            return False
    except Exception as e:
        print(f"❌ Failed to get financial summary: {e}\n")
        return False

    # Test 7: Get spending by category
    print("8️⃣ Analyzing spending by category...")
    try:
        spending = get_spending_by_category(conn)
        print(f"✅ Spending Analysis:")
        for item in spending:
            print(f"   - {item['category_name']}: R$ {item['total_amount']:.2f}")
        print()

        # Check highest spending
        if spending and spending[0]['category_name'] == 'Carro':
            print("✅ Highest spending category is correct (Carro)!\n")
        else:
            print("❌ Highest spending category is incorrect!\n")
            return False
    except Exception as e:
        print(f"❌ Failed to analyze spending: {e}\n")
        return False

    # Test 8: Delete a transaction
    print("9️⃣ Testing delete transaction...")
    try:
        success = delete_transaction(conn, agua_id)
        if success:
            print(f"✅ Successfully deleted transaction {agua_id}\n")

            # Verify deletion
            transactions = get_transactions(conn)
            if len(transactions) == 3:
                print("✅ Transaction count is correct after deletion!\n")
            else:
                print(f"❌ Expected 3 transactions, got {len(transactions)}\n")
                return False
        else:
            print(f"❌ Failed to delete transaction {agua_id}\n")
            return False
    except Exception as e:
        print(f"❌ Failed during delete test: {e}\n")
        return False

    # Cleanup
    db_manager.close()
    print("🎉 All validation tests passed!\n")
    return True


async def main():
    """Main entry point."""
    success = await validate_system()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())
