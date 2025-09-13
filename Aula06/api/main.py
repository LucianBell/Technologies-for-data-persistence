import os
from fastapi import FastAPI
from contextlib import asynccontextmanager
from pymongo import MongoClient
from routes.routes import router

async def connect():
    mongo_uri = "mongodb+srv://lucianbell1:lucianbell1@cluster0.gpjckmf.mongodb.net/"
    db = MongoClient(mongo_uri)
    return db

@asynccontextmanager
async def lifespan(app: FastAPI):
    client = await connect()
    app.db = client.aaaaaa

    print("💚 Starting server!")
    yield
    print("🔻 Shuting server down!")

app = FastAPI(lifespan=lifespan)
app.include_router(router)
