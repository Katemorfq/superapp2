from datetime import timedelta

import requests
from PySide6.QtCore import QDate
from PySide6.QtWidgets import (QVBoxLayout, QHBoxLayout,
                               QComboBox, QDateEdit, QPushButton, QLabel)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

from utilities.base_utility import BaseUtility


class CurrencyWidget(BaseUtility):
    def __init__(self):
        super().__init__("Валюты")
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        ctrl = QHBoxLayout()
        ctrl.addWidget(QLabel("Валюта:"))
        self.combo = QComboBox()
        self.combo.addItems(["USD", "EUR", "CNY", "GBP"])
        ctrl.addWidget(self.combo)
        ctrl.addWidget(QLabel("С:"))
        self.start = QDateEdit(QDate.currentDate().addDays(-7))
        self.start.setCalendarPopup(True)
        ctrl.addWidget(self.start)
        ctrl.addWidget(QLabel("По:"))
        self.end = QDateEdit(QDate.currentDate())
        self.end.setCalendarPopup(True)
        ctrl.addWidget(self.end)
        btn = QPushButton("Обновить")
        btn.clicked.connect(self.load_data)
        ctrl.addWidget(btn)
        layout.addLayout(ctrl)

        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)
        self.ax = self.figure.add_subplot(111)
        layout.addWidget(self.canvas)

    def load_data(self):
        code = self.combo.currentText()
        start_date = self.start.date().toPython()
        end_date = self.end.date().toPython()
        dates, rates = [], []
        d = start_date
        while d <= end_date:
            url = f"https://www.cbr-xml-daily.ru/archive/{d.year}/{d.month:02d}/{d.day:02d}/daily_json.js"
            try:
                resp = requests.get(url, timeout=10)
                if resp.status_code == 200:
                    data = resp.json()
                    val = data['Valute'].get(code)
                    if val:
                        dates.append(d)
                        rates.append(val['Value'] / val['Nominal'])
            except Exception:
                pass
            d += timedelta(days=1)

        self.ax.clear()
        if dates:
            self.ax.plot(dates, rates, marker='.')
            self.ax.set_title(f"{code}/RUB")
            self.figure.autofmt_xdate()
        self.canvas.draw()