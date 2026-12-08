from datetime import date, datetime
from dataclasses import dataclass
from app.infrastructure.models import DisciplineModel, TeacherModel
from sqlalchemy import select

from app.application.ports import LessonRepository
from app.domain.entities import Lesson


@dataclass
class GetScheduleUseCase:
    repository: LessonRepository

    async def execute(self, group_id: int, start: date, end: date) -> list[Lesson]:
        if start > end:
            raise ValueError("Дата начала не может быть позже даты окончания")
        return await self.repository.get_by_group_and_date_range(group_id, start, end)


@dataclass
class GetNearestLessonUseCase:
    repository: LessonRepository

    async def execute(self, group_id: int, from_datetime: datetime) -> Lesson | None:
        return await self.repository.get_next_lesson(group_id, from_datetime)


@dataclass
class GetLessonUseCase:
    repository: LessonRepository

    async def execute(self, lesson_id: int) -> Lesson:
        lesson = await self.repository.get_by_id(lesson_id)
        if lesson is None:
            raise ValueError(f"Занятие с id={lesson_id} не найдено")
        return lesson


@dataclass
class CreateLessonUseCase:
    repository: LessonRepository

    async def execute(self, lesson: Lesson) -> Lesson:
        # Доменная валидация времени уже в Lesson.__post_init__
        return await self.repository.create(lesson)


@dataclass
class UpdateLessonUseCase:
    repository: LessonRepository

    async def execute(self, lesson: Lesson) -> Lesson:
        if lesson.id is None:
            raise ValueError("Нельзя обновить занятие без id")
        # Проверяем, что занятие существует
        existing = await self.repository.get_by_id(lesson.id)
        if existing is None:
            raise ValueError(f"Занятие с id={lesson.id} не найдено")
        return await self.repository.update(lesson)


@dataclass
class DeleteLessonUseCase:
    repository: LessonRepository

    async def execute(self, lesson_id: int) -> None:
        existing = await self.repository.get_by_id(lesson_id)
        if existing is None:
            raise ValueError(f"Занятие с id={lesson_id} не найдено")
        await self.repository.delete(lesson_id)