from fastapi import Depends, APIRouter, HTTPException, status, Form
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from backend.database import get_db_async
from backend.security.auth_jwt import verify_token
from src.sellers.router import security 

from src.products.crud import ProductCRUDs
from src.products.schemas import ProductUpdate, ProductBase 

routing = APIRouter(prefix="/products", tags=["Products"])

async def get_current_seller(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> dict:
    token = credentials.credentials
    payload = verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="Invalid or expired token"
        )
    return payload


@routing.post("/", status_code=status.HTTP_201_CREATED)
async def create_product(
    name: str = Form(...),
    price: float = Form(...),
    stock: int = Form(...),
    db: AsyncSession = Depends(get_db_async),
    current_seller: dict = Depends(get_current_seller)
):
    seller_identity = current_seller.get("sub")
    
    product_data = ProductBase(
        name=name,
        price=price,
        stock=stock,
        seller_id=seller_identity 
    )

    new_product = await ProductCRUDs.make_product(
        db=db, product_data=product_data
    )
    return new_product


@routing.get("/", status_code=status.HTTP_200_OK)
async def read_products(
    product_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db_async),
    current_seller: dict = Depends(get_current_seller)
):
    if not product_id:
        busqueda = await ProductCRUDs.read_products(db=db)
        if busqueda is None: 
            raise HTTPException(status_code=404, detail="Database products not found")
        return busqueda
        
    lectura = await ProductCRUDs.read_product_per_id(db=db, product_id=product_id)
    if not lectura:
        raise HTTPException(status_code=404, detail="Product not found")
    return lectura


@routing.patch("/", status_code=status.HTTP_200_OK)
async def update_product(
    product_id: int,
    payload: ProductUpdate, 
    db: AsyncSession = Depends(get_db_async),
    current_seller: dict = Depends(get_current_seller)
):
    busqueda = await ProductCRUDs.read_product_per_id(db=db, product_id=product_id)
    if not busqueda:
        raise HTTPException(status_code=404, detail="Product not found")
    
    actualizar = await ProductCRUDs.product_update(
        db=db, product_id=product_id, product_upd=payload
    )
    return actualizar


@routing.delete("/", status_code=status.HTTP_200_OK)
async def delete_product(
    product_id: int,
    db: AsyncSession = Depends(get_db_async),
    current_seller: dict = Depends(get_current_seller)
):
    busqueda = await ProductCRUDs.read_product_per_id(db=db, product_id=product_id)
    if not busqueda:
        raise HTTPException(status_code=404, detail="Product not found")
    
    await ProductCRUDs.delete_product(db=db, product_id=product_id)
    return {"message": "Product was deleted"}
