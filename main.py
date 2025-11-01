from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import subscribers
from auth import router as auth_router
from routers.subscribers import Subscriber
from auth import User

# Create database tables on startup
Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="SEES App API",
    description="API for the SEES App, including newsletter subscribers.",
    version="1.0.0"
)

# TODO: Replace with specific domains in production
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(subscribers.router)
@app.get("/", tags=["Root"])
async def read_root():
    return {"message": "Welcome to the SEES App API!"}