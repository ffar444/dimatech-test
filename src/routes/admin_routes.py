from sanic import Blueprint, json, BadRequest, NotFound
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from src.auth import protected, hash_password
from src.database import inject_database
from src.models import User

admin_bp = Blueprint('admin_bp')

@admin_bp.get("/admin/users")
@protected(allowed_roles=["admin"])
@inject_database
async def get_user_list(request, session):
    result = await session.execute(select(User).options(selectinload(User.accounts)))
    users = result.scalars().all()
    list_to_return = []
    for user in users:
        accounts_with_balances = []
        for account in user.accounts:
            accounts_with_balances.append({'account': account.id, 'balance': str(account.balance)})
        list_to_return.append({
            'id': user.id,
            'email': user.email,
            'full_name': user.full_name,
            'accounts': accounts_with_balances
        })
    return json(list_to_return)

@admin_bp.post("/admin/users")
@protected(allowed_roles=["admin"])
@inject_database
async def create_user(request, session):
    try:
        email = request.json['email']
        password = request.json['password']
        full_name = request.json['full_name']
    except KeyError:
        raise BadRequest("Email, password or name are missing!")
    new_user = User(email=email, password_hash=hash_password(password), full_name=full_name)
    session.add(new_user)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise BadRequest("Email already exists!")
    return json({"status": "created", "user_id": new_user.id}, status=201)

@admin_bp.put("/admin/users/<user_id:int>")
@protected(allowed_roles=["admin"])
@inject_database
async def update_user(request, session, user_id):
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalars().one_or_none()
    if not user:
        raise NotFound("User not found!")
    data = request.json
    if 'full_name' in data:
        user.full_name = data['full_name']
    if 'email' in data:
        user.email = data['email']
    if 'password' in data:
        user.password_hash = hash_password(data['password'])
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise BadRequest("This email address is already taken!")
    return json({"status": "updated", "user_id": user.id})

@admin_bp.delete("/admin/users/<user_id:int>")
@protected(allowed_roles=["admin"])
@inject_database
async def delete_user(request, session, user_id):
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalars().one_or_none()
    if not user:
        raise NotFound("User not found!")
    await session.delete(user)
    await session.commit()
    return json({"status": "deleted", "user_id": user.id})