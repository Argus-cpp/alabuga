import asyncio
from datetime import date, datetime

from app.infrastructure.database import async_session
from app.infrastructure.repositories import SqlLessonRepository


async def main():
    async with async_session() as session:
        repo = SqlLessonRepository(session)

        for group_id in (1, 2, 3):
            today = date.today()
            lessons = await repo.get_by_group_and_date_range(group_id, today, today)
            print(f"Группа {group_id}, сегодня: {len(lessons)} занятий")
            for lesson in lessons:
                print(f"  {lesson.start_time}-{lesson.end_time} {lesson.room}")

            next_lesson = await repo.get_next_lesson(group_id, datetime.now())
            print(f"  Ближайшее: {next_lesson}")


if __name__ == "__main__":
    asyncio.run(main())