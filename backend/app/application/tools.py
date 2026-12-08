from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.infrastructure.models import GroupModel
from datetime import date, datetime, timedelta

from app.application.use_cases import GetNearestLessonUseCase, GetScheduleUseCase

def _resolve_date(value: str, base: date) -> date:
    """Преобразовать 'today'/'tomorrow'/ISO-дату в date."""
    v = value.strip().lower()
    if v in ("today", "сегодня"):
        return base
    if v in ("tomorrow", "завтра"):
        return base + timedelta(days=1)
    if v in ("yesterday", "вчера"):
        return base - timedelta(days=1)
    return date.fromisoformat(value)


class ScheduleTools:
    def __init__(self, schedule_uc, nearest_uc, session: AsyncSession):
        self._schedule_uc = schedule_uc
        self._nearest_uc = nearest_uc
        self._session = session

    async def _resolve_group_id(self, group_identifier: int | str) -> int | None:
        """Превращает название группы (например, 'ИУ7-11Б') в её ID из БД."""
        if isinstance(group_identifier, int):
            return group_identifier

        # Если передали строку, ищем в БД по имени (без учета регистра)
        stmt = select(GroupModel).where(GroupModel.name.ilike(f"%{group_identifier}%"))
        result = await self._session.execute(stmt)
        group = result.scalars().first()
        return group.id if group else None

    async def get_schedule(
            self, group_identifier: int | str, date_from: str, date_to: str | None = None
    ) -> str:
        """Получить расписание группы за период.

        Args:
            group_identifier: ID группы (число) или её название (например, 'ИУ7-11Б').
            date_from: Дата начала: 'today', 'tomorrow' или YYYY-MM-DD.
            date_to: Дата окончания.
        """
        group_id = await self._resolve_group_id(group_identifier)
        if group_id is None:
            return f"Ошибка: Группа '{group_identifier}' не найдена в базе данных."

        base = date.today()
        try:
            start = _resolve_date(date_from, base)
            end = _resolve_date(date_to, base) if date_to else start
            lessons = await self._schedule_uc.execute(group_id, start, end)
        except ValueError as exc:
            return f"Ошибка: {exc}"

        if not lessons:
            return f"На {start.isoformat()} занятий нет."

        lines = [f"Расписание группы {group_identifier} на {start.isoformat()}:"]
        for l in lessons:
            lines.append(
                f"{l.start_time.strftime('%H:%M')}–{l.end_time.strftime('%H:%M')}, "
                f"{l.discipline_name or 'дисциплина'}, "
                f"преп. {l.teacher_name or '—'}, ауд. {l.room}"
            )
        return "\n".join(lines)

    # То же самое нужно сделать для get_nearest_lesson
    async def get_nearest_lesson(self, group_identifier: int | str) -> str:
        group_id = await self._resolve_group_id(group_identifier)
        if group_id is None:
            return f"Ошибка: Группа '{group_identifier}' не найдена."

        try:
            lesson = await self._nearest_uc.execute(group_id, datetime.now())
        except ValueError as exc:
            return f"Ошибка: {exc}"

        if lesson is None:
            return "Ближайших занятий нет."

        return (
            f"Ближайшее занятие: {lesson.date} в "
            f"{lesson.start_time.strftime('%H:%M')}–{lesson.end_time.strftime('%H:%M')}, "
            f"{lesson.discipline_name or 'дисциплина'}, "
            f"преп. {lesson.teacher_name or '—'}, ауд. {lesson.room}"
        )

    async def get_groups(self) -> str:
        """Получить список всех доступных учебных групп с их ID."""
        result = await self._session.execute(select(GroupModel))
        groups = result.scalars().all()
        if not groups:
            return "Список групп пуст."

        lines = ["Доступные группы:"]
        for g in groups:
            lines.append(f"ID {g.id}: {g.name}")
        return "\n".join(lines)