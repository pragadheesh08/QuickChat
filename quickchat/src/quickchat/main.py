# main.py
from fastapi import FastAPI

from quickchat.services.setup import setup

app = FastAPI()
setup(app)
