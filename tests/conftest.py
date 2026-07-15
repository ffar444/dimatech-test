from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy import update, select
from sqlalchemy.ext.asyncio import async_sessionmaker

from src.auth import hash_password
from src.main import app as sanic_app
from src.database import engine
from src import database as db_module
from src.models import User, Admin, Account


@pytest.fixture(scope='session')
def app():
    return sanic_app

@pytest_asyncio.fixture(autouse=True)
async def db_session():
    connection = await engine.connect()
    outer_transaction = await connection.begin()
    TestingSessionLocal = async_sessionmaker(
        bind=connection,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    )
    db_module.async_session = TestingSessionLocal

    hashed_password = hash_password("password123")
    async with TestingSessionLocal() as session:
        await session.execute(
            update(User).where(User.email == "user@test.com").values(password_hash=hashed_password)
        )
        await session.execute(
            update(Admin).where(Admin.email == "admin@test.com").values(password_hash=hashed_password)
        )
        await session.execute(
            update(Account).where(Account.external_id == 1).values(balance=Decimal("0.00"))
        )

        user = (await session.execute(select(User).where(User.email == "user@test.com"))).scalar_one()
        admin = (await session.execute(select(Admin).where(Admin.email == "admin@test.com"))).scalar_one()
        account = (await session.execute(select(Account).where(Account.external_id == 1))).scalar_one()

        ids = {"user_id": user.id, "admin_id": admin.id, "account_id": account.id}
        await session.commit()



    yield ids

    await outer_transaction.rollback()
    await connection.close()

