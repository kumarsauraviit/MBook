from app.api.dependencies import get_current_user
from app.db.session import get_db
from sqlalchemy import select, func
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.theatre import TheatreResponse, TheatreCreate, TheatreUpdate
from app.models.user import User
from app.models.theatres import Theatre
from app.models.screens import Screen
from app.schemas.screen import (
    ScreenResponse,
)
router=APIRouter()
@router.post("/add",response_model=TheatreResponse,status_code=201)
def create_theatre(
    threatre_data:TheatreCreate,
    current_user: User = Depends(get_current_user),
    db:Session=Depends(get_db)
):  
    new_theatre=Theatre(
        **threatre_data.model_dump(),
         created_by_id=current_user.id
        )
    db.add(new_theatre)
    db.commit()
    db.refresh(new_theatre)
    return new_theatre



@router.get(
    "/theatres/{theatre_id}/screens",
    response_model=list[ScreenResponse]
)
def get_theatre_screens(
    theatre_id: int,
    db: Session = Depends(get_db)
):
    statement = select(Screen).where(
        Screen.theatre_id == theatre_id
    )

    return db.execute(statement).scalars().all()
@router.get("/{theatre_id}",response_model=TheatreResponse)
def get_theatre_by_id(
    theatre_id:int,
    db:Session=Depends(get_db),
):  
    statement = select(Theatre).where(
        Theatre.id == theatre_id,
    )
    theatre = db.execute(statement).scalar_one_or_none()
    if theatre is None:
        raise HTTPException(
            status_code=404,
            detail="Theatre not found"
        )

    return theatre
   

@router.delete("/{theatre_id}", status_code=204)
def delete_theatre(
    theatre_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = select(Theatre).where(
        Theatre.id == theatre_id,
        Theatre.created_by_id == current_user.id
    )
    theatre = db.execute(statement).scalar_one_or_none()
    if theatre is None:
        raise HTTPException(
            status_code=404,
            detail="Theatre not found"
        )

    db.delete(theatre)
    db.commit()
   
@router.patch("/{theatre_id}",response_model=TheatreResponse)
def update_theatre(
    theatre_id:int,
    theatre_data: TheatreUpdate,
    db:Session=Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    statement = select(Theatre).where(
        Theatre.id == theatre_id,
        Theatre.created_by_id == current_user.id,
    )
    theatre = db.execute(statement).scalar_one_or_none()
    if theatre is None:
        raise HTTPException(
            status_code=404,
            detail="Theatre not found"
        )
    update_data = theatre_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(theatre, field, value)
    
    db.commit()
    db.refresh(theatre)
    return theatre