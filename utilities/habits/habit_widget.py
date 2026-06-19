from datetime import date, timedelta

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QPushButton, QLabel, QMessageBox, QFileDialog, QInputDialog,
    QCalendarWidget, QTabWidget
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from utilities.base_utility import BaseUtility
from utilities.habits.habit_engine import HabitEngine


class HabitWidget(BaseUtility):
    def __init__(self):
        super().__init__("Привычки")
        self.engine = HabitEngine()
        self._init_ui()
        self.refresh_list()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        layout.addWidget(tabs)

        # Вкладка управления
        manage_tab = QWidget()
        tabs.addTab(manage_tab, "Управление")
        mgr_layout = QHBoxLayout(manage_tab)
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        self.habit_list = QListWidget()
        self.habit_list.currentRowChanged.connect(self.on_select_habit)
        left_layout.addWidget(self.habit_list)

        btn_layout = QHBoxLayout()
        new_btn = QPushButton("Новая")
        new_btn.clicked.connect(self.add_habit)
        btn_layout.addWidget(new_btn)
        del_btn = QPushButton("Удалить")
        del_btn.clicked.connect(self.remove_habit)
        btn_layout.addWidget(del_btn)
        rename_btn = QPushButton("Переим.")
        rename_btn.clicked.connect(self.rename_habit)
        btn_layout.addWidget(rename_btn)
        left_layout.addLayout(btn_layout)

        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        self.streak_label = QLabel("Серии: текущая 0, лучшая 0")
        right_layout.addWidget(self.streak_label)
        self.mark_done_btn = QPushButton("Отметить выполнено")
        self.mark_done_btn.clicked.connect(lambda: self.mark_habit(True))
        right_layout.addWidget(self.mark_done_btn)
        self.mark_skip_btn = QPushButton("Пропущено")
        self.mark_skip_btn.clicked.connect(lambda: self.mark_habit(False))
        right_layout.addWidget(self.mark_skip_btn)

        export_btn = QPushButton("Экспорт")
        export_btn.clicked.connect(self.export_data)
        right_layout.addWidget(export_btn)
        import_btn = QPushButton("Импорт")
        import_btn.clicked.connect(self.import_data)
        right_layout.addWidget(import_btn)
        right_layout.addStretch()

        mgr_layout.addWidget(left_panel)
        mgr_layout.addWidget(right_panel)

        # Вкладка визуализации
        viz_tab = QWidget()
        tabs.addTab(viz_tab, "Прогресс")
        viz_layout = QVBoxLayout(viz_tab)
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        viz_layout.addWidget(self.canvas)
        self.calendar = QCalendarWidget()
        self.calendar.clicked.connect(self.update_chart)
        viz_layout.addWidget(self.calendar)

    def refresh_list(self):
        self.habit_list.blockSignals(True)
        self.habit_list.clear()
        for h in self.engine.habits:
            item = QListWidgetItem(h.name)
            item.setData(Qt.UserRole, h.id)
            self.habit_list.addItem(item)
        self.habit_list.blockSignals(False)
        self.update_chart()

    def on_select_habit(self, row):
        if row < 0:
            return
        item = self.habit_list.item(row)
        habit = self.engine.get_habit(item.data(Qt.UserRole))
        if habit:
            self.streak_label.setText(f"Текущая серия: {habit.current_streak()}  |  Лучшая: {habit.best_streak()}")

    def add_habit(self):
        name, ok = QInputDialog.getText(self, "Новая привычка", "Название:")
        if ok and name.strip():
            self.engine.add_habit(name.strip())
            self.refresh_list()

    def remove_habit(self):
        row = self.habit_list.currentRow()
        if row < 0:
            QMessageBox.information(self, "Удаление", "Выберите привычку")
            return
        item = self.habit_list.item(row)
        habit_id = item.data(Qt.UserRole)
        confirm = QMessageBox.question(self, "Удалить", "Удалить выбранную привычку?")
        if confirm == QMessageBox.Yes:
            self.engine.remove_habit(habit_id)
            self.refresh_list()

    def rename_habit(self):
        row = self.habit_list.currentRow()
        if row < 0:
            return
        item = self.habit_list.item(row)
        habit_id = item.data(Qt.UserRole)
        new_name, ok = QInputDialog.getText(self, "Переименовать", "Новое название:", text=item.text())
        if ok and new_name.strip():
            self.engine.rename_habit(habit_id, new_name.strip())
            self.refresh_list()

    def mark_habit(self, done):
        row = self.habit_list.currentRow()
        if row < 0:
            QMessageBox.information(self, "Отметка", "Выберите привычку")
            return
        item = self.habit_list.item(row)
        habit_id = item.data(Qt.UserRole)
        try:
            self.engine.mark_habit(habit_id, done)
            self.on_select_habit(row)  # обновить серии
            self.update_chart()
        except ValueError as e:
            QMessageBox.warning(self, "Ошибка", str(e))

    def export_data(self):
        path, _ = QFileDialog.getSaveFileName(self, "Экспорт данных", "habits_export.json", "JSON (*.json)")
        if path:
            self.engine.export_data(path)
            QMessageBox.information(self, "Экспорт", "Данные экспортированы")

    def import_data(self):
        path, _ = QFileDialog.getOpenFileName(self, "Импорт данных", "", "JSON (*.json)")
        if path:
            self.engine.import_data(path)
            self.refresh_list()
            QMessageBox.information(self, "Импорт", "Данные импортированы")

    def update_chart(self):
        self.ax.clear()
        if not self.engine.habits:
            self.canvas.draw()
            return
        selected_date = self.calendar.selectedDate().toPython()
        # Покажем прогресс за месяц, содержащий выбранную дату
        year, month = selected_date.year, selected_date.month
        days_in_month = (date(year, month + 1, 1) - timedelta(days=1)).day if month < 12 else 31
        habit_names = [h.name for h in self.engine.habits]
        data = []
        for h in self.engine.habits:
            done_count = 0
            for day in range(1, days_in_month + 1):
                d_str = date(year, month, day).isoformat()
                if h.records.get(d_str, False) == True:
                    done_count += 1
            data.append(done_count)
        self.ax.barh(habit_names, data, color='#58D68D')
        self.ax.set_title(f"Выполненные дни за {month:02d}.{year}")
        self.figure.tight_layout()
        self.canvas.draw()