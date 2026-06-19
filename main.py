import sys
from PySide6.QtWidgets import QApplication
from core.app import MainWindow
from utilities.currency.currency_widget import CurrencyWidget
from utilities.budget.budget_widget import BudgetWidget
from utilities.schedule.schedule_widget import ScheduleWidget
from utilities.habits.habit_widget import HabitWidget
from utilities.notes.notes_widget import NotesWidget

app = QApplication(sys.argv)
win = MainWindow()
win.add_utility(CurrencyWidget())   #
win.add_utility(BudgetWidget())
win.add_utility(ScheduleWidget())
win.add_utility(HabitWidget())
win.add_utility(NotesWidget())
win.show()
sys.exit(app.exec())