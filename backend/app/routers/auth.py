from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas import AuthOut, LoginIn, RegisterIn
from ..services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=AuthOut, status_code=201)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    user, token = auth_service.register(db, data.name, data.email, data.password)
    return {"access_token": token, "user": user}


@router.post("/login", response_model=AuthOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    user, token = auth_service.login(db, data.email, data.password)
    return {"access_token": token, "user": user}
