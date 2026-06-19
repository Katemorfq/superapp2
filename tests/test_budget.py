import pytest
import os
from utilities.budget.budget_widget import BudgetWidget, DATA_FILE

@pytest.fixture
def clean_budget():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    yield
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)

class TestBudget:
    def test_initial_balance(self, qapp, clean_budget):
        widget = BudgetWidget()
        assert widget.current_balance() == 0.0

    def test_add_income(self, qapp, clean_budget):
        widget = BudgetWidget()
        widget.add_transaction("income", 1000, "Стипендия")
        assert widget.current_balance() == 1000.0

    def test_add_expense(self, qapp, clean_budget):
        widget = BudgetWidget()
        widget.add_transaction("income", 500, "Подработка")
        widget.add_transaction("expense", 200, "Еда")
        assert widget.current_balance() == 300.0

    def test_last_transactions_count(self, qapp, clean_budget):
        widget = BudgetWidget()
        for i in range(15):
            widget.add_transaction("income", 10, "Стипендия")
        assert len(widget.data["transactions"]) == 15
        widget.refresh_ops_tab()
        assert widget.table.rowCount() == 10  # последние 10

    def test_balance_persistence(self, qapp, clean_budget):
        widget = BudgetWidget()
        widget.add_transaction("income", 500, "Стипендия")
        widget.save_data()
        widget2 = BudgetWidget()
        assert widget2.current_balance() == 500.0