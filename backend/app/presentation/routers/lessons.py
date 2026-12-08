from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.application.use_cases import (
    CreateLessonUseCase,
    DeleteLessonUseCase,
    GetLessonUseCase,
    GetNearestLessonUseCase,
    GetScheduleUseCase,
    UpdateLessonUseCase,
)
from app.domain.entities import Lesson
from app.presentation.dependencies import (
    get_create_use_case,
    get_delete_use_case,
    get_lesson_use_case,
    get_nearest_use_case,
    get_schedule_use_case,
    get_update_use_case,
)
from app.presentation.schemas import (
    LessonCreate,
    LessonRead,
    LessonUpdate,
    ScheduleResponse,
)

router = APIRouter(prefix="/lessons", tags=["lessons"])


def _to_http_error(exc: ValueError) -> HTTPException:
    msg = str(exc)
    if "не найдено" in msg:
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=msg)
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=msg)


@router.get("", response_model=ScheduleResponse)
async def get_schedule(
    date_from: date = Query(...),
    date_to: date = Query(...),
    group_id: int | None = Query(None),  # <-- Сделали опциональным
    use_case: GetScheduleUseCase = Depends(get_schedule_use_case),
):
    try:
        lessons = await use_case.execute(group_id, date_from, date_to)
    except ValueError as exc:
        raise _to_http_error(exc)
    return ScheduleResponse(lessons=[LessonRead.model_validate(l) for l in lessons])


@router.get("/nearest", response_model=LessonRead)
async def get_nearest(
    group_id: int = Query(..., gt=0),
    from_datetime: datetime | None = Query(None),
    use_case: GetNearestLessonUseCase = Depends(get_nearest_use_case),
):
    dt = from_datetime or datetime.now()
    lesson = await use_case.execute(group_id, dt)
    if lesson is None:
        raise HTTPException(status_code=404, detail="Ближайших занятий нет")
    return LessonRead.model_validate(lesson)


@router.get("/{lesson_id}", response_model=LessonRead)
async def get_lesson(
    lesson_id: int,
    use_case: GetLessonUseCase = Depends(get_lesson_use_case),
):
    try:
        lesson = await use_case.execute(lesson_id)
    except ValueError as exc:
        raise _to_http_error(exc)
    return LessonRead.model_validate(lesson)


@router.post("", response_model=LessonRead, status_code=201)
async def create_lesson(
    payload: LessonCreate,
    use_case: CreateLessonUseCase = Depends(get_create_use_case),
):
    lesson = Lesson(
        id=None,
        group_id=payload.group_id,
        discipline_id=payload.discipline_id,
        teacher_id=payload.teacher_id,
        date=payload.date,
        start_time=payload.start_time,
        end_time=payload.end_time,
        room=payload.room,
    )
    try:
        created = await use_case.execute(lesson)
    except ValueError as exc:
        raise _to_http_error(exc)
    return LessonRead.model_validate(created)


@router.put("/{lesson_id}", response_model=LessonRead)
async def update_lesson(
    lesson_id: int,
    payload: LessonUpdate,
    use_case: UpdateLessonUseCase = Depends(get_update_use_case),
):
    lesson = Lesson(
        id=lesson_id,
        group_id=payload.group_id,
        discipline_id=payload.discipline_id,
        teacher_id=payload.teacher_id,
        date=payload.date,
        start_time=payload.start_time,
        end_time=payload.end_time,
        room=payload.room,
    )
    try:
        updated = await use_case.execute(lesson)
    except ValueError as exc:
        raise _to_http_error(exc)
    return LessonRead.model_validate(updated)


@router.delete("/{lesson_id}", status_code=204)
async def delete_lesson(
    lesson_id: int,
    use_case: DeleteLessonUseCase = Depends(get_delete_use_case),
):
    try:
        await use_case.execute(lesson_id)
    except ValueError as exc:
        raise _to_http_error(exc)