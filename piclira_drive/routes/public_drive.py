from __future__ import annotations

import re

import requests
from flask import Blueprint, Response, abort, current_app, jsonify, redirect, render_template, request

from ..demo_store import get_demo_session_by_token, update_public_feedback

public_drive_bp = Blueprint("public_drive", __name__)

_drive_file_id_re = re.compile(r"^[A-Za-z0-9_-]{6,128}$")


def _album_settings(session: dict) -> dict:
    metadata = session.get("metadata_json") if isinstance(session.get("metadata_json"), dict) else {}
    settings = metadata.get("album_settings") if isinstance(metadata.get("album_settings"), dict) else {}
    return settings


@public_drive_bp.get("/")
def index():
    return {
        "product": "Picrila Drive",
        "status": "scaffold",
        "share_url": "/p/demo-drive-token",
        "admin_url": "/admin/demo-admin-token",
    }


@public_drive_bp.get("/drive/demo")
def drive_demo_redirect():
    return redirect("/p/demo-drive-token")


@public_drive_bp.get("/p/<token>")
def drive_public_page(token: str):
    session = get_demo_session_by_token(token)
    if session is None:
        abort(404)
    settings = _album_settings(session)
    cover_photo_id = str(settings.get("cover_photo_id") or "")
    cover_photo = next((photo for photo in session["photos"] if photo["id"] == cover_photo_id), None)
    if cover_photo is None and session["photos"]:
        cover_photo = session["photos"][0]
    return render_template(
        "drive_album.html",
        session=session,
        photos=session["photos"][:6],
        drive_photos=session["photos"],
        cover_photo=cover_photo,
        drive_layout=str(settings.get("drive_layout") or "editorial"),
        drive_cover_design=str(settings.get("drive_cover_design") or "book"),
        drive_cover_focal=str(settings.get("drive_cover_focal") or "center"),
        asset_version=current_app.config.get("ASSET_VERSION", "dev"),
    )


@public_drive_bp.post("/api/public/rating")
def save_rating():
    payload = request.get_json(force=True, silent=False) or {}
    token = str(payload.get("token") or "")
    photo_id = str(payload.get("photo_id") or "")
    rating = int(payload.get("rating") or 0)
    note = str(payload.get("note") or "")
    result = update_public_feedback(token, photo_id, rating, note)
    if result is None:
        return jsonify({"ok": False, "error": "session_or_photo_not_found"}), 404
    return jsonify({"ok": True, **result})


@public_drive_bp.get("/media/drive/<file_id>")
def drive_media(file_id: str):
    if not _drive_file_id_re.match(file_id):
        abort(404)
    size = str(request.args.get("sz") or "w1200").strip()
    if not re.fullmatch(r"w\d{2,5}", size):
        abort(404)
    response = requests.get(
        "https://drive.google.com/thumbnail",
        params={"id": file_id, "sz": size},
        timeout=(3.05, 20),
        headers={"User-Agent": "PicrilaDrive/1.0"},
    )
    if response.status_code != 200:
        if response.status_code in {403, 404}:
            abort(404)
        abort(502)
    content_type = response.headers.get("Content-Type", "")
    if not content_type.lower().startswith("image/"):
        abort(502)
    return Response(response.content, mimetype="image/jpeg")
