import pytest
from datetime import date, time
from app.domain.entities import Lesson

def test_lesson_invalid_time():
    with pytest.raises(ValueError):
        Lesson(
            id=None, group_id=1, discipline_id=1, teacher_id=1,
            date=date(2026, 12, 8), start_time=time(10, 0),
            end_time=time(9, 0), room="A-1"
        )