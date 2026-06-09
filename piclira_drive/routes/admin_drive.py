from __future__ import annotations

from flask import Blueprint, abort, current_app, jsonify, redirect, render_template, request

from ..demo_store import (
    get_demo_session_by_admin_token,
    sync_drive_folder,
    update_admin_notice,
    update_album_settings,
)
from ..drive import drive_token_path

admin_drive_bp = Blueprint("admin_drive", __name__)


def _drive_oauth_status(admin_token: str) -> dict[str, str | bool]:
    runtime_config = current_app.config["RUNTIME_CONFIG"]
    token_file = drive_token_path(runtime_config, admin_token)
    connected = token_file.exists()
    return {
        "connected": connected,
        "connect_url": f"/admin/google-drive/connect?admin_token={admin_token}",
        "disconnect_url": f"/admin/google-drive/disconnect?admin_token={admin_token}",
        "callback_url": f"{runtime_config.get('app', {}).get('public_base_url', '').rstrip('/')}/admin/google-drive/callback",
        "token_path": str(token_file),
    }


@admin_drive_bp.get("/admin")
def admin_home():
    return redirect("/admin/demo-admin-token")


@admin_drive_bp.get("/admin/<admin_token>")
def admin_session_page(admin_token: str):
    session = get_demo_session_by_admin_token(admin_token)
    if session is None:
        abort(404)
    features = session.get("features", {})
    return render_template(
        "admin_drive.html",
        session=session,
        features=features,
        drive_oauth=_drive_oauth_status(admin_token),
        asset_version=current_app.config.get("ASSET_VERSION", "dev"),
    )


@admin_drive_bp.get("/api/admin/session/<admin_token>")
def admin_session_payload(admin_token: str):
    session = get_demo_session_by_admin_token(admin_token)
    if session is None:
        return jsonify({"ok": False, "error": "session_not_found"}), 404
    return jsonify({"ok": True, "session": session, "drive_oauth": _drive_oauth_status(admin_token)})


@admin_drive_bp.post("/api/admin/session/<admin_token>/notice")
def admin_session_notice(admin_token: str):
    payload = request.get_json(force=True, silent=False) or {}
    result = update_admin_notice(admin_token, str(payload.get("notice") or ""))
    if result is None:
        return jsonify({"ok": False, "error": "session_not_found"}), 404
    return jsonify({"ok": True, **result})


@admin_drive_bp.post("/api/admin/session/<admin_token>/album-settings")
def admin_session_album_settings(admin_token: str):
    payload = request.get_json(force=True, silent=False) or {}
    result = update_album_settings(
        admin_token,
        title=str(payload.get("title") or "Picrila Drive"),
        cover_photo_id=str(payload.get("cover_photo_id") or ""),
        drive_layout=str(payload.get("drive_layout") or "editorial"),
        drive_cover_design=str(payload.get("drive_cover_design") or "book"),
        drive_cover_focal=str(payload.get("drive_cover_focal") or "center"),
    )
    if result is None:
        return jsonify({"ok": False, "error": "session_not_found"}), 404
    return jsonify({"ok": True, **result})


@admin_drive_bp.post("/api/admin/session/<admin_token>/drive-sync")
def admin_session_drive_sync(admin_token: str):
    result = sync_drive_folder(admin_token)
    if result is None:
        return jsonify({"ok": False, "error": "session_not_found"}), 404
    return jsonify({"ok": True, **result})
