from pydantic import BaseModel
from typing import Optional

class SellerBase(BaseModel):
    nombre: str
    edad: int
    ganancia: float
    calificacion: float
    password: str
    
class SellerCreate(SellerBase):
    pass

class SellerUpdate(BaseModel):
    nombre: Optional[str] = None
    edad: Optional[int] = None
    ganancia: Optional[float] = None
    calificacion: Optional[float] = None
    password: Optional[float] = None
class SellerResponse(SellerBase):
    id: int

    class Config():
        from_attributes: True
    