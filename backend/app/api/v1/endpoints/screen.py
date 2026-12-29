
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.api.dependencies import get_current_user

from app.db.session import get_db
from app.models.screens import Screen
from app.models.theatres import Theatre
from app.models.user import User
from app.schemas.screen import (
    ScreenCreate,
    ScreenUpdate,
    ScreenResponse,
)
router=APIRouter()

@router.post(
    "/",
    response_model=ScreenResponse,
    status_code=status.HTTP_201_CREATED
)
def create_screen(
    screen_data: ScreenCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    theatre = db.execute(
        select(Theatre).where(
            Theatre.id == screen_data.theatre_id,
            Theatre.created_by_id == current_user.id
        )
    ).scalar_one_or_none()

    if theatre is None:
        raise HTTPException(
            status_code=404,
            detail="Theatre not found"
        )

    new_screen = Screen(**screen_data.model_dump())

    db.add(new_screen)
    db.commit()
    db.refresh(new_screen)

    return new_screen






@router.get("/{screen_id}", response_model=ScreenResponse)
def get_screen(
    screen_id: int,
    db: Session = Depends(get_db)
):
    screen = db.get(Screen, screen_id)

    if screen is None:
        raise HTTPException(404, "Screen not found")

    return screen



@router.patch("/{screen_id}", response_model=ScreenResponse)
def update_screen(
    screen_id: int,
    screen_data: ScreenUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = (
        select(Screen)
        .join(Theatre)
        .where(
            Screen.id == screen_id,
            Theatre.created_by_id == current_user.id
        )
    )

    screen = db.execute(statement).scalar_one_or_none()

    if screen is None:
        raise HTTPException(404, "Screen not found")

    update_data = screen_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(screen, field, value)

    db.commit()
    db.refresh(screen)

    return screen



@router.delete("/{screen_id}", status_code=204)
def delete_screen(
    screen_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = (
        select(Screen)
        .join(Theatre)
        .where(
            Screen.id == screen_id,
            Theatre.created_by_id == current_user.id
        )
    )

    screen = db.execute(statement).scalar_one_or_none()

    if screen is None:
        raise HTTPException(404, "Screen not found")

    db.delete(screen)
    db.commit()

    return None
