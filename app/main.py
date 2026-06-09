from contextlib import asynccontextmanager

from beanie import init_beanie
from fastapi import FastAPI
from pymongo import AsyncMongoClient

from app.routes.products import router as products_router

from .models.product import Product

MONGO_URL = "mongodb+srv://bombicharity_db_user:vK7st7IbFDYIHvYH@cluster0.hlszez2.mongodb.net/?appName=Cluster0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    client = AsyncMongoClient(MONGO_URL)
    await init_beanie(
        database=client.ims_db,
        document_models=[Product],
    )
    yield
    await client.close()


app = FastAPI(title="Inventory Management System", lifespan=lifespan)

app.include_router(products_router)


@app.get("/")
async def root():
    return {"message": "IMS API is running"}
