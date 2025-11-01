from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr, ConfigDict
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String
from database import Base, get_db
from auth import get_current_user
from auth import User as AuthUser

router = APIRouter(
    prefix="/subscribers",
    tags=["Subscribers"]
)
class Subscriber(Base):
    __tablename__ = 'subscribers'
    id = Column(Integer(), primary_key=True, index=True)
    email = Column(String(), unique=True, index=True, nullable=False)

# API request/response data models using Pydantic
class SubscriberCreate(BaseModel):
    email: EmailStr

class SubscriberResponse(BaseModel):
    id: int
    email: EmailStr
    model_config = ConfigDict(from_attributes=True)


# --- 4. Endpoints (Path Operations) ---
@router.post(
    "/", 
    response_model=SubscriberResponse, 
    status_code=status.HTTP_201_CREATED
)
async def create_subscriber(subscriber: SubscriberCreate, db: Session = Depends(get_db)):
    db_subscriber = db.query(Subscriber).filter(Subscriber.email == subscriber.email).first()
    if db_subscriber:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already subscribed."
        )
    
    new_db_subscriber = Subscriber(email=subscriber.email)
    db.add(new_db_subscriber)
    db.commit()
    db.refresh(new_db_subscriber)
    return new_db_subscriber


@router.get(
    "/", 
    response_model=List[SubscriberResponse]
)
async def get_all_subscribers(
    db: Session = Depends(get_db),
    current_user: AuthUser = Depends(get_current_user)
):
    subscribers_list = db.query(Subscriber).all()
    return subscribers_list