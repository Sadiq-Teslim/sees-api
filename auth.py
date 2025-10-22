from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import Column, Integer, String
from typing import Optional
from datetime import datetime, timedelta, timezone

# Import database base, session, and password hashing/token libraries
from database import Base, get_db
from passlib.context import CryptContext
from jose import JWTError, jwt
import os  # --- NEW: Import os ---
from dotenv import load_dotenv  # --- NEW: Import load_dotenv ---
load_dotenv()  # --- NEW: Load .env file ---

# --- 1. Security Configuration ---

# Password Hashing
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# JWT Token
# --- MODIFIED: Read key from environment ---
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise Exception("Missing SECRET_KEY environment variable")
# --- END MODIFIED SECTION ---

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# OAuth2 Scheme
# tokenUrl="token" means the client will post to /token to get a token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


# --- 2. Database Model (User Table) ---
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)


# --- 3. Pydantic Schemas ---
class UserCreate(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None


# --- 4. Security Utility Functions ---
def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM) # pyright: ignore[reportArgumentType]
    return encoded_jwt

# This is our main dependency for protected endpoints
async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # --- ADD THIS CHECK ---
    # This reassures the type checker that SECRET_KEY is not None.
    if SECRET_KEY is None:
        raise HTTPException(status_code=500, detail="Internal server error: SECRET_KEY not configured")
    # --- END OF CHECK ---

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub") # pyright: ignore[reportAssignmentType]
        if username is None:
            raise credentials_exception
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    
    user = db.query(User).filter(User.username == token_data.username).first()
    if user is None:
        raise credentials_exception
    return user


# --- 5. API Router for Authentication ---
router = APIRouter()

# TEMPORARY Endpoint to create an admin user
# In a real app, you'd have a proper user signup
@router.post("/create-admin", status_code=status.HTTP_201_CREATED, tags=["Admin Setup"])
async def create_admin_user(user: UserCreate, db: Session = Depends(get_db)):

    db_user = db.query(User).filter(User.username == user.username).first()
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    hashed_password = get_password_hash(user.password)
    new_user = User(username=user.username, hashed_password=hashed_password)
    db.add(new_user)
    db.commit()
    return {"message": f"Admin user {user.username} created successfully."}


# Login Endpoint
@router.post("/token", response_model=Token, tags=["Authentication"])
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}