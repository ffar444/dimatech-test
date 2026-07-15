import os
import sys
from functools import wraps

from sqlalchemy import NullPool
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from dotenv import load_dotenv

load_dotenv()

DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_NAME = os.getenv("DB_NAME")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")

DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

SQL_ECHO = os.getenv("SQL_ECHO", "false").lower() == "true"

if os.environ.get("PYTEST_VERSION") is not None:
    engine = create_async_engine(DATABASE_URL, echo=SQL_ECHO, poolclass=NullPool)
else:
    engine = create_async_engine(DATABASE_URL, echo=SQL_ECHO)


async_session = async_sessionmaker(bind=engine,class_=AsyncSession,expire_on_commit=False)

def inject_database(wrapped):
    @wraps(wrapped)
    async def decorator(request, *args, **kwargs):
        async with async_session() as session:
            return await wrapped(request, session=session, *args, **kwargs)
    return decorator

