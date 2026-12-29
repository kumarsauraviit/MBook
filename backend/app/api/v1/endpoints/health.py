from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi import APIRouter
from app.db.session import get_db
router=APIRouter()


@router.get("/health/database")
def database_health(db:Session=Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status": "success",
            "message": "Database connection successful",
            "database":"connected"
        }
    except SQLAlchemyError as e:
        print("DATABASE ERROR:", repr(e))

        raise HTTPException(
            status_code=503,
            detail={
                "status":"error",
                "message":"Database connection failed"
            }
        )

@router.get("/health/live")
async def liveness_check():

    return {
        "status": "success",
        "message": "Application is alive",
        "data": {
            "alive": True
        }
    }

@router.get("/health/ready")
async def readiness_check():

    database_status = True  # Temporary simulation

    if not database_status:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "error",
                "message": "Application is not ready",
                "database": "disconnected"
            }
        )

    return {
        "status": "success",
        "message": "Application is ready",
        "data": {
            "database": "connected"
        }
    }