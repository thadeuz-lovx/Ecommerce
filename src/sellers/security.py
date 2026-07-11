from passlib.context import CryptContext
from src.sellers.schemas import SellerBase
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
def make_hashing(password: str):
    hash_pass = pwd_context.hash(password)
    return hash_pass

def verify_hashing(password: str, hash_psd: str):
    verify = pwd_context.verify(password, hash_psd)
    return verify

