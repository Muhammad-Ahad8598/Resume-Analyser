# from fastapi import APIRouter, Depends, HTTPException, status
# from sqlalchemy.orm import Session
# from sqlalchemy.ext.asyncio import AsyncSession
# from datetime import timedelta
# from jose import jwt, JWTError

# from app.schemas.user import UserCreate, Token, UserLogin
# from app.services.user import get_user_by_username, create_user
# from app.utils.security import verify_password, hash_password

# from app.models.database import get_db
# from app.models.user import User

# # You can load these from env in production
# SECRET_KEY = "supersecret"
# ALGORITHM = "HS256"
# ACCESS_TOKEN_EXPIRE_MINUTES = 30

# router = APIRouter()

# def create_access_token(data: dict, expires_delta: timedelta | None = None):
#     from datetime import datetime, timezone
#     to_encode = data.copy()
#     expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
#     to_encode.update({"exp": expire})
#     return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# @router.post("/signup", response_model=Token, status_code=201)
# async def signup(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
#     existing_user = await get_user_by_username(db, user_data.username)
#     if existing_user:
#         raise HTTPException(status_code=400, detail="Username already exists")

#     # yahan password hash karo
#     new_user = User(
#         username=user_data.username,
#         first_name=user_data.first_name,
#         last_name=user_data.last_name,
#         email=user_data.email,
#         hashed_password=hash_password(user_data.password)
#     )

#     db.add(new_user)
#     await db.commit()
#     await db.refresh(new_user)

#     return {
#         "access_token": "",  # baad me JWT add karna
#         "token_type": "bearer"
#     }

# @router.post("/login", response_model=Token)
# async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
#     user = await get_user_by_username(db, user_data.username)
#     if not user or not verify_password(user_data.password, user.hashed_password):
#         raise HTTPException(status_code=401, detail="Invalid username or password")
#     token = create_access_token({"sub": str(user.id)})
#     return {"access_token": token, "token_type": "bearer"}
 


# signup route code 


from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from passlib.context import CryptContext
from datetime import timedelta, datetime, timezone
from jose import jwt
from app.models.user import User as UserModel
from app.schemas.user import UserCreate, UserLogin, Token
from app.models.database import get_db

# JWT settings
SECRET_KEY = "supersecret"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# FastAPI router and password context
router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT token generator
def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Utility functions
async def get_user_by_username(db: AsyncSession, username: str):
    result = await db.execute(select(UserModel).filter(UserModel.username == username))
    return result.scalar_one_or_none()

def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)

# Signup route
# @router.post("/signup", response_model=Token, status_code=201)
# async def signup(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
#     # Check duplicates
#     if await get_user_by_username(db, user_data.username):
#         raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
#     result = await db.execute(select(UserModel).filter(UserModel.email == user_data.email))
#     if result.scalar() is not None:
#         raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered")

#     # Hash password
#     hashed_password = pwd_context.hash(user_data.password)

#     # Create user
#     new_user = UserModel(
#         username=user_data.username,
#         first_name=user_data.first_name,
#         last_name=user_data.last_name,
#         email=user_data.email,
#         hashed_password=hashed_password
#     )
#     db.add(new_user)
#     await db.commit()
#     await db.refresh(new_user)

#     # Return JWT token
#     token = create_access_token({"sub": str(new_user.id)})
#     return {"access_token": token, "token_type": "bearer"}

@router.post("/signup", response_model=Token, status_code=201 , tags=["SignUp"])
async def signup(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    # Check if username exists
    if await get_user_by_username(db, user_data.username):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )

    # Check if email exists
    result = await db.execute(select(UserModel).filter(UserModel.email == user_data.email))
    if result.scalar() is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # Hash password
    hashed_password = pwd_context.hash(user_data.password)

    # Create user
    new_user = UserModel(
        username=user_data.username,
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        email=user_data.email,
        hashed_password=hashed_password
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    # Generate JWT
    token = create_access_token({"sub": str(new_user.id)})

    return {"access_token": token, "token_type": "bearer"}


# Login route
@router.post("/login", response_model=Token, tags=["Login"])
async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    user = await get_user_by_username(db, user_data.username)
    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")

    token = create_access_token({"sub": str(user.id)})
    return {"access_token": token, "token_type": "bearer"}
