import os
from datetime import date, timedelta

import pytest

from utilities.habits.habit_engine import Habit, HabitEngine, DATA_FILE


@pytest.fixture
def clean_data():
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    yield
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)

def test_habit_mark_twice(clean_data):
    habit = Habit(1, "Test")
    habit.mark_today(True)
    with pytest.raises(ValueError):
        habit.mark_today(False)  # уже отмечена

def test_current_streak(clean_data):
    habit = Habit(1, "Test")
    today = date.today()
    # отметим сегодня и два предыдущих дня
    habit.records = {
        (today - timedelta(2)).isoformat(): True,
        (today - timedelta(1)).isoformat(): True,
        today.isoformat(): True
    }
    assert habit.current_streak() == 3

def test_current_streak_broken(clean_data):
    habit = Habit(1, "Test")
    today = date.today()
    habit.records = {
        (today - timedelta(2)).isoformat(): True,
        # пропуск вчера
        today.isoformat(): True
    }
    assert habit.current_streak() == 1  # только сегодня

def test_best_streak(clean_data):
    habit = Habit(1, "Test")
    habit.records = {
        "2025-01-01": True,
        "2025-01-02": True,
        "2025-01-04": True,
        "2025-01-05": True,
        "2025-01-06": True
    }
    assert habit.best_streak() == 3  # с 4 по 6

def test_engine_add_remove(clean_data):
    engine = HabitEngine()
    h = engine.add_habit("Спорт")
    assert len(engine.habits) == 1
    engine.remove_habit(h.id)
    assert len(engine.habits) == 0

def test_engine_rename(clean_data):
    engine = HabitEngine()
    h = engine.add_habit("Чтение")
    engine.rename_habit(h.id, "Книги")
    assert engine.get_habit(h.id).name == "Книги"