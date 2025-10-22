from fastapi import FastAPI
# --- NEW: Import CORSMiddleware ---
from fastapi.middleware.cors import CORSMiddleware

# --- Import database components ---
from database import engine, Base

# --- Import routers ---
from routers import subscribers
from auth import router as auth_router

# --- Import models ---
from routers.subscribers import Subscriber
from auth import User

# --- Create the Database Tables ---
Base.metadata.create_all(bind=engine)


# --- Initialize FastAPI App ---
app = FastAPI(
    title="SEES App API",
    description="API for the SEES App, including newsletter subscribers.",
    version="1.0.0"
)

# --- NEW: Add CORS Middleware ---
# This must be near the top, before routers are included
origins = [
    "*",  # Allows all origins for development
    # In production, you'd list your specific frontend domains:
    # "http://your-sees-app.com",
    # "https://your-sees-app.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allows all headers
)
# --- END NEW SECTION ---


# --- Include routers ---
app.include_router(auth_router)
app.include_router(subscribers.router)


# --- Root endpoint ---
@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to the SEES App API!"}