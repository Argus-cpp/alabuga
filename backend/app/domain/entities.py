from dataclasses import dataclass
from datetime import date, time

@dataclass
class Group:
    id: int | None
    name: str

@dataclass
class Discipline:
    id: int | None
    name: str

@dataclass
class Teacher:
    id: int | None
    full_name: str

@dataclass
class Lesson:
    id: int | None
    group_id: int
    discipline_id: int
    teacher_id: int
    date: date
    start_time: time
    end_time: time
    room: str
    discipline_name: str | None = None
    teacher_name: str | None = None
    group_name: str | None = None

    def __post_init__(self):
        if self.start_time >= self.end_time:
            raise ValueError("Время начала должно быть раньше времени окончания")