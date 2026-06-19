import json
import os
from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QListWidgetItem,
    QTextEdit, QLineEdit, QPushButton, QSplitter, QMessageBox
)

from utilities.base_utility import BaseUtility

DATA_FILE = "notes_data.json"

class NotesWidget(BaseUtility):
    def __init__(self):
        super().__init__("Заметки")
        self.notes = []
        self.current_note = None
        self.load_notes()
        self._init_ui()
        self.refresh_list()

    def load_notes(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                self.notes = json.load(f)
        else:
            self.notes = []

    def save_notes(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.notes, f, ensure_ascii=False, indent=2)

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        splitter = QSplitter(Qt.Horizontal)

        # Левая панель: поиск и список заметок
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Поиск...")
        self.search_edit.textChanged.connect(self.refresh_list)
        left_layout.addWidget(self.search_edit)

        self.note_list = QListWidget()
        self.note_list.currentRowChanged.connect(self.on_select_note)
        left_layout.addWidget(self.note_list)

        btn_layout = QHBoxLayout()
        new_btn = QPushButton("Новая")
        new_btn.clicked.connect(self.create_note)
        del_btn = QPushButton("Удалить")
        del_btn.clicked.connect(self.delete_note)
        btn_layout.addWidget(new_btn)
        btn_layout.addWidget(del_btn)
        left_layout.addLayout(btn_layout)

        splitter.addWidget(left_panel)

        # Правая панель: заголовок и содержимое
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Заголовок")
        self.title_edit.textChanged.connect(self.on_title_changed)
        right_layout.addWidget(self.title_edit)

        self.content_edit = QTextEdit()
        self.content_edit.setPlaceholderText("Текст заметки...")
        self.content_edit.textChanged.connect(self.on_content_changed)
        right_layout.addWidget(self.content_edit)

        splitter.addWidget(right_panel)
        splitter.setSizes([250, 500])
        main_layout.addWidget(splitter)

    def refresh_list(self):
        self.note_list.blockSignals(True)
        self.note_list.clear()
        query = self.search_edit.text().lower()
        for note in self.notes:
            if query in note["title"].lower():
                item = QListWidgetItem(note["title"])
                item.setData(Qt.UserRole, note["id"])
                self.note_list.addItem(item)
        self.note_list.blockSignals(False)

    def on_select_note(self, row):
        if row < 0:
            self.clear_editor()
            return
        item = self.note_list.item(row)
        note_id = item.data(Qt.UserRole)
        note = self.find_note_by_id(note_id)
        if note:
            self.current_note = note
            self.title_edit.blockSignals(True)
            self.content_edit.blockSignals(True)
            self.title_edit.setText(note["title"])
            self.content_edit.setPlainText(note["content"])
            self.title_edit.blockSignals(False)
            self.content_edit.blockSignals(False)

    def clear_editor(self):
        self.current_note = None
        self.title_edit.clear()
        self.content_edit.clear()

    def find_note_by_id(self, note_id):
        for n in self.notes:
            if n["id"] == note_id:
                return n
        return None

    def create_note(self):
        title = "Новая заметка"
        note = {
            "id": datetime.now().timestamp(),
            "title": title,
            "content": "",
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "modified": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.notes.append(note)
        self.save_notes()
        self.refresh_list()
        # Выбрать новую заметку
        self.select_note_by_id(note["id"])

    def select_note_by_id(self, note_id):
        for i in range(self.note_list.count()):
            if self.note_list.item(i).data(Qt.UserRole) == note_id:
                self.note_list.setCurrentRow(i)
                break

    def delete_note(self):
        if not self.current_note:
            QMessageBox.information(self, "Удаление", "Выберите заметку для удаления")
            return
        confirm = QMessageBox.question(self, "Подтверждение",
                                       f"Удалить заметку '{self.current_note['title']}'?")
        if confirm == QMessageBox.Yes:
            self.notes.remove(self.current_note)
            self.save_notes()
            self.clear_editor()
            self.refresh_list()

    def on_title_changed(self, text):
        if self.current_note and text != self.current_note["title"]:
            self.current_note["title"] = text
            self.current_note["modified"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.save_notes()
            self.refresh_list()

    def on_content_changed(self):
        if self.current_note:
            self.current_note["content"] = self.content_edit.toPlainText()
            self.current_note["modified"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.save_notes()