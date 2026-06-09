from __future__ import annotations

import os
from pathlib import Path

from flask import Flask

from .config import load_config
from .routes.admin_drive import admin_drive_bp
from .routes.auth import auth_bp
from .routes.public_drive import public_drive_bp


def create_app() -> Flask:
    app = Flask(__name__)

    config_path = Path(os.environ.get("PICLIRA_DRIVE_CONFIG", "config/config.example.yaml")).resolve()
    runtime_config = load_config(config_path)

    app.config["RUNTIME_CONFIG"] = runtime_config
    app.config["APP_HOST"] = str(runtime_config.get("app", {}).get("host", "127.0.0.1"))
    app.config["APP_PORT"] = int(runtime_config.get("app", {}).get("port", 8787))
    app.config["ASSET_VERSION"] = "dev"
    app.secret_key = str(runtime_config.get("app", {}).get("secret_key", "change-this-secret"))

    app.register_blueprint(public_drive_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_drive_bp)

    return app
