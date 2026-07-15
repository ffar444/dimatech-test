import hashlib
import os
from decimal import Decimal

from sanic import Blueprint, BadRequest, Forbidden, json
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError


from src.database import inject_database
from src.models import Account, Payment

from sqlalchemy.dialects.postgresql import insert as pg_insert

WEBHOOK_SECRET_KEY = os.getenv('WEBHOOK_SECRET_KEY')
webhook_bp = Blueprint('webhook_bp')

@webhook_bp.post("/webhooks/payment")
@inject_database
async def payment_handler(request, session):
    raw_data = request.json
    try:
        payment_data = {
            "transaction_id": raw_data["transaction_id"],
            "account_id": raw_data["account_id"],
            "user_id": raw_data["user_id"],
            "amount": raw_data["amount"],
            "signature": raw_data["signature"]
        }
    except KeyError:
        raise BadRequest("Not a valid payment structure: some data is missing!")
    raw_string = (str(payment_data["account_id"])
                         + str(payment_data["amount"])
                         + str(payment_data["transaction_id"])
                         + str(payment_data["user_id"])
                         + WEBHOOK_SECRET_KEY)
    encoded_signature = hashlib.sha256(raw_string.encode()).hexdigest()
    if encoded_signature != payment_data["signature"]:
        raise Forbidden("Invalid signature!")
    statement = (pg_insert(Account)
                 .values(external_id = payment_data["account_id"], user_id = payment_data["user_id"])
                 .on_conflict_do_nothing(index_elements=["external_id"])
                 .returning(Account.id, Account.user_id)
                 )
    result = await session.execute(statement)
    row = result.first()
    if row is None:
        result = await session.execute(select(Account).where(Account.external_id == payment_data["account_id"]))
        account = result.scalar_one()
    else:
        account = await session.get(Account, row.id)
    if account.user_id != payment_data["user_id"]:
        raise Forbidden("This account does not belong to the user specified in the request!")
    decimal_amount = Decimal(str(payment_data["amount"]))
    stmt = update(Account).where(Account.id == account.id).values(balance=Account.balance + decimal_amount)
    await session.execute(stmt)
    payment = Payment(transaction_id=payment_data["transaction_id"], account_id=account.id, amount=decimal_amount)
    try:
        session.add(payment)
        await session.commit()
    except IntegrityError:
        await session.rollback()
        return json({"status": "already processed"})
    return json({"status": "created", "payment_id": payment.id})