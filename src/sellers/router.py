from backend.database import get_db_async
from fastapi import Depends, APIRouter, HTTPException, status, Form
from src.sellers.crud import SellerCRUDs
from backend.security.security import verify_hashing, make_hashing
from sqlalchemy.ext.asyncio import AsyncSession
from backend.security.auth_jwt import make_token, verify_token, auth2
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from src.sellers.schemas import SellerBase, SellerUpdate
from typing import Optional
routing = APIRouter(prefix="/sellers", tags=["Sellers"])
security = HTTPBearer()


@routing.post("/", status_code=status.HTTP_201_CREATED)
async def make_s(
    nombre: str = Form(...),
    email: str = Form(...),
    edad: int = Form(...),
    ganancia: float = Form(...),
    calificacion: float = Form(...),
    password: str = Form(...),
    db: AsyncSession = Depends(get_db_async)
):
    hash_p = make_hashing(password)
    token = make_token({
        "sub": email,
    })

    seller_data = SellerBase(
        name=nombre,
        email=email,
        edad=edad,
        ganancia=ganancia,
        calificacion=calificacion,
        password=hash_p
    )

    new_s = await SellerCRUDs.make_seller(
        db=db, seller_data=seller_data
    )

    return {
        "seller": new_s,
        "token": token,
        "token_type": "bearer"
    }

@routing.get("/", status_code=status.HTTP_200_OK)
async def read(
    seller_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db_async),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    if not seller_id:
        busqueda = await SellerCRUDs.read_sellers(
            db=db
        )
        if busqueda is None: 
            raise HTTPException(status_code=404, detail="Database seller not found")
        
    lectura = await SellerCRUDs.read_per_id(
        db=db, seller_id=seller_id
    )
    if not lectura:
        raise HTTPException(status_code=404, details="Seller not found")
    return lectura

@routing.patch("/", status_code=status.HTTP_200_OK)
async def update(
    seller_id: int,
    payload: SellerUpdate, 
    db: AsyncSession = Depends(get_db_async),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    busqueda = await SellerCRUDs.read_per_id(db=db, seller_id=seller_id)
    if not busqueda:
        raise HTTPException(status_code=404, detail="Seller not found")
    
    actualizar = await SellerCRUDs.seller_update(
        db=db, seller_id=seller_id, seller_upd=payload
    )
    
    return actualizar

@routing.delete("/", status_code=status.HTTP_200_OK)
async def delete(
    seller_id: int,
    db: AsyncSession = Depends(get_db_async),
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    busqueda = await SellerCRUDs.read_per_id(
        db=db, seller_id=seller_id
    )

    if not busqueda:
        raise HTTPException(status_code=404, detail="Seller not found")
    
    eliminacion = await SellerCRUDs.delete_seller(
        db=db, seller_id=seller_id
    )

    return {
        "mesage": "Seller was delete"
    }