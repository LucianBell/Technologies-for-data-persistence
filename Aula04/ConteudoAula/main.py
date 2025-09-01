from fastapi import FastAPI
from contextlib import asynccontextmanager
from pymongo import MongoClient
from rotas import router

async def conectar_com_banco():
 #endereço da uri do mongo
#  db = MongoClient("mongodb://localhost:27017/")
 db = MongoClient("mongodb+srv://lucianbell1:lucianbell1@cluster0.gpjckmf.mongodb.net/")
 print(db)
 return db

@asynccontextmanager
async def lifespan(app: FastAPI):
 cliente_mongo = await conectar_com_banco()
 # acessa (ou cria automaticamente ao inserir) a coleção 'series'
 app.db = cliente_mongo.series
 print("iniciando o server!!" )
 yield
 print("desligando o server!!" )

app = FastAPI(lifespan=lifespan)
app.include_router(router)