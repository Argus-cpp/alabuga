from datetime import date, datetime, time, timedelta

import pytest

from app.application.ports import LessonRepository
from app.application.use_cases import (
    CreateLessonUseCase,
    DeleteLessonUseCase,
    GetNearestLessonUseCase,
    GetScheduleUseCase,
    UpdateLessonUseCase,
)
from app.domain.entities import Lesson


class FakeLessonRepository(LessonRepository):
    def __init__(self):
        self._lessons: dict[int, Lesson] = {}
        self._next_id = 1

    async def get_by_group_and_date_range(self, group_id, start, end):
        return [
            l for l in self._lessons.values()
            if l.group_id == group_id and start <= l.date <= end
        ]

    async def get_next_lesson(self, group_id, from_datetime):
        candidates = [
            l for l in self._lessons.values()
            if l.group_id == group_id
            and (l.date > from_datetime.date()
                 or (l.date == from_datetime.date() and l.start_time >= from_datetime.time()))
        ]
        return min(candidates, key=lambda l: (l.date, l.start_time), default=None)

    async def create(self, lesson):
        lesson.id = self._next_id
        self._next_id += 1
        self._lessons[lesson.id] = lesson
        return lesson

    async def update(self, lesson):
        self._lessons[lesson.id] = lesson
        return lesson

    async def delete(self, lesson_id):
        self._lessons.pop(lesson_id, None)

    async def get_by_id(self, lesson_id):
        return self._lessons.get(lesson_id)

def make_lesson(**overrides) -> Lesson:
    if "start_time" in overrides and "end_time" not in overrides:
        start = overrides["start_time"]
        # прибавляем 1.5 часа
        end_dt = (datetime.combine(date.today(), start) + timedelta(minutes=90)).time()
        overrides["end_time"] = end_dt
    defaults = dict(
        id=None,
        group_id=1,
        discipline_id=1,
        teacher_id=1,
        date=date(2026, 12, 8),
        start_time=time(9, 0),
        end_time=time(10, 30),
        room="А-301",
    )
    defaults.update(overrides)
    return Lesson(**defaults)


@pytest.mark.asyncio
async def test_get_schedule_returns_lessons_for_group():
    repo = FakeLessonRepository()
    await repo.create(make_lesson())
    await repo.create(make_lesson(group_id=2))
    use_case = GetScheduleUseCase(repository=repo)

    result = await use_case.execute(1, date(2026, 12, 1), date(2026, 12, 31))
    assert len(result) == 1
    assert result[0].group_id == 1


@pytest.mark.asyncio
async def test_get_schedule_raises_on_invalid_range():
    repo = FakeLessonRepository()
    use_case = GetScheduleUseCase(repository=repo)
    with pytest.raises(ValueError):
        await use_case.execute(1, date(2026, 12, 31), date(2026, 12, 1))


@pytest.mark.asyncio
async def test_create_lesson():
    repo = FakeLessonRepository()
    use_case = CreateLessonUseCase(repository=repo)
    created = await use_case.execute(make_lesson())
    assert created.id == 1


@pytest.mark.asyncio
async def test_update_lesson_not_found():
    repo = FakeLessonRepository()
    use_case = UpdateLessonUseCase(repository=repo)
    with pytest.raises(ValueError):
        await use_case.execute(make_lesson(id=999))


@pytest.mark.asyncio
async def test_delete_lesson_not_found():
    repo = FakeLessonRepository()
    use_case = DeleteLessonUseCase(repository=repo)
    with pytest.raises(ValueError):
        await use_case.execute(999)


@pytest.mark.asyncio
async def test_get_nearest_lesson():
    repo = FakeLessonRepository()
    await repo.create(make_lesson(date=date(2026, 12, 8), start_time=time(9, 0)))
    await repo.create(
        make_lesson(
            date=date(2026, 12, 8),
            start_time=time(12, 0),
            end_time=time(13, 30),
        )
    )
    use_case = GetNearestLessonUseCase(repository=repo)

    result = await use_case.execute(1, datetime(2026, 12, 8, 10, 0))
    assert result is not None
    assert result.start_time == time(12, 0)