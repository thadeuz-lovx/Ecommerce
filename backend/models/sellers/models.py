from database import Base
from sqlalchemy import String, Float, Integer
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional

class Seller(Base):
    __tablename__ = "sellers"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    edad: Mapped[str] = mapped_column(Integer)
    ganancia: Mapped[float] = mapped_column(Float)
    calificacion: Mapped[float] = mapped_column(Float(5))
    password: Mapped[str] = mapped_column(String)