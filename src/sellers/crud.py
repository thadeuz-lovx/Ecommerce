from backend.models.sellers.models import Seller
from src.sellers.schemas import SellerBase, SellerUpdate
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from src.sellers.security import make_hashing, verify_hashing

class SellerCRUDs:
    @staticmethod
    async def make_seller(db: AsyncSession, seller_data: SellerBase):
        hash_psd = make_hashing(seller_data.password)
        data = seller_data.model_dump(exclude={"password"})
        new_seller = Seller(**data, password=hash_psd)
        db.add(new_seller)
        await db.commit()
        await db.refresh(new_seller)
        return new_seller
    
    @staticmethod
    async def read_sellers(db: AsyncSession):
        query = select(Seller)
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def read_per_id(
        db: AsyncSession,
        seller_id: int
    ):
        query = select(Seller).where(Seller.id == seller_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def seller_update(
        db: AsyncSession,
        seller_id: int,
        seller_upd: SellerUpdate
    ):
        datos_nuevos = seller_upd.model_dump(exclude_unset=True)    
        
        query = None
        
        if "password" in datos_nuevos:
            datos_nuevos["password"] = make_hashing(datos_nuevos["password"])
        if datos_nuevos:
            query = (
                update(Seller)
                .where(Seller.id == seller_id)
                .values(**datos_nuevos)
            )

        if query is not None:
            await db.execute(query)
            await db.commit()
            
        return await SellerCRUDs.read_per_id(db, seller_id)
    
    @staticmethod
    async def delete_seller(
        db: AsyncSession,
        seller_id: int
    ):
        query = delete(Seller).where(Seller.id == seller_id)
        await db.execute(query)
        await db.commit()
        return {"message": "seller was deleted"}
