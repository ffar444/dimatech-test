from sanic import Blueprint, BadRequest, Unauthorized, json
from sqlalchemy import select

from src.auth import hash_password, generate_token, protected, verify_password
from src.database import inject_database
from src.models import User, Admin

auth_bp = Blueprint('auth_bp')

@auth_bp.post("/login/user")
@inject_database
async def login_user_handler(request, session):
    data = request.json
    if not data or "email" not in data or "password" not in data:
        raise BadRequest("Email or password are missing!")
    email = data["email"]
    password = data["password"]
    result = await session.execute(select(User).where(User.email == email))
    user = result.scalars().one_or_none()
    if not user or not verify_password(password, user.password_hash):
        raise Unauthorized("Incorrect email or password!")
    token = generate_token(user_id=user.id,role="user")
    return json({"access_token": token, "token_type": "Bearer"})

@auth_bp.post("/login/admin")
@inject_database
async def login_admin_handler(request, session):
    data = request.json
    if not data or "email" not in data or "password" not in data:
        raise BadRequest("Email or password are missing!")
    email = data["email"]
    password = data["password"]
    result = await session.execute(select(Admin).where(Admin.email == email))
    admin = result.scalars().one_or_none()
    if not admin or not verify_password(password, admin.password_hash):
        raise Unauthorized("Incorrect email or password!")
    token = generate_token(user_id=admin.id, role="admin")
    return json({"access_token": token, "token_type": "Bearer"})

@auth_bp.get("/me")
@protected(allowed_roles=["user", "admin"])
@inject_database
async def me_handler(request, session):
    user = request.ctx.user_id
    role = request.ctx.role
    if role == "user":
        result = await session.execute(select(User).where(User.id == user))
        user = result.scalars().one_or_none()
        if not user:
            raise Unauthorized("User not found!")
        return json({"id": user.id, "email": user.email, "full_name": user.full_name, "role": role})
    elif role == "admin":
        result = await session.execute(select(Admin).where(Admin.id == user))
        admin = result.scalars().one_or_none()
        if not admin:
            raise Unauthorized("User not found!")
        return json({"id": admin.id, "email": admin.email, "full_name": admin.full_name, "role": role})