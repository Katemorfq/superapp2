import json
import os
from datetime import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QDateEdit, QTableWidget, QTableWidgetItem,
    QTabWidget, QFormLayout, QGroupBox, QMessageBox, QHeaderView,
    QInputDialog, QAbstractItemView
)
from PySide6.QtCore import Qt, QDate
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from utilities.base_utility import BaseUtility

DATA_FILE = "budget_data.json"

class BudgetWidget(BaseUtility):
    # Категории по умолчанию
    DEFAULT_INCOME_CATS = ["Стипендия", "Подработка", "Подарок", "Другое"]
    DEFAULT_EXPENSE_CATS = ["Еда", "Транспорт", "Развлечения", "Проживание", "Другое"]

    def __init__(self):
        super().__init__("Копилка")
        self.data = self.load_data()
        self.setup_ui()
        self.refresh_all()

    # ---------- работа с данными ----------
    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        # начальная структура
        return {
            "income_cats": self.DEFAULT_INCOME_CATS[:],
            "expense_cats": self.DEFAULT_EXPENSE_CATS[:],
            "transactions": [],
            "goals": []   # каждый goal: {"name":..., "target":..., "saved":...}
        }

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def add_transaction(self, ttype, amount, category, description=""):
        transaction = {
            "type": ttype,          # "income" или "expense"
            "amount": float(amount),
            "category": category,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "description": description
        }
        self.data["transactions"].append(transaction)
        self.save_data()

    def current_balance(self):
        total = 0.0
        for t in self.data["transactions"]:
            if t["type"] == "income":
                total += t["amount"]
            else:
                total -= t["amount"]
        return total

    # ---------- интерфейс ----------
    def setup_ui(self):
        main_layout = QVBoxLayout(self)

        # Верхняя строка: баланс
        self.balance_label = QLabel("Баланс: 0.00 ₽")
        self.balance_label.setAlignment(Qt.AlignCenter)
        self.balance_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        main_layout.addWidget(self.balance_label)

        # Вкладки
        tabs = QTabWidget()
        main_layout.addWidget(tabs)

        # Вкладка 1: Операции (добавление + история)
        self.ops_tab = QWidget()
        tabs.addTab(self.ops_tab, "Операции")
        self.setup_ops_tab()

        # Вкладка 2: Цели
        self.goals_tab = QWidget()
        tabs.addTab(self.goals_tab, "Цели")
        self.setup_goals_tab()

        # Вкладка 3: Диаграмма расходов за месяц
        self.chart_tab = QWidget()
        tabs.addTab(self.chart_tab, "Диаграмма")
        self.setup_chart_tab()

    def setup_ops_tab(self):
        layout = QVBoxLayout(self.ops_tab)

        # Блок добавления транзакции
        form = QFormLayout()
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Расход", "Доход"])
        form.addRow("Тип:", self.type_combo)

        self.cat_combo = QComboBox()
        self.update_category_combo()
        form.addRow("Категория:", self.cat_combo)

        self.amount_edit = QLineEdit()
        self.amount_edit.setPlaceholderText("0.00")
        form.addRow("Сумма:", self.amount_edit)

        self.desc_edit = QLineEdit()
        self.desc_edit.setPlaceholderText("не обязательно")
        form.addRow("Описание:", self.desc_edit)

        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Добавить")
        add_btn.clicked.connect(self.on_add_transaction)
        btn_layout.addWidget(add_btn)

        new_cat_btn = QPushButton("Новая категория")
        new_cat_btn.clicked.connect(self.on_new_category)
        btn_layout.addWidget(new_cat_btn)
        form.addRow(btn_layout)

        layout.addLayout(form)

        # Таблица последних 10 транзакций
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Дата", "Тип", "Категория", "Сумма"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.table)

    def setup_goals_tab(self):
        layout = QVBoxLayout(self.goals_tab)

        # Список целей (простой QTableWidget)
        self.goals_table = QTableWidget()
        self.goals_table.setColumnCount(4)
        self.goals_table.setHorizontalHeaderLabels(["Название", "Цель", "Накоплено", "Прогресс"])
        self.goals_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.goals_table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        layout.addWidget(self.goals_table)

        btn_layout = QHBoxLayout()
        add_goal_btn = QPushButton("Добавить цель")
        add_goal_btn.clicked.connect(self.on_add_goal)
        btn_layout.addWidget(add_goal_btn)

        fund_goal_btn = QPushButton("Пополнить цель")
        fund_goal_btn.clicked.connect(self.on_fund_goal)
        btn_layout.addWidget(fund_goal_btn)

        layout.addLayout(btn_layout)

    def setup_chart_tab(self):
        layout = QVBoxLayout(self.chart_tab)
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        layout.addWidget(self.canvas)

    # ---------- логика интерфейса ----------
    def update_category_combo(self):
        self.cat_combo.clear()
        if self.type_combo.currentText() == "Расход":
            self.cat_combo.addItems(self.data["expense_cats"])
        else:
            self.cat_combo.addItems(self.data["income_cats"])

    def on_type_changed(self):
        self.update_category_combo()

    def on_new_category(self):
        current_list = self.data["expense_cats"] if self.type_combo.currentText() == "Расход" else self.data["income_cats"]
        new_cat, ok = QInputDialog.getText(self, "Новая категория", "Введите название:")
        if ok and new_cat.strip():
            new_cat = new_cat.strip()
            if new_cat not in current_list:
                current_list.append(new_cat)
                self.save_data()
                self.update_category_combo()
                self.cat_combo.setCurrentText(new_cat)

    def on_add_transaction(self):
        try:
            amount = float(self.amount_edit.text())
            if amount <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Введите положительное число")
            return
        ttype = "income" if self.type_combo.currentText() == "Доход" else "expense"
        category = self.cat_combo.currentText()
        description = self.desc_edit.text().strip()
        self.add_transaction(ttype, amount, category, description)
        self.amount_edit.clear()
        self.desc_edit.clear()
        self.refresh_all()

    def on_add_goal(self):
        name, ok = QInputDialog.getText(self, "Новая цель", "Название:")
        if not ok or not name.strip():
            return
        target, ok = QInputDialog.getDouble(self, "Новая цель", "Сумма:", 0, 0, 999999, 2)
        if not ok:
            return
        self.data["goals"].append({
            "name": name.strip(),
            "target": target,
            "saved": 0.0
        })
        self.save_data()
        self.refresh_goals_tab()

    def on_fund_goal(self):
        row = self.goals_table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Цели", "Выберите цель из таблицы")
            return
        goal = self.data["goals"][row]
        amount, ok = QInputDialog.getDouble(self, "Пополнить цель",
                                            f"Сумма для пополнения (баланс: {self.current_balance():.2f}):",
                                            0, 0, self.current_balance(), 2)
        if not ok or amount <= 0:
            return
        # Проверяем баланс
        if amount > self.current_balance():
            QMessageBox.warning(self, "Недостаточно средств", "На балансе недостаточно денег")
            return
        # Создаём расходную транзакцию
        self.add_transaction("expense", amount, f"Цель: {goal['name']}", "Перевод в накопление")
        goal["saved"] += amount
        self.save_data()
        self.refresh_all()

    # ---------- обновление всех представлений ----------
    def refresh_all(self):
        self.balance_label.setText(f"Баланс: {self.current_balance():.2f} ₽")
        self.refresh_ops_tab()
        self.refresh_goals_tab()
        self.refresh_chart_tab()

    def refresh_ops_tab(self):
        # последние 10 транзакций (самые новые снизу? пусть сверху – покажем последние 10 в обратном порядке)
        transactions = self.data["transactions"]
        last_10 = list(reversed(transactions[-10:]))  # самые новые сверху
        self.table.setRowCount(len(last_10))
        for i, t in enumerate(last_10):
            self.table.setItem(i, 0, QTableWidgetItem(t["date"]))
            type_str = "Доход" if t["type"] == "income" else "Расход"
            self.table.setItem(i, 1, QTableWidgetItem(type_str))
            self.table.setItem(i, 2, QTableWidgetItem(t["category"]))
            sum_str = f"{t['amount']:.2f} ₽"
            self.table.setItem(i, 3, QTableWidgetItem(sum_str))

    def refresh_goals_tab(self):
        goals = self.data["goals"]
        self.goals_table.setRowCount(len(goals))
        for i, g in enumerate(goals):
            self.goals_table.setItem(i, 0, QTableWidgetItem(g["name"]))
            self.goals_table.setItem(i, 1, QTableWidgetItem(f"{g['target']:.2f}"))
            self.goals_table.setItem(i, 2, QTableWidgetItem(f"{g['saved']:.2f}"))
            progress = (g["saved"] / g["target"] * 100) if g["target"] > 0 else 0
            self.goals_table.setItem(i, 3, QTableWidgetItem(f"{progress:.1f}%"))

    def refresh_chart_tab(self):
        # расходы за текущий месяц
        now = datetime.now()
        current_month = now.strftime("%Y-%m")
        expenses = {}
        for t in self.data["transactions"]:
            if t["type"] != "expense":
                continue
            if t["date"].startswith(current_month):
                cat = t["category"]
                expenses[cat] = expenses.get(cat, 0) + t["amount"]
        self.ax.clear()
        if expenses:
            labels = list(expenses.keys())
            sizes = list(expenses.values())
            self.ax.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
            self.ax.axis('equal')
        else:
            self.ax.text(0.5, 0.5, "Нет расходов за текущий месяц", ha='center', va='center')
        self.figure.tight_layout()
        self.canvas.draw()