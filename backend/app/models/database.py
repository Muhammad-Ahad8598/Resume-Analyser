# # app/models/database.py
# from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
# from sqlalchemy.orm import sessionmaker, declarative_base
# import os
# from dotenv import load_dotenv

# # Load environment variables
# load_dotenv()
# DATABASE_URL = os.getenv("DATABASE_URL")  # e.g., postgresql+asyncpg://user:pass@localhost/dbname

# if not DATABASE_URL:
#     raise RuntimeError("DATABASE_URL not set in .env")

# # Create async engine
# engine = create_async_engine(DATABASE_URL, echo=True, future=True)

# # Create session factory
# SessionLocal = sessionmaker(
#     bind=engine,
#     class_=AsyncSession,
#     expire_on_commit=False,
# )

# # Declarative base for models
# Base = declarative_base()





# new code start from here 


# app/models/database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv
from fastapi import Depends

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL not set in .env")

# Async engine
engine = create_async_engine(DATABASE_URL, echo=True, future=True)

# Async session
SessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Base class for models
Base = declarative_base()

# Dependency to use in routers/services
async def get_db():
    async with SessionLocal() as session:
        yield session
