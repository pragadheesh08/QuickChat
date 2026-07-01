# main.py
from fastapi import FastAPI

from quickchat.services.setup import setup

app = FastAPI(
    title="Quickchat",
    description="Backend for Quickchat",
    version="0.1.0",
)
setup(app)
