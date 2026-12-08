from datetime import date, time
from pydantic import BaseModel, Field, model_validator


class LessonBase(BaseModel):
    group_id: int
    discipline_id: int
    teacher_id: int
    date: date
    start_time: time
    end_time: time
    room: str = Field(..., min_length=1, max_length=50)

    @model_validator(mode="after")
    def check_time_order(self):
        if self.start_time >= self.end_time:
            raise ValueError("Время начала должно быть раньше времени окончания")
        return self


class LessonCreate(LessonBase):
    pass


class LessonUpdate(LessonBase):
    pass


class LessonRead(LessonBase):
    id: int
    discipline_name: str | None = None
    teacher_name: str | None = None
    group_name: str | None = None

    model_config = {"from_attributes": True}


class ScheduleResponse(BaseModel):
    lessons: list[LessonRead]