import uvicorn
from contextlib import asynccontextmanager
from fastapi import FastAPI
from src.sellers.router import routing as SellerRT
from backend.database import engine 
from backend.models.sellers.models import Base 
from src.products.router import routing as ProductsRT
@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(lifespan=lifespan)

app.include_router(SellerRT)
app.include_router(ProductsRT)
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
