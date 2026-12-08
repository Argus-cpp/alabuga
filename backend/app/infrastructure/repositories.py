from datetime import date, datetime

from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.ports import LessonRepository
from app.domain.entities import Lesson
from app.infrastructure.models import LessonModel


class SqlLessonRepository(LessonRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_group_and_date_range(
            self, group_id: int | None, start: date, end: date
    ) -> list[Lesson]:
        stmt = select(LessonModel).where(
            LessonModel.date >= start,
            LessonModel.date <= end,
        )
        if group_id is not None:
            stmt = stmt.where(LessonModel.group_id == group_id)

        stmt = stmt.order_by(LessonModel.date, LessonModel.start_time)
        result = await self._session.execute(stmt)
        return [self._to_entity(m) for m in result.scalars().all()]

    async def get_next_lesson(
        self, group_id: int, from_datetime: datetime
    ) -> Lesson | None:
        from_date = from_datetime.date()
        from_time = from_datetime.time()

        stmt = (
            select(LessonModel)
            .where(
                LessonModel.group_id == group_id,
                or_(
                    LessonModel.date > from_date,
                    and_(
                        LessonModel.date == from_date,
                        LessonModel.start_time >= from_time,
                    ),
                ),
            )
            .order_by(LessonModel.date, LessonModel.start_time)
            .limit(1)
        )
        result = await self._session.execute(stmt)
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def create(self, lesson: Lesson) -> Lesson:
        model = LessonModel(
            group_id=lesson.group_id,
            discipline_id=lesson.discipline_id,
            teacher_id=lesson.teacher_id,
            date=lesson.date,
            start_time=lesson.start_time,
            end_time=lesson.end_time,
            room=lesson.room,
        )
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def update(self, lesson: Lesson) -> Lesson:
        if lesson.id is None:
            raise ValueError("Нельзя обновить занятие без id")

        model = await self._session.get(LessonModel, lesson.id)
        if model is None:
            raise ValueError(f"Занятие с id={lesson.id} не найдено")

        model.group_id = lesson.group_id
        model.discipline_id = lesson.discipline_id
        model.teacher_id = lesson.teacher_id
        model.date = lesson.date
        model.start_time = lesson.start_time
        model.end_time = lesson.end_time
        model.room = lesson.room

        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def delete(self, lesson_id: int) -> None:
        model = await self._session.get(LessonModel, lesson_id)
        if model is None:
            raise ValueError(f"Занятие с id={lesson_id} не найдено")
        await self._session.delete(model)
        await self._session.commit()

    async def get_by_id(self, lesson_id: int) -> Lesson | None:
        model = await self._session.get(LessonModel, lesson_id)
        return self._to_entity(model) if model else None

    def _to_entity(self, model: LessonModel) -> Lesson:
        return Lesson(
            id=model.id,
            group_id=model.group_id,
            discipline_id=model.discipline_id,
            teacher_id=model.teacher_id,
            date=model.date,
            start_time=model.start_time,
            end_time=model.end_time,
            room=model.room,
            discipline_name=model.discipline.name if model.discipline else None,
            teacher_name=model.teacher.full_name if model.teacher else None,
            group_name=model.group.name if model.group else None,
        )