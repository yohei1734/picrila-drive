from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml


ENV_PREFIX = "PICLIRA_DRIVE_"


def load_config(path: Path) -> dict[str, Any]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    raw["_config_path"] = str(path.resolve())
    raw["_config_dir"] = str(path.resolve().parent)
    apply_env_overrides(raw)
    return raw


def _set_nested(config: dict[str, Any], section: str, key: str, value: str) -> None:
    config.setdefault(section, {})
    config[section][key] = value


def _set_bool_nested(config: dict[str, Any], section: str, key: str, value: str) -> None:
    config.setdefault(section, {})
    config[section][key] = value.strip().lower() in {"1", "true", "yes", "on"}


def _set_int_nested(config: dict[str, Any], section: str, key: str, value: str) -> None:
    try:
        parsed = int(value)
    except ValueError:
        return
    config.setdefault(section, {})
    config[section][key] = parsed


def apply_env_overrides(config: dict[str, Any]) -> None:
    string_overrides = {
        f"{ENV_PREFIX}PUBLIC_BASE_URL": ("app", "public_base_url"),
        f"{ENV_PREFIX}SECRET_KEY": ("app", "secret_key"),
        f"{ENV_PREFIX}DB_PATH": ("app", "db_path"),
        f"{ENV_PREFIX}SESSIONS_ROOT": ("app", "sessions_root"),
        f"{ENV_PREFIX}DOWNLOAD_ROOT": ("app", "download_root"),
        f"{ENV_PREFIX}DRIVE_OAUTH_TOKEN_ROOT": ("app", "drive_oauth_token_root"),
        f"{ENV_PREFIX}HOST": ("app", "host"),
        f"{ENV_PREFIX}PORT": ("app", "port"),
        f"{ENV_PREFIX}INTEGRATION_MODE": ("integration", "mode"),
        f"{ENV_PREFIX}GOOGLE_DRIVE_OAUTH_CONFIG": ("google_drive", "oauth_config"),
        f"{ENV_PREFIX}GOOGLE_DRIVE_OAUTH_CLIENT_CONFIG": ("google_drive", "oauth_client_config"),
        f"{ENV_PREFIX}GOOGLE_DRIVE_CLIENT_ID": ("google_drive", "client_id"),
        f"{ENV_PREFIX}GOOGLE_DRIVE_CLIENT_SECRET": ("google_drive", "client_secret"),
        f"{ENV_PREFIX}GOOGLE_CLOUD_PROJECT_ID": ("google_drive", "project_id"),
        f"{ENV_PREFIX}GOOGLE_DRIVE_TOKEN_PATH": ("google_drive", "token_path"),
        f"{ENV_PREFIX}GOOGLE_DRIVE_PARENT_PATH": ("google_drive", "parent_drive_path"),
    }
    bool_overrides = {
        f"{ENV_PREFIX}GOOGLE_DRIVE_MOCK_MODE": ("google_drive", "mock_mode"),
        f"{ENV_PREFIX}FEATURE_DRIVE_MODE_ENABLED": ("features", "drive_mode_enabled"),
        f"{ENV_PREFIX}FEATURE_ADMIN_DRIVE_CACHE": ("features", "admin_drive_cache"),
        f"{ENV_PREFIX}DRIVE_MEDIA_LOCAL_CACHE": ("proofing", "drive_media_local_cache"),
    }
    int_overrides = {
        f"{ENV_PREFIX}DRIVE_THUMB_WIDTH": ("proofing", "drive_thumb_width"),
        f"{ENV_PREFIX}DRIVE_FULL_WIDTH": ("proofing", "drive_full_width"),
        f"{ENV_PREFIX}DRIVE_CACHE_MAX_MB": ("proofing", "drive_cache_max_mb"),
    }
    for env_name, (section, key) in string_overrides.items():
        value = os.environ.get(env_name)
        if value is not None and value.strip():
            _set_nested(config, section, key, value)
    for env_name, (section, key) in bool_overrides.items():
        value = os.environ.get(env_name)
        if value is not None and value.strip():
            _set_bool_nested(config, section, key, value)
    for env_name, (section, key) in int_overrides.items():
        value = os.environ.get(env_name)
        if value is not None and value.strip():
            _set_int_nested(config, section, key, value)


def resolve_path(config: dict[str, Any], raw: str | None) -> Path:
    value = str(raw or "").strip()
    if not value:
        return Path(config["_config_dir"])
    path = Path(value)
    if path.is_absolute():
        return path
    return (Path(config["_config_dir"]) / path).resolve()
