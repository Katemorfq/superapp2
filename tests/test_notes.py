import pytest
import os
from utilities.notes.notes_widget import NotesWidget, DATA_FILE

@pytest.fixture
def clean_notes():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    yield
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)

class TestNotes:
    def test_create_note(self, qapp, clean_notes):
        widget = NotesWidget()
        widget.create_note()
        assert len(widget.notes) == 1
        assert widget.notes[0]["title"] == "Новая заметка"

    def test_rename_note(self, qapp, clean_notes):
        widget = NotesWidget()
        widget.create_note()
        note = widget.notes[0]
        widget.current_note = note
        widget.on_title_changed("Переименованная")
        assert widget.notes[0]["title"] == "Переименованная"

    def test_delete_note(self, qapp, clean_notes):
        widget = NotesWidget()
        widget.create_note()
        widget.current_note = widget.notes[0]
        widget.delete_note()
        assert len(widget.notes) == 0

    def test_search(self, qapp, clean_notes):
        widget = NotesWidget()
        widget.notes = [
            {"id": 1, "title": "Список покупок", "content": "", "created": "", "modified": ""},
            {"id": 2, "title": "Идеи", "content": "", "created": "", "modified": ""}
        ]
        widget.refresh_list()
        assert widget.note_list.count() == 2
        widget.search_edit.setText("покупок")
        widget.refresh_list()
        assert widget.note_list.count() == 1