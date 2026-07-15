from sanic import Blueprint, json
from sqlalchemy import select

from src.auth import protected
from src.database import inject_database
from src.models import Account, Payment

user_bp = Blueprint('user_bp')

@user_bp.get("/accounts")
@protected(allowed_roles=["user"])
@inject_database
async def accounts_handler(request, session):
    result = await session.execute(select(Account).where(Account.user_id == request.ctx.user_id))
    accounts = result.scalars().all()
    list_to_return = []
    for account in accounts:
        list_to_return.append({'id': account.id, 'balance': str(account.balance)})
    return json(list_to_return)

@user_bp.get("/payments")
@protected(allowed_roles=["user"])
@inject_database
async def payments_handler(request, session):
    accounts_result = await session.execute(select(Payment).join(Account).where(Account.user_id == request.ctx.user_id))
    payments = accounts_result.scalars().all()
    list_to_return = []
    for p in payments:
        list_to_return.append({
            'id': p.id,
            'transaction_id': p.transaction_id,
            'account_id': p.account_id,
            'amount': str(p.amount)
        })
    return json(list_to_return)