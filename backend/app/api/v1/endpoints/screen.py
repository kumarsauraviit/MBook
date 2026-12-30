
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
from app.models.seats import Seat

router=APIRouter()
import string 



@router.post(
    "/add",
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

    # Create screen first
    new_screen = Screen(
        **screen_data.model_dump()
    )

    db.add(new_screen)
    db.flush()  # Generate screen ID without committing

    # Generate physical seats
    seats = []

    for i in range(screen_data.total_seats):
        row_index = i // 10
        seat_number = (i % 10) + 1
        row_label = string.ascii_uppercase[row_index]

        seats.append(
            Seat(
                screen_id=new_screen.id,
                row_label=row_label,
                seat_number=seat_number,
                seat_type="REGULAR",
                is_active=True
            )
        )

    db.add_all(seats)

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


@router.patch(
    "/{screen_id}/status",
    status_code=status.HTTP_204_NO_CONTENT
)
def change_status(
    screen_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    screen = db.execute(
        select(Screen)
        .join(Theatre, Screen.theatre_id == Theatre.id)
        .where(
            Screen.id == screen_id,
            Theatre.created_by_id == current_user.id
        )
    ).scalar_one_or_none()

    if screen is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not authorized to change this screen's status"
        )

    screen.is_active = not screen.is_active

    db.commit()

    return

@router.get(
    "/{screen_id}/status",
    status_code=status.HTTP_200_OK
)
def get_status(
    screen_id: int,
    db: Session = Depends(get_db),
):
    screen = db.execute(
        select(Screen).where(
            Screen.id == screen_id
        )
    ).scalar_one_or_none()

    if screen is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No such screen exists"
        )

    return {"status": screen.is_active}