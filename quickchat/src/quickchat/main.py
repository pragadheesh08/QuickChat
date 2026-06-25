# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from quickchat.api.v1.auth import router as v1auth
from quickchat.api.v1.chat import router as v1chat

app = FastAPI()

# Allow React app to access FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(v1auth)
app.include_router(v1chat)
