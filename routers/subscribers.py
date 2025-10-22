from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel, EmailStr, ConfigDict
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String

# --- Import from database.py ---
from database import Base, get_db

# --- NEW: Import auth dependencies ---
from auth import get_current_user
from auth import User as AuthUser # Renaming to avoid confusion with Subscriber model

# --- 1. Router ---
router = APIRouter(
    prefix="/subscribers",
    tags=["Subscribers"]
)

# --- 2. Database Model (The Table) ---
class Subscriber(Base):
    __tablename__ = 'subscribers'
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)


# --- 3. Pydantic Models (API Data Shapes) ---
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
    # This endpoint is still public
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
# --- NEW: Add the dependency ---
# This tells FastAPI: "To run this function, you MUST first run
# get_current_user and provide the result."
# If get_current_user fails (bad token), this endpoint won't even run.
async def get_all_subscribers(
    db: Session = Depends(get_db), 
    current_user: AuthUser = Depends(get_current_user)
):
    # This code will only execute if the token is valid.
    # We can even use the user: print(f"Admin {current_user.username} accessed this.")
    subscribers_list = db.query(Subscriber).all()
    return subscribers_list