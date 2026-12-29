from urllib.parse import uses_netloc
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from app.api.dependencies import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import UserRegister, UserResponse, UserLogin
from app.core.security import hash_password
from app.core.security import verify_password
from app.core.security import create_access_token

router=APIRouter()
@router.post(
     "/register",
    status_code=201,
    response_model=UserResponse
)
def register_user(
    user_data: UserRegister,
    db: Session = Depends(get_db)
):
    # 1. Check whether email already exists
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()
    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )
    # 2. Hash the password
    hashed_password = hash_password(user_data.password)

    # 3. Create ORM object
    new_user = User(
        name=user_data.name,
        email=user_data.email,
        age=user_data.age,
        hashed_password=hashed_password
    )
    # 4. Save user in database
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Email already registered"
        )

    return new_user
      

@router.post("/login")
def login_user(
    user_data:UserLogin,
    db:Session=Depends(get_db)
):
    # 1 Find user using email
    user=db.query(User).filter(
        User.email==user_data.email
    ).first()
    # 2. Check whether user exists
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )
    # 3. Verify password
    is_password_valid=verify_password(
        user_data.password,
        user.hashed_password
    )
    if not is_password_valid:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )
    access_token=create_access_token(
        data={"sub":str(user.id)}
    )

    # 4. Login successful
    return {
        "message": "Login successful",
        "user_id": user.id,
        "email": user.email,
        "access_token":access_token,
        "token_type":"bearer"
    }


@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user