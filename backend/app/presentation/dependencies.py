from app.infrastructure.database import get_session
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.application.use_cases import (
    CreateLessonUseCase,
    DeleteLessonUseCase,
    GetLessonUseCase,
    GetNearestLessonUseCase,
    GetScheduleUseCase,
    UpdateLessonUseCase,
)
from app.infrastructure.database import get_session
from app.infrastructure.repositories import SqlLessonRepository

from app.application.chat_use_case import ChatUseCase
from app.application.tools import ScheduleTools
from app.infrastructure.memory import InMemoryDialogStore

# Глобальный store — живёт в рамках процесса, как требует задание
_dialog_store = InMemoryDialogStore()

def get_lesson_repository(
    session: AsyncSession = Depends(get_session),
) -> SqlLessonRepository:
    return SqlLessonRepository(session)


def get_schedule_use_case(
    repo: SqlLessonRepository = Depends(get_lesson_repository),
) -> GetScheduleUseCase:
    return GetScheduleUseCase(repository=repo)


def get_nearest_use_case(
    repo: SqlLessonRepository = Depends(get_lesson_repository),
) -> GetNearestLessonUseCase:
    return GetNearestLessonUseCase(repository=repo)


def get_lesson_use_case(
    repo: SqlLessonRepository = Depends(get_lesson_repository),
) -> GetLessonUseCase:
    return GetLessonUseCase(repository=repo)


def get_create_use_case(
    repo: SqlLessonRepository = Depends(get_lesson_repository),
) -> CreateLessonUseCase:
    return CreateLessonUseCase(repository=repo)


def get_update_use_case(
    repo: SqlLessonRepository = Depends(get_lesson_repository),
) -> UpdateLessonUseCase:
    return UpdateLessonUseCase(repository=repo)


def get_delete_use_case(
    repo: SqlLessonRepository = Depends(get_lesson_repository),
) -> DeleteLessonUseCase:
    return DeleteLessonUseCase(repository=repo)

def get_dialog_store() -> InMemoryDialogStore:
    return _dialog_store


def get_schedule_tools(
    schedule_uc: GetScheduleUseCase = Depends(get_schedule_use_case),
    nearest_uc: GetNearestLessonUseCase = Depends(get_nearest_use_case),
    session: AsyncSession = Depends(get_session),
) -> ScheduleTools:
    return ScheduleTools(schedule_uc, nearest_uc, session)


def get_chat_use_case(
    store: InMemoryDialogStore = Depends(get_dialog_store),
    tools: ScheduleTools = Depends(get_schedule_tools),
) -> ChatUseCase:
    return ChatUseCase(store, tools)