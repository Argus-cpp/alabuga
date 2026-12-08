from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database import get_session
from app.infrastructure.models import DisciplineModel, TeacherModel, GroupModel

router = APIRouter(prefix="/catalog", tags=["catalog"])

class ItemCreate(BaseModel):
    name: str = None
    full_name: str = None

class DisciplineRead(BaseModel):
    id: int
    name: str
    model_config = {"from_attributes": True}

class TeacherRead(BaseModel):
    id: int
    full_name: str
    model_config = {"from_attributes": True}

class GroupRead(BaseModel):
    id: int
    name: str
    model_config = {"from_attributes": True}

@router.get("/disciplines", response_model=list[DisciplineRead])
async def get_disciplines(session: Annotated[AsyncSession, Depends(get_session)]):
    result = await session.execute(select(DisciplineModel))
    return result.scalars().all()

@router.post("/disciplines", response_model=DisciplineRead)
async def create_discipline(payload: ItemCreate, session: Annotated[AsyncSession, Depends(get_session)]):
    if not payload.name:
        raise HTTPException(400, "Name is required")
    item = DisciplineModel(name=payload.name)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item

@router.get("/teachers", response_model=list[TeacherRead])
async def get_teachers(session: Annotated[AsyncSession, Depends(get_session)]):
    result = await session.execute(select(TeacherModel))
    return result.scalars().all()

@router.post("/teachers", response_model=TeacherRead)
async def create_teacher(payload: ItemCreate, session: Annotated[AsyncSession, Depends(get_session)]):
    if not payload.full_name:
        raise HTTPException(400, "Full name is required")
    item = TeacherModel(full_name=payload.full_name)
    session.add(item)
    await session.commit()
    await session.refresh(item)
    return item

@router.delete("/disciplines/{item_id}", status_code=204)
async def delete_discipline(item_id: int, session: Annotated[AsyncSession, Depends(get_session)]):
    item = await session.get(DisciplineModel, item_id)
    if not item:
        raise HTTPException(404, "Discipline not found")
    await session.delete(item)
    await session.commit()


@router.delete("/teachers/{item_id}", status_code=204)
async def delete_teacher(item_id: int, session: Annotated[AsyncSession, Depends(get_session)]):
    item = await session.get(TeacherModel, item_id)
    if not item:
        raise HTTPException(404, "Teacher not found")
    await session.delete(item)
    await session.commit()

@router.get("/groups", response_model=list[GroupRead])
async def get_groups(session: Annotated[AsyncSession, Depends(get_session)]):
    result = await session.execute(select(GroupModel))
    return result.scalars().all()