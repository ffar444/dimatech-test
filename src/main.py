import os

from sanic import Sanic
from sanic.response import json


from src.database import engine
from src.routes.admin_routes import admin_bp
from src.routes.auth_routes import auth_bp
from src.routes.user_routes import user_bp
from src.routes.webhook_routes import webhook_bp

SECRET_KEY = os.getenv("SECRET_KEY", "gfdmhghif38yrf9ew0jkf32")

app = Sanic("DimatechApp")

app.blueprint(auth_bp)
app.blueprint(user_bp)
app.blueprint(admin_bp)
app.blueprint(webhook_bp)

@app.get("/ping")
async def ping_handler(request):
    return json({"status": "ok", "message": "Up and running!"})

@app.after_server_stop
async def close_db(app, loop):
    await engine.dispose()
    print("Database connections closed successfully.")

if __name__ == "__main__":
    DEV_MODE = os.getenv("SANIC_DEV", "false").lower() == "true"
    app.run(host="0.0.0.0", port=8000, dev=DEV_MODE)