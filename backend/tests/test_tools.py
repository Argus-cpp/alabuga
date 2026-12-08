from datetime import date, datetime, time, timedelta

import pytest

from app.application.ports import LessonRepository
from app.application.tools import ScheduleTools
from app.application.use_cases import GetNearestLessonUseCase, GetScheduleUseCase
from app.domain.entities import Lesson


class FakeLessonRepository(LessonRepository):
    """Минимальный фейк: возвращает заранее заданные занятия."""

    def __init__(self, lessons: list[Lesson] | None = None):
        self.lessons = lessons or []

    async def get_by_group_and_date_range(self, group_id, start, end):
        return [
            l for l in self.lessons
            if l.group_id == group_id and start <= l.date <= end
        ]

    async def get_next_lesson(self, group_id, from_datetime):
        candidates = [
            l for l in self.lessons
            if l.group_id == group_id
            and (
                l.date > from_datetime.date()
                or (
                    l.date == from_datetime.date()
                    and l.start_time >= from_datetime.time()
                )
            )
        ]
        return min(candidates, key=lambda l: (l.date, l.start_time), default=None)

    async def create(self, lesson): return lesson
    async def update(self, lesson): return lesson
    async def delete(self, lesson_id): return None
    async def get_by_id(self, lesson_id): return None


def make_lesson(**overrides) -> Lesson:
    defaults = dict(
        id=1,
        group_id=1,
        discipline_id=1,
        teacher_id=1,
        date=date(2026, 12, 9),
        start_time=time(9, 0),
        end_time=time(10, 30),
        room="В-105",
        discipline_name="Архитектура компьютеров",
        teacher_name="Сидоров Пётр Алексеевич",
    )
    defaults.update(overrides)
    return Lesson(**defaults)


def make_tools(repo: FakeLessonRepository) -> ScheduleTools:
    return ScheduleTools(
        schedule_uc=GetScheduleUseCase(repository=repo),
        nearest_uc=GetNearestLessonUseCase(repository=repo),
        session=None,  # <-- ДОБАВЛЕНО: заглушка для сессии БД, так как в тестах мы используем ID напрямую
    )


@pytest.mark.asyncio
async def test_get_schedule_returns_formatted_lessons():
    repo = FakeLessonRepository([make_lesson()])
    tools = make_tools(repo)

    # 'tomorrow' относительно сегодня — подставим дату явно, чтобы тест не зависел от календаря
    tomorrow_iso = (date.today() + timedelta(days=1)).isoformat()
    result = await tools.get_schedule(1, tomorrow_iso)

    assert "09:00" in result
    assert "10:30" in result
    assert "В-105" in result
    assert "Архитектура компьютеров" in result
    assert "Сидоров" in result


@pytest.mark.asyncio
async def test_get_schedule_accepts_tomorrow():
    tomorrow = date.today() + timedelta(days=1)
    repo = FakeLessonRepository([make_lesson(date=tomorrow)])
    tools = make_tools(repo)

    result = await tools.get_schedule(1, "tomorrow")

    assert tomorrow.isoformat() in result
    assert "В-105" in result


@pytest.mark.asyncio
async def test_get_schedule_empty_returns_message():
    repo = FakeLessonRepository([])
    tools = make_tools(repo)

    result = await tools.get_schedule(1, "tomorrow")

    assert "занятий нет" in result


@pytest.mark.asyncio
async def test_get_schedule_invalid_date_returns_error():
    repo = FakeLessonRepository([])
    tools = make_tools(repo)

    result = await tools.get_schedule(1, "not-a-date")

    assert result.startswith("Ошибка")


@pytest.mark.asyncio
async def test_get_nearest_lesson_returns_lesson():
    future = datetime.now() + timedelta(days=1)
    repo = FakeLessonRepository([make_lesson(date=future.date())])
    tools = make_tools(repo)

    result = await tools.get_nearest_lesson(1)

    assert "Ближайшее занятие" in result
    assert "В-105" in result
    assert "Архитектура компьютеров" in result


@pytest.mark.asyncio
async def test_get_nearest_lesson_none_returns_message():
    repo = FakeLessonRepository([])
    tools = make_tools(repo)

    result = await tools.get_nearest_lesson(1)

    assert "Ближайших занятий нет" in result
