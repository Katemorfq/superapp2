import json
import os
from datetime import datetime

DATA_FILE = "schedule_data.json"

class Lesson:
    def __init__(self, day, start, end, name="", type_="Лекция", room="", id=None):
        self.id = id if id else datetime.now().timestamp()
        self.day = day               # 0=Пн, 1=Вт, ... 6=Вс
        self.start = start           # строка "HH:MM"
        self.end = end
        self.name = name
        self.type = type_
        self.room = room

    def duration_minutes(self):
        fmt = "%H:%M"
        t1 = datetime.strptime(self.start, fmt)
        t2 = datetime.strptime(self.end, fmt)
        delta = (t2 - t1).seconds // 60
        return delta

    def overlaps(self, other):
        if self.day != other.day:
            return False
        fmt = "%H:%M"
        s1 = datetime.strptime(self.start, fmt)
        e1 = datetime.strptime(self.end, fmt)
        s2 = datetime.strptime(other.start, fmt)
        e2 = datetime.strptime(other.end, fmt)
        return s1 < e2 and s2 < e1

    def to_dict(self):
        return {
            "id": self.id,
            "day": self.day,
            "start": self.start,
            "end": self.end,
            "name": self.name,
            "type": self.type,
            "room": self.room
        }

    @staticmethod
    def from_dict(d):
        return Lesson(
            day=d["day"], start=d["start"], end=d["end"],
            name=d["name"], type_=d["type"], room=d["room"],
            id=d.get("id")
        )

class Storage:
    @staticmethod
    def load():
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return [Lesson.from_dict(item) for item in data]
        return []

    @staticmethod
    def save(lessons):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([l.to_dict() for l in lessons], f, ensure_ascii=False, indent=2)

class ScheduleEngine:
    def __init__(self):
        self.lessons = Storage.load()

    def add_lesson(self, lesson):
        # Валидация: начало < конец
        if lesson.start >= lesson.end:
            raise ValueError("Время начала должно быть раньше времени окончания")
        # Проверка пересечений в тот же день
        for existing in self.lessons:
            if existing.id == lesson.id:
                continue
            if existing.overlaps(lesson):
                raise ValueError("Занятие пересекается с существующим")
        self.lessons.append(lesson)
        self.save()

    def update_lesson(self, updated):
        self.delete_lesson(updated.id)
        self.add_lesson(updated)

    def delete_lesson(self, lesson_id):
        self.lessons = [l for l in self.lessons if l.id != lesson_id]
        self.save()

    def save(self):
        Storage.save(self.lessons)

    def get_lessons_for_day(self, day):
        return [l for l in self.lessons if l.day == day]

    def get_next_lesson(self):
        now = datetime.now()
        current_day = now.weekday()  # 0-Пн, 6-Вс
        current_time = now.strftime("%H:%M")
        today_lessons = self.get_lessons_for_day(current_day)
        # Сортируем по началу
        today_lessons.sort(key=lambda l: l.start)
        for lesson in today_lessons:
            if lesson.start > current_time:
                return lesson
        # Ищем в следующих днях
        for offset in range(1, 8):
            day = (current_day + offset) % 7
            lessons = self.get_lessons_for_day(day)
            if lessons:
                lessons.sort(key=lambda l: l.start)
                return lessons[0]
        return None