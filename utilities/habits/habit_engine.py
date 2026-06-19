import json
import os
from datetime import datetime, date, timedelta

DATA_FILE = "habits_data.json"

class Habit:
    def __init__(self, habit_id, name, created=None, records=None):
        self.id = habit_id
        self.name = name
        self.created = created or date.today().isoformat()
        self.records = records or {}   # {"YYYY-MM-DD": True/False} (True = выполнено)

    def mark_today(self, done=True):
        today = date.today().isoformat()
        if today in self.records:
            raise ValueError("Привычка уже отмечена сегодня")
        self.records[today] = done

    def current_streak(self):
        """Текущая серия дней подряд с выполненной отметкой (начиная с сегодня)."""
        today = date.today()
        streak = 0
        d = today
        while True:
            key = d.isoformat()
            if self.records.get(key, False) == True:
                streak += 1
                d -= timedelta(days=1)
            else:
                break
        return streak

    def best_streak(self):
        """Лучшая серия за всё время."""
        max_streak = 0
        current = 0
        sorted_dates = sorted(self.records.keys())
        for i, d_str in enumerate(sorted_dates):
            if self.records[d_str]:  # выполнено
                if i == 0:
                    current = 1
                else:
                    prev = date.fromisoformat(sorted_dates[i-1])
                    curr = date.fromisoformat(d_str)
                    if (curr - prev).days == 1:
                        current += 1
                    else:
                        current = 1
                max_streak = max(max_streak, current)
            else:
                current = 0
        return max_streak

    def to_dict(self):
        return {"id": self.id, "name": self.name, "created": self.created, "records": self.records}

    @classmethod
    def from_dict(cls, d):
        return cls(d["id"], d["name"], d["created"], d["records"])


class HabitEngine:
    def __init__(self):
        self.habits = []
        self.load()

    def load(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.habits = [Habit.from_dict(item) for item in data]
        else:
            self.habits = []

    def save(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([h.to_dict() for h in self.habits], f, ensure_ascii=False, indent=2)

    def add_habit(self, name):
        # Простейшая генерация id по времени
        habit_id = datetime.now().timestamp()
        habit = Habit(habit_id, name)
        self.habits.append(habit)
        self.save()
        return habit

    def remove_habit(self, habit_id):
        self.habits = [h for h in self.habits if h.id != habit_id]
        self.save()

    def get_habit(self, habit_id):
        for h in self.habits:
            if h.id == habit_id:
                return h
        return None

    def rename_habit(self, habit_id, new_name):
        habit = self.get_habit(habit_id)
        if habit:
            habit.name = new_name
            self.save()

    def mark_habit(self, habit_id, done=True):
        habit = self.get_habit(habit_id)
        if habit:
            habit.mark_today(done)
            self.save()

    def export_data(self, filepath):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump([h.to_dict() for h in self.habits], f, ensure_ascii=False, indent=2)

    def import_data(self, filepath):
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        # Заменяем текущие данные импортированными (можно добавить проверки)
        self.habits = [Habit.from_dict(item) for item in data]
        self.save()