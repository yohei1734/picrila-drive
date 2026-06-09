from __future__ import annotations

from flask import Blueprint, abort, current_app, redirect, render_template, request, session, url_for

from ..demo_store import get_demo_session_by_admin_token
from ..drive import build_google_oauth_flow, delete_drive_token_info, save_drive_token_info

auth_bp = Blueprint("auth", __name__)


def _template_context(mode: str, error: str = "") -> dict:
    return {
        "mode": mode,
        "error": error,
        "values": {},
        "next_url": request.args.get("next", "/admin"),
        "needs_registration_code": not bool(
            current_app.config["RUNTIME_CONFIG"].get("auth", {}).get("allow_open_registration", False)
        ),
        "asset_version": current_app.config.get("ASSET_VERSION", "dev"),
    }


@auth_bp.get("/login")
def login_page():
    return render_template("auth.html", **_template_context("login"))


@auth_bp.post("/login")
def login_submit():
    return redirect(request.form.get("next") or url_for("admin_drive.admin_home"))


@auth_bp.get("/register")
def register_page():
    return render_template("auth.html", **_template_context("register"))


@auth_bp.post("/register")
def register_submit():
    return redirect(request.form.get("next") or url_for("admin_drive.admin_home"))


def _require_admin_token(raw: str | None) -> str:
    admin_token = str(raw or "").strip()
    if not admin_token or get_demo_session_by_admin_token(admin_token) is None:
        abort(404)
    return admin_token


@auth_bp.get("/admin/google-drive/connect")
def google_drive_connect():
    admin_token = _require_admin_token(request.args.get("admin_token"))
    runtime_config = current_app.config["RUNTIME_CONFIG"]
    flow = build_google_oauth_flow(runtime_config, request.url_root.rstrip("/") + url_for("auth.google_drive_callback"))
    authorization_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )
    session["google_drive_admin_token"] = admin_token
    session["google_drive_oauth_state"] = state
    session["google_drive_code_verifier"] = str(getattr(flow, "code_verifier", "") or "")
    return redirect(authorization_url)


@auth_bp.get("/admin/google-drive/callback")
def google_drive_callback():
    runtime_config = current_app.config["RUNTIME_CONFIG"]
    admin_token = _require_admin_token(session.get("google_drive_admin_token"))
    flow = build_google_oauth_flow(
        runtime_config,
        request.url_root.rstrip("/") + url_for("auth.google_drive_callback"),
        state=str(session.get("google_drive_oauth_state") or ""),
        code_verifier=str(session.get("google_drive_code_verifier") or ""),
    )
    flow.fetch_token(authorization_response=request.url)
    token_info = {
        "token": flow.credentials.token,
        "refresh_token": flow.credentials.refresh_token,
        "token_uri": flow.credentials.token_uri,
        "client_id": flow.credentials.client_id,
        "client_secret": flow.credentials.client_secret,
        "scopes": list(flow.credentials.scopes or []),
    }
    save_drive_token_info(runtime_config, token_info, admin_token)
    save_drive_token_info(runtime_config, token_info, "default")
    session.pop("google_drive_admin_token", None)
    session.pop("google_drive_oauth_state", None)
    session.pop("google_drive_code_verifier", None)
    return redirect(url_for("admin_drive.admin_session_page", admin_token=admin_token, google_drive="connected"))


@auth_bp.get("/admin/google-drive/disconnect")
def google_drive_disconnect():
    admin_token = _require_admin_token(request.args.get("admin_token"))
    runtime_config = current_app.config["RUNTIME_CONFIG"]
    delete_drive_token_info(runtime_config, admin_token)
    delete_drive_token_info(runtime_config, "default")
    return redirect(url_for("admin_drive.admin_session_page", admin_token=admin_token, google_drive="disconnected"))
