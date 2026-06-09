from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any


def _base_photos() -> list[dict[str, Any]]:
    return [
        {
            "id": "photo-1",
            "file_name": "PICRILA_001.jpg",
            "width": 1600,
            "height": 1067,
            "rating": 0,
            "flag": "",
            "note": "",
            "cart_enabled": False,
            "drive_file_id": "drive_demo_1",
            "drive_thumb_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=1200&q=80",
            "drive_thumb_small_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=720&q=80",
            "drive_full_url": "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=2200&q=90",
            "capture_label": "Cover candidate",
        },
        {
            "id": "photo-2",
            "file_name": "PICRILA_002.jpg",
            "width": 1067,
            "height": 1600,
            "rating": 1,
            "flag": "",
            "note": "favorite",
            "cart_enabled": False,
            "drive_file_id": "drive_demo_2",
            "drive_thumb_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1200&q=80",
            "drive_thumb_small_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=720&q=80",
            "drive_full_url": "https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=2200&q=90",
            "capture_label": "Portrait",
        },
        {
            "id": "photo-3",
            "file_name": "PICRILA_003.jpg",
            "width": 1600,
            "height": 1067,
            "rating": 0,
            "flag": "",
            "note": "",
            "cart_enabled": False,
            "drive_file_id": "drive_demo_3",
            "drive_thumb_url": "https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?auto=format&fit=crop&w=1200&q=80",
            "drive_thumb_small_url": "https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?auto=format&fit=crop&w=720&q=80",
            "drive_full_url": "https://images.unsplash.com/photo-1492691527719-9d1e07e534b4?auto=format&fit=crop&w=2200&q=90",
            "capture_label": "Landscape",
        },
    ]


_DEMO_SESSION: dict[str, Any] = {
    "id": "session-demo",
    "token": "demo-drive-token",
    "admin_token": "demo-admin-token",
    "title": "Picrila Drive Demo",
    "client_name": "Demo Client",
    "shoot_id": "202606090001",
    "share_url": "/p/demo-drive-token",
    "status": "draft",
    "photos": _base_photos(),
    "metadata_json": {
        "admin_notice": "Picrila Drive の切り出し用デモです。",
        "album_settings": {
            "drive_layout": "editorial",
            "drive_cover_design": "book",
            "drive_cover_focal": "center",
            "cover_photo_id": "photo-1",
        },
        "drive_cache_build": {"state": "idle", "message": ""},
    },
    "features": {
        "mode": "drive",
        "drive_mode_enabled": True,
        "rating_enabled": False,
        "flag_enabled": False,
        "download_enabled": False,
        "bulk_download_enabled": False,
        "cart_sales": False,
        "admin_exports": False,
        "admin_insights": False,
        "admin_review_tools": True,
        "admin_drive_cache": False,
        "admin_downloads": False,
    },
    "updated_at": datetime.now().isoformat(timespec="seconds"),
}


def get_demo_session() -> dict[str, Any]:
    return deepcopy(_DEMO_SESSION)


def get_demo_session_by_token(token: str) -> dict[str, Any] | None:
    return get_demo_session() if token == _DEMO_SESSION["token"] else None


def get_demo_session_by_admin_token(admin_token: str) -> dict[str, Any] | None:
    return get_demo_session() if admin_token == _DEMO_SESSION["admin_token"] else None


def update_public_feedback(token: str, photo_id: str, rating: int, note: str) -> dict[str, Any] | None:
    if token != _DEMO_SESSION["token"]:
        return None
    for photo in _DEMO_SESSION["photos"]:
        if photo["id"] == photo_id:
            photo["rating"] = 1 if int(rating or 0) > 0 else 0
            photo["note"] = str(note or "")
            _DEMO_SESSION["updated_at"] = datetime.now().isoformat(timespec="seconds")
            return {"updated_at": _DEMO_SESSION["updated_at"]}
    return None


def update_admin_notice(admin_token: str, notice: str) -> dict[str, Any] | None:
    if admin_token != _DEMO_SESSION["admin_token"]:
        return None
    _DEMO_SESSION["metadata_json"]["admin_notice"] = str(notice or "")
    _DEMO_SESSION["updated_at"] = datetime.now().isoformat(timespec="seconds")
    return {"notice": _DEMO_SESSION["metadata_json"]["admin_notice"]}


def update_album_settings(
    admin_token: str,
    *,
    title: str,
    cover_photo_id: str,
    drive_layout: str,
    drive_cover_design: str,
    drive_cover_focal: str,
) -> dict[str, Any] | None:
    if admin_token != _DEMO_SESSION["admin_token"]:
        return None
    settings = _DEMO_SESSION["metadata_json"].setdefault("album_settings", {})
    _DEMO_SESSION["title"] = title
    settings["cover_photo_id"] = cover_photo_id
    settings["drive_layout"] = drive_layout
    settings["drive_cover_design"] = drive_cover_design
    settings["drive_cover_focal"] = drive_cover_focal
    _DEMO_SESSION["updated_at"] = datetime.now().isoformat(timespec="seconds")
    return {
        "title": _DEMO_SESSION["title"],
        "album_settings": deepcopy(settings),
        "features": deepcopy(_DEMO_SESSION["features"]),
    }


def sync_drive_folder(admin_token: str) -> dict[str, Any] | None:
    if admin_token != _DEMO_SESSION["admin_token"]:
        return None
    _DEMO_SESSION["updated_at"] = datetime.now().isoformat(timespec="seconds")
    return {"added": 0, "removed": 0, "checked_at": _DEMO_SESSION["updated_at"]}
