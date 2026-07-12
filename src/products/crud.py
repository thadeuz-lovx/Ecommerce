from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from backend.models.sellers.models import Seller 
# Asegúrate de que la línea de abajo importe tu modelo de SQLAlchemy para Product
from backend.models.products.models import Product 
from src.products.schemas import ProductBase, ProductUpdate

class ProductCRUDs:

    @staticmethod
    async def make_product(db: AsyncSession, product_data: ProductBase):
        data = product_data.model_dump()
        
        if isinstance(data.get("seller_id"), str):
            query_seller = select(Seller).where(Seller.email == data["seller_id"])
            result_seller = await db.execute(query_seller)
            seller_obj = result_seller.scalar_one_or_none()
            if seller_obj:
                data["seller_id"] = seller_obj.id

        new_product = Product(**data)
        db.add(new_product)
        await db.commit()
        await db.refresh(new_product)
        return new_product

    @staticmethod
    async def read_products(db: AsyncSession):
        query = select(Product)
        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def read_product_per_id(db: AsyncSession, product_id: int):
        query = select(Product).where(Product.id == product_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()

    @staticmethod
    async def product_update(db: AsyncSession, product_id: int, product_upd: ProductUpdate):
        datos_nuevos = product_upd.model_dump(exclude_unset=True, exclude_none=True)
        
        if datos_nuevos:
            query = (
                update(Product)
                .where(Product.id == product_id)
                .values(**datos_nuevos)
            )
            await db.execute(query)
            await db.commit()
            
        return await ProductCRUDs.read_product_per_id(db, product_id)

    @staticmethod
    async def delete_product(db: AsyncSession, product_id: int):
        query = delete(Product).where(Product.id == product_id)
        await db.execute(query)
        await db.commit()
        return True
