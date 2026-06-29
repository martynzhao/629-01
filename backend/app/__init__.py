import os

from flask import Flask, jsonify
from flask_cors import CORS

from app.extensions import db
from config import BACKUP_DIR, DATA_DIR, Config


def create_app():
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)

    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"].split(",")}})

    from app.routes import register_routes

    register_routes(app)

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "message": "本地ERP后端运行正常"})

    return app
