from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os  # <-- Import os
from dotenv import load_dotenv # <-- Import load_dotenv

# --- Load .env file for local development ---
load_dotenv()

# --- NEW: Get the database URL from environment variables ---
DATABASE_URL = os.getenv("DATABASE_URL")

# Fallback to SQLite if DATABASE_URL is not set
if DATABASE_URL is None:
    print("DATABASE_URL not set, falling back to SQLite.")
    SQLALCHEMY_DATABASE_URL = "sqlite:///./subscribers.db"
else:
    # Render's free PostgreSQL requires SSL
    SQLALCHEMY_DATABASE_URL = f"{DATABASE_URL}?sslmode=require"
    print("Using PostgreSQL database.")


# 2. Engine
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    # check_same_thread is only for SQLite
    connect_args={"check_same_thread": False} if "sqlite" in SQLALCHEMY_DATABASE_URL else {}
)

# 3. Session Factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 4. Base class for our models
Base = declarative_base()

# 5. Dependency to get a DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()