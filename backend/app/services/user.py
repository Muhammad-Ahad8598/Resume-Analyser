from sqlalchemy.orm import Session
from passlib.context import CryptContext

# from app.models.user import User as User
from app.schemas.user import UserCreate, User as UserSchema

from sqlalchemy.future import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User



pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def get_user_by_username(db: AsyncSession, username: str):
    result = await db.execute(
        select(User).where(User.username == username)
    )
    return result.scalars().first()

def get_user_by_id(db: Session, user_id: int) -> User | None:
    """Fetch a user by ID."""
    return db.query(User).filter(User.id == user_id).first()

def create_user(db: Session, user_data: UserCreate) -> User:
    """Create a new user with hashed password."""
    hashed_password = pwd_context.hash(user_data.password)
    db_user = User(username=user_data.username, password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int) -> bool:
    """Delete a user by ID."""
    user = get_user_by_id(db, user_id)
    if not user:
        return False
    db.delete(user)
    db.commit()
    return True

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a given password against its hash."""
    return pwd_context.verify(plain_password, hashed_password)
