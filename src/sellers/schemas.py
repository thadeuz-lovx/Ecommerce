from pydantic import BaseModel, Field
from typing import Optional

class SellerBase(BaseModel):
    nombre: str = Field(validation_alias="name")
    email: str
    edad: int
    ganancia: float
    calificacion: float
    password: str

class SellerCreate(SellerBase):
    pass

class SellerUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    edad: Optional[int] = None
    ganancia: Optional[float] = None
    calificacion: Optional[float] = None
    password: Optional[float] = None
class SellerResponse(SellerBase):
    id: int

    class Config():
        from_attributes: True
    