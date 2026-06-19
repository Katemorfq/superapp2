from datetime import datetime, timedelta

from PySide6.QtCore import Qt, QTimer, QTime
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget,
    QDialog, QFormLayout, QLineEdit, QComboBox, QTimeEdit,
    QMessageBox, QAbstractItemView
)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from utilities.base_utility import BaseUtility
from utilities.schedule.models import ScheduleEngine, Lesson

DAYS = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота", "Воскресенье"]
TIME_SLOTS = [f"{h:02d}:00" for h in range(8, 19)]  # 8:00 - 18:00

class LessonDialog(QDialog):
    def __init__(self, engine, lesson=None, parent=None):
        super().__init__(parent)
        self.engine = engine
        self.lesson = lesson
        self.setWindowTitle("Добавить занятие" if not lesson else "Редактировать занятие")
        self.setup_ui()

    def setup_ui(self):
        layout = QFormLayout(self)
        self.day_combo = QComboBox()
        self.day_combo.addItems(DAYS)
        layout.addRow("День недели:", self.day_combo)

        self.start_edit = QTimeEdit()
        self.start_edit.setDisplayFormat("HH:mm")
        layout.addRow("Начало:", self.start_edit)

        self.end_edit = QTimeEdit()
        self.end_edit.setDisplayFormat("HH:mm")
        layout.addRow("Конец:", self.end_edit)

        self.name_edit = QLineEdit()
        layout.addRow("Название:", self.name_edit)

        self.type_combo = QComboBox()
        self.type_combo.addItems(["Лекция", "Семинар", "Лабораторная", "Экзамен"])
        layout.addRow("Тип:", self.type_combo)

        self.room_edit = QLineEdit()
        layout.addRow("Аудитория:", self.room_edit)

        btn_box = QHBoxLayout()
        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self.accept)
        cancel_btn = QPushButton("Отмена")
        cancel_btn.clicked.connect(self.reject)
        btn_box.addWidget(save_btn)
        btn_box.addWidget(cancel_btn)
        layout.addRow(btn_box)

        if self.lesson:
            self.day_combo.setCurrentIndex(self.lesson.day)
            self.start_edit.setTime(QTime.fromString(self.lesson.start, "HH:mm"))
            self.end_edit.setTime(QTime.fromString(self.lesson.end, "HH:mm"))
            self.name_edit.setText(self.lesson.name)
            self.type_combo.setCurrentText(self.lesson.type)
            self.room_edit.setText(self.lesson.room)

    def get_lesson_data(self):
        return Lesson(
            day=self.day_combo.currentIndex(),
            start=self.start_edit.time().toString("HH:mm"),
            end=self.end_edit.time().toString("HH:mm"),
            name=self.name_edit.text(),
            type_=self.type_combo.currentText(),
            room=self.room_edit.text(),
            id=self.lesson.id if self.lesson else None
        )

class ScheduleWidget(BaseUtility):
    def __init__(self):
        super().__init__("Расписание")
        self.engine = ScheduleEngine()
        self._init_ui()
        self._refresh_grid()
        self._start_timer()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)

        # Таймер обратного отсчёта
        self.countdown_label = QLabel()
        self.countdown_label.setAlignment(Qt.AlignCenter)
        self.countdown_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2C3E50;")
        main_layout.addWidget(self.countdown_label)

        tabs = QTabWidget()
        main_layout.addWidget(tabs)

        # Вкладка с сеткой
        self.grid_tab = QWidget()
        tabs.addTab(self.grid_tab, "Расписание")
        grid_layout = QVBoxLayout(self.grid_tab)
        self.table = QTableWidget()
        self.table.setRowCount(len(DAYS))
        self.table.setColumnCount(len(TIME_SLOTS))
        self.table.setHorizontalHeaderLabels(TIME_SLOTS)
        self.table.setVerticalHeaderLabels(DAYS)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.cellDoubleClicked.connect(self._on_cell_double_click)
        grid_layout.addWidget(self.table)

        btn_layout = QHBoxLayout()
        add_btn = QPushButton("Добавить занятие")
        add_btn.clicked.connect(lambda: self._open_dialog())
        del_btn = QPushButton("Удалить выбранное")
        del_btn.clicked.connect(self._delete_selected)
        btn_layout.addWidget(add_btn)
        btn_layout.addWidget(del_btn)
        grid_layout.addLayout(btn_layout)

        # Вкладка с нагрузкой
        self.load_tab = QWidget()
        tabs.addTab(self.load_tab, "Нагрузка")
        load_layout = QVBoxLayout(self.load_tab)
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        load_layout.addWidget(self.canvas)

    def _start_timer(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._update_countdown)
        self.timer.start(1000)  # каждую секунду
        self._update_countdown()

    def _update_countdown(self):
        next_lesson = self.engine.get_next_lesson()
        if not next_lesson:
            self.countdown_label.setText("Нет предстоящих занятий")
            return
        now = datetime.now()
        today = now.weekday()
        if next_lesson.day == today:
            lesson_time = datetime.strptime(next_lesson.start, "%H:%M").time()
            lesson_dt = datetime.combine(now.date(), lesson_time)
            diff = lesson_dt - now
            if diff.total_seconds() <= 0:
                # уже идёт - покажем 0
                self.countdown_label.setText(f"Сейчас: {next_lesson.name} ({next_lesson.room})")
                return
        else:
            # следующий день
            days_ahead = (next_lesson.day - today) % 7
            if days_ahead == 0:
                days_ahead = 7
            next_date = now.date() + timedelta(days=days_ahead)
            lesson_time = datetime.strptime(next_lesson.start, "%H:%M").time()
            lesson_dt = datetime.combine(next_date, lesson_time)
            diff = lesson_dt - now
        hours, remainder = divmod(diff.seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        self.countdown_label.setText(
            f"До {DAYS[next_lesson.day]} {next_lesson.start} ({next_lesson.name}): "
            f"{hours:02}:{minutes:02}:{seconds:02}"
        )

    def _refresh_grid(self):
        self.table.clearContents()
        # сбрасываем ячейки
        for row in range(len(DAYS)):
            for col in range(len(TIME_SLOTS)):
                item = QTableWidgetItem("")
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.table.setItem(row, col, item)
        # раскрашиваем занятия
        for lesson in self.engine.lessons:
            # находим столбцы, перекрываемые временем
            start_idx = self._time_to_col(lesson.start)
            end_idx = self._time_to_col(lesson.end)
            if start_idx is None or end_idx is None:
                continue
            for col in range(start_idx, end_idx):
                if col >= len(TIME_SLOTS):
                    break
                cell_text = f"{lesson.name}\n{lesson.type}\n{lesson.room}"
                item = QTableWidgetItem(cell_text)
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                # цвет фона по типу
                color = QColor("#AED6F1")  # лекция
                if lesson.type == "Семинар":
                    color = QColor("#A9DFBF")
                elif lesson.type == "Лабораторная":
                    color = QColor("#F9E79F")
                item.setBackground(color)
                self.table.setItem(lesson.day, col, item)
        self._update_load_chart()

    def _time_to_col(self, time_str):
        """Индекс столбца для времени HH:MM, если не попадает - None"""
        hour = int(time_str.split(":")[0])
        col = hour - 8  # TIME_SLOTS начинаются с 8:00
        if 0 <= col < len(TIME_SLOTS):
            return col
        return None

    def _on_cell_double_click(self, row, col):
        # Открыть диалог добавления или редактирования для занятия, пересекающего эту ячейку
        lesson = self._find_lesson_at_cell(row, col)
        self._open_dialog(lesson)

    def _find_lesson_at_cell(self, row, col):
        slot_start = TIME_SLOTS[col]
        # грубая проверка: ищем урок, где start <= slot_start < end
        for lesson in self.engine.get_lessons_for_day(row):
            if lesson.start <= slot_start < lesson.end:
                return lesson
        return None

    def _open_dialog(self, lesson=None):
        dialog = LessonDialog(self.engine, lesson, self)
        if dialog.exec() == QDialog.Accepted:
            try:
                new_lesson = dialog.get_lesson_data()
                if lesson:
                    self.engine.update_lesson(new_lesson)
                else:
                    self.engine.add_lesson(new_lesson)
                self._refresh_grid()
            except ValueError as e:
                QMessageBox.warning(self, "Ошибка", str(e))

    def _delete_selected(self):
        selected = self.table.selectedItems()
        if not selected:
            QMessageBox.information(self, "Удаление", "Выберите ячейку занятия")
            return
        row = selected[0].row()
        col = selected[0].column()
        lesson = self._find_lesson_at_cell(row, col)
        if lesson:
            confirm = QMessageBox.question(self, "Подтверждение",
                                           f"Удалить занятие '{lesson.name}'?")
            if confirm == QMessageBox.Yes:
                self.engine.delete_lesson(lesson.id)
                self._refresh_grid()
        else:
            QMessageBox.information(self, "Информация", "В этой ячейке нет занятия")

    def _update_load_chart(self):
        self.ax.clear()
        hours_per_day = [0]*7
        for lesson in self.engine.lessons:
            hours_per_day[lesson.day] += lesson.duration_minutes() / 60.0
        days_short = ["Пн","Вт","Ср","Чт","Пт","Сб","Вс"]
        self.ax.bar(days_short, hours_per_day, color="#5DADE2")
        self.ax.set_title("Учебная нагрузка (часы)")
        self.ax.set_ylabel("Часы")
        self.figure.tight_layout()
        self.canvas.draw()