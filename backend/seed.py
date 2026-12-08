import asyncio
from datetime import date, time, timedelta

from sqlalchemy import select

from app.infrastructure.database import async_session
from app.infrastructure.models import (
    GroupModel,
    DisciplineModel,
    TeacherModel,
    LessonModel,
)


async def get_or_create(session, model, defaults=None, **kwargs):
    """Вернуть существующую запись или создать новую (идемпотентно)."""
    stmt = select(model).filter_by(**kwargs)
    result = await session.execute(stmt)
    obj = result.scalar_one_or_none()
    if obj is not None:
        return obj
    obj = model(**{**kwargs, **(defaults or {})})
    session.add(obj)
    await session.flush()
    return obj


async def seed() -> None:
    async with async_session() as session:
        # --- Группы ---
        groups = {}
        for name in ["ИУ7-11Б", "ИУ7-12Б", "ИУ7-13Б"]:
            groups[name] = await get_or_create(session, GroupModel, name=name)

        # --- Дисциплины ---
        disciplines = {}
        for name in [
            "Математический анализ",
            "Программирование на Python",
            "Базы данных",
            "Архитектура компьютеров",
            "Физика",
            "Иностранный язык",
        ]:
            disciplines[name] = await get_or_create(session, DisciplineModel, name=name)

        # --- Преподаватели ---
        teachers = {}
        for full_name in [
            "Иванов Иван Иванович",
            "Петрова Анна Сергеевна",
            "Сидоров Пётр Алексеевич",
            "Кузнецова Мария Викторовна",
        ]:
            teachers[full_name] = await get_or_create(
                session, TeacherModel, full_name=full_name
            )

        await session.commit()

        # --- Занятия на текущую неделю ---
        # Берём понедельник текущей недели как точку отсчёта
        today = date.today()
        monday = today - timedelta(days=today.weekday())

        # Шаблон: (день от понедельника, start, end, дисциплина, преподаватель, аудитория)
        template = [
            # Понедельник
            (0, time(9, 0), time(10, 30), "Математический анализ", "Иванов Иван Иванович", "А-301"),
            (0, time(10, 45), time(12, 15), "Программирование на Python", "Петрова Анна Сергеевна", "Б-204"),
            # Вторник
            (1, time(9, 0), time(10, 30), "Базы данных", "Сидоров Пётр Алексеевич", "В-105"),
            (1, time(12, 30), time(14, 0), "Физика", "Кузнецова Мария Викторовна", "Г-410"),
            # Среда
            (2, time(9, 0), time(10, 30), "Архитектура компьютеров", "Сидоров Пётр Алексеевич", "В-105"),
            (2, time(10, 45), time(12, 15), "Иностранный язык", "Петрова Анна Сергеевна", "Д-201"),
            # Четверг
            (3, time(9, 0), time(10, 30), "Математический анализ", "Иванов Иван Иванович", "А-301"),
            (3, time(12, 30), time(14, 0), "Программирование на Python", "Петрова Анна Сергеевна", "Б-204"),
            # Пятница
            (4, time(9, 0), time(10, 30), "Базы данных", "Сидоров Пётр Алексеевич", "В-105"),
        ]

        # Засеиваем для каждой группы (кроме, может быть, последней — для разнообразия)
        for group_name, group in groups.items():
            # Для ИУ7-13Б сделаем смещённое расписание (например, без понедельника)
            tpl = template if group_name != "ИУ7-13Б" else template[2:]

            for offset, start, end, disc_name, teacher_name, room in tpl:
                lesson_date = monday + timedelta(days=offset)
                # Проверяем, нет ли уже такого занятия (идемпотентность)
                stmt = select(LessonModel).filter_by(
                    group_id=group.id,
                    date=lesson_date,
                    start_time=start,
                )
                existing = (await session.execute(stmt)).scalar_one_or_none()
                if existing is not None:
                    continue

                session.add(
                    LessonModel(
                        group_id=group.id,
                        discipline_id=disciplines[disc_name].id,
                        teacher_id=teachers[teacher_name].id,
                        date=lesson_date,
                        start_time=start,
                        end_time=end,
                        room=room,
                    )
                )

        await session.commit()
        print("Seed завершён: группы, дисциплины, преподаватели, занятия.")


if __name__ == "__main__":
    asyncio.run(seed())