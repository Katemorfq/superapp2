import pytest
from utilities.schedule.models import Lesson, ScheduleEngine, DATA_FILE

@pytest.fixture
def engine():
    # очищаем данные
    import os
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)
    eng = ScheduleEngine()
    yield eng
    if os.path.exists(DATA_FILE):
        os.remove(DATA_FILE)

def test_add_lesson(engine):
    lesson = Lesson(day=0, start="09:00", end="10:30", name="Математика")
    engine.add_lesson(lesson)
    assert len(engine.lessons) == 1

def test_overlap_error(engine):
    l1 = Lesson(day=0, start="09:00", end="10:30", name="A")
    engine.add_lesson(l1)
    l2 = Lesson(day=0, start="10:00", end="11:00", name="B")
    with pytest.raises(ValueError):
        engine.add_lesson(l2)

def test_no_overlap_allowed(engine):
    l1 = Lesson(day=0, start="09:00", end="10:00", name="A")
    engine.add_lesson(l1)
    l2 = Lesson(day=0, start="10:00", end="11:00", name="B")
    engine.add_lesson(l2)  # не должно быть ошибки
    assert len(engine.lessons) == 2

def test_invalid_time(engine):
    lesson = Lesson(day=0, start="10:00", end="09:00", name="Err")
    with pytest.raises(ValueError):
        engine.add_lesson(lesson)

def test_delete_lesson(engine):
    l = Lesson(day=0, start="09:00", end="10:00", name="A")
    engine.add_lesson(l)
    engine.delete_lesson(l.id)
    assert len(engine.lessons) == 0