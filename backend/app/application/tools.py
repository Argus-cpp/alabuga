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
    """Инструменты агента. Держат use cases и предоставляют методы для LLM."""

    def __init__(
        self,
        schedule_uc: GetScheduleUseCase,
        nearest_uc: GetNearestLessonUseCase,
    ):
        self._schedule_uc = schedule_uc
        self._nearest_uc = nearest_uc

    async def get_schedule(
        self, group_id: int, date_from: str, date_to: str | None = None
    ) -> str:
        """Получить расписание группы за период.

        Args:
            group_id: ID учебной группы.
            date_from: Дата начала: 'today', 'tomorrow' или YYYY-MM-DD.
            date_to: Дата окончания: 'today', 'tomorrow' или YYYY-MM-DD.
                     Если не указана, считается равной date_from.
        """
        base = date.today()
        try:
            start = _resolve_date(date_from, base)
            end = _resolve_date(date_to, base) if date_to else start
            lessons = await self._schedule_uc.execute(group_id, start, end)
        except ValueError as exc:
            return f"Ошибка: {exc}"

        if not lessons:
            return f"На {start.isoformat()} занятий нет."

        lines = [f"Расписание группы {group_id} на {start.isoformat()}:"]
        for l in lessons:
            lines.append(
                f"{l.start_time.strftime('%H:%M')}–{l.end_time.strftime('%H:%M')}, "
                f"{l.discipline_name or 'дисциплина'}, "
                f"преп. {l.teacher_name or '—'}, ауд. {l.room}"
            )
        return "\n".join(lines)

    async def get_nearest_lesson(self, group_id: int) -> str:
        """Найти ближайшее занятие группы от текущего момента.

        Args:
            group_id: ID учебной группы.
        """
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