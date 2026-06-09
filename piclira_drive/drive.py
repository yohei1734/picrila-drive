from __future__ import annotations

import hashlib
import io
import json
import re
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps
from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
import yaml

from .config import resolve_path

DRIVE_SCOPES = ["https://www.googleapis.com/auth/drive.file"]


def configured_drive_scopes(config: dict[str, Any]) -> list[str]:
    raw_scopes = config.get("google_drive", {}).get("scopes", [])
    scopes = [str(scope).strip() for scope in raw_scopes if str(scope).strip()] if isinstance(raw_scopes, list) else []
    return scopes or DRIVE_SCOPES


def google_oauth_client_config(config: dict[str, Any]) -> dict[str, Any]:
    google_cfg = config.get("google_drive", {}) if isinstance(config.get("google_drive"), dict) else {}
    client_id = str(google_cfg.get("client_id") or "").strip()
    client_secret = str(google_cfg.get("client_secret") or "").strip()
    project_id = str(google_cfg.get("project_id") or "").strip()
    if client_id and client_secret:
        return {
            "web": {
                "client_id": client_id,
                "project_id": project_id,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                "client_secret": client_secret,
                "redirect_uris": [],
                "javascript_origins": [],
            }
        }
    oauth_client_config_path = resolve_path(config, str(google_cfg.get("oauth_client_config", "")).strip())
    if not oauth_client_config_path.exists():
        raise RuntimeError(
            "Google OAuth client設定ファイルが見つかりません: "
            f"{oauth_client_config_path}。client secret JSON か環境変数を設定してください。"
        )
    return json.loads(oauth_client_config_path.read_text(encoding="utf-8"))


def drive_token_root(config: dict[str, Any]) -> Path:
    return resolve_path(config, str(config.get("app", {}).get("drive_oauth_token_root", "./output/drive_oauth_tokens")))


def drive_token_path(config: dict[str, Any], token_key: str = "default") -> Path:
    google_cfg = config.get("google_drive", {}) if isinstance(config.get("google_drive"), dict) else {}
    explicit = str(google_cfg.get("token_path") or "").strip()
    if explicit and token_key == "default":
        return resolve_google_cfg_path(Path(config["_config_dir"]), explicit)
    safe_key = re.sub(r"[^a-zA-Z0-9._-]+", "-", str(token_key or "default")).strip("-") or "default"
    return drive_token_root(config) / f"{safe_key}.json"


def load_drive_token_info(config: dict[str, Any], token_key: str = "default") -> dict[str, Any] | None:
    token_file = drive_token_path(config, token_key)
    if not token_file.exists():
        return None
    try:
        return json.loads(token_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def save_drive_token_info(config: dict[str, Any], token_info: dict[str, Any], token_key: str = "default") -> Path:
    token_file = drive_token_path(config, token_key)
    token_file.parent.mkdir(parents=True, exist_ok=True)
    token_file.write_text(json.dumps(token_info, ensure_ascii=False, indent=2), encoding="utf-8")
    return token_file


def delete_drive_token_info(config: dict[str, Any], token_key: str = "default") -> None:
    token_file = drive_token_path(config, token_key)
    if token_file.exists():
        token_file.unlink()


def build_google_oauth_flow(
    config: dict[str, Any],
    redirect_uri: str,
    state: str | None = None,
    code_verifier: str | None = None,
) -> Flow:
    flow = Flow.from_client_config(
        google_oauth_client_config(config),
        scopes=configured_drive_scopes(config),
        state=state,
        redirect_uri=redirect_uri,
    )
    if code_verifier:
        flow.code_verifier = code_verifier
    return flow


def drive_image_url(file_id: str, width: int) -> str:
    return f"https://lh3.googleusercontent.com/d/{file_id}=w{int(width)}"


def resolve_google_cfg_path(oauth_cfg_path: Path, raw_value: str) -> Path:
    raw = str(raw_value or "").strip()
    if not raw:
        return oauth_cfg_path.parent
    path = Path(raw)
    if path.is_absolute():
        return path
    candidates = [
        (oauth_cfg_path.parent / raw).resolve(),
        (oauth_cfg_path.parent.parent / raw).resolve(),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    return candidates[0]


def build_drive_service_from_credentials(creds: Credentials):
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build("drive", "v3", credentials=creds)


def build_drive_service_from_authorized_user_info(info: dict[str, Any]):
    creds = Credentials.from_authorized_user_info(info, scopes=DRIVE_SCOPES)
    return build_drive_service_from_credentials(creds)


def load_drive_service(config: dict[str, Any], authorized_user_info: dict[str, Any] | None = None):
    if authorized_user_info:
        return build_drive_service_from_authorized_user_info(authorized_user_info)
    token_info = load_drive_token_info(config, "default")
    if token_info:
        creds = Credentials.from_authorized_user_info(token_info, scopes=configured_drive_scopes(config))
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            try:
                save_drive_token_info(config, json.loads(creds.to_json()), "default")
            except (OSError, json.JSONDecodeError):
                pass
        return build_drive_service_from_credentials(creds)
    oauth_cfg_path = resolve_path(config, str(config.get("google_drive", {}).get("oauth_config", "")).strip())
    if not oauth_cfg_path.exists():
        raise RuntimeError(
            "Drive API設定ファイルが見つかりません: "
            f"{oauth_cfg_path}。RenderのSecret Fileにdrive_config.yamlを追加してください。"
        )
    oauth_cfg = yaml.safe_load(oauth_cfg_path.read_text(encoding="utf-8")) or {}
    google_cfg = oauth_cfg.get("google_drive") or oauth_cfg.get("google") or {}
    token_path = resolve_google_cfg_path(oauth_cfg_path, str(google_cfg.get("token_path", "aset/token.json")))
    if not token_path.exists():
        raise RuntimeError(
            "Drive APIトークンが見つかりません: "
            f"{token_path}。drive_config.yamlのtoken_pathとRenderのSecret Fileを確認してください。"
        )
    creds = Credentials.from_authorized_user_file(str(token_path), scopes=configured_drive_scopes(config))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        try:
            token_path.write_text(creds.to_json(), encoding="utf-8")
        except OSError:
            pass
    return build_drive_service_from_credentials(creds)


def trash_drive_file(service, file_id: str) -> dict[str, Any]:
    file_id = str(file_id or "").strip()
    if not file_id:
        raise ValueError("Drive file ID is empty")
    return (
        service.files()
        .update(fileId=file_id, body={"trashed": True}, fields="id,trashed", supportsAllDrives=True)
        .execute()
    )


def find_folder(service, parent_id: str, name: str) -> str | None:
    safe_name = name.replace("'", "\\'")
    query = (
        f"'{parent_id}' in parents and trashed=false and "
        "mimeType='application/vnd.google-apps.folder' and "
        f"name='{safe_name}'"
    )
    resp = service.files().list(
        q=query,
        pageSize=10,
        fields="files(id,name)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
    ).execute()
    files = resp.get("files", [])
    return str(files[0]["id"]) if files else None


def find_file(service, parent_id: str, name: str) -> dict[str, Any] | None:
    safe_name = name.replace("'", "\\'")
    query = (
        f"'{parent_id}' in parents and trashed=false and "
        "mimeType != 'application/vnd.google-apps.folder' and "
        f"name='{safe_name}'"
    )
    resp = service.files().list(
        q=query,
        pageSize=10,
        fields="files(id,name,webViewLink,webContentLink)",
        supportsAllDrives=True,
        includeItemsFromAllDrives=True,
    ).execute()
    files = resp.get("files", [])
    return dict(files[0]) if files else None


def ensure_folder(service, parent_id: str, name: str) -> str:
    folder_id = find_folder(service, parent_id, name)
    if folder_id:
        return folder_id
    created = service.files().create(
        body={
            "name": name,
            "mimeType": "application/vnd.google-apps.folder",
            "parents": [parent_id],
        },
        fields="id,name",
        supportsAllDrives=True,
    ).execute()
    return str(created["id"])


def resolve_drive_path(service, drive_path: str) -> str:
    parent_id = "root"
    for segment in [part.strip() for part in drive_path.split("/") if part.strip()]:
        parent_id = ensure_folder(service, parent_id, segment)
    return parent_id


def extract_drive_folder_id(raw: str) -> str:
    text = str(raw or "").strip()
    if not text:
        raise SystemExit("Drive folder URL or ID が空です")
    patterns = [
        r"/folders/([a-zA-Z0-9_-]+)",
        r"[?&]id=([a-zA-Z0-9_-]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    if re.fullmatch(r"[a-zA-Z0-9_-]{10,}", text):
        return text
    raise SystemExit(f"Drive folder URL or ID を解釈できません: {raw}")


def list_drive_folder_images(service, folder_id: str) -> list[dict[str, Any]]:
    query = f"'{folder_id}' in parents and trashed=false and mimeType contains 'image/'"
    page_token = None
    files: list[dict[str, Any]] = []
    while True:
        response = service.files().list(
            q=query,
            orderBy="name_natural",
            pageSize=1000,
            pageToken=page_token,
            fields="nextPageToken,files(id,name,mimeType,webViewLink,imageMediaMetadata(width,height))",
            supportsAllDrives=True,
            includeItemsFromAllDrives=True,
        ).execute()
        files.extend(response.get("files", []))
        page_token = response.get("nextPageToken")
        if not page_token:
            break
    return files


def get_drive_folder_meta(service, folder_id: str) -> dict[str, Any]:
    return dict(
        service.files()
        .get(
            fileId=folder_id,
            fields="id,name,webViewLink",
            supportsAllDrives=True,
        )
        .execute()
    )


def download_drive_folder_images(
    config: dict[str, Any],
    *,
    folder_url_or_id: str,
    shoot_id: str,
) -> tuple[Path, list[Path]]:
    service = load_drive_service(config)
    folder_id = extract_drive_folder_id(folder_url_or_id)
    files = list_drive_folder_images(service, folder_id)
    if not files:
        raise SystemExit(f"Drive folder に画像がありません: {folder_id}")

    download_root = resolve_path(config, str(config.get("app", {}).get("download_root", "./output/downloads")))
    target_dir = download_root / "drive_source" / f"{shoot_id}_{folder_id}"
    target_dir.mkdir(parents=True, exist_ok=True)

    downloaded: list[Path] = []
    for index, item in enumerate(files):
        file_id = str(item.get("id") or "")
        file_name = str(item.get("name") or f"drive_{index:04d}.jpg")
        safe_name = Path(file_name).name
        out_path = target_dir / safe_name
        if out_path.exists():
            downloaded.append(out_path)
            continue
        request = service.files().get_media(fileId=file_id, supportsAllDrives=True)
        with out_path.open("wb") as fh:
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                _, done = downloader.next_chunk()
        downloaded.append(out_path)
    return target_dir, downloaded


def ensure_public(service, file_id: str) -> None:
    permissions = service.permissions().list(
        fileId=file_id,
        fields="permissions(id,type,role,allowFileDiscovery)",
        supportsAllDrives=True,
    ).execute()
    for perm in permissions.get("permissions", []):
        if (
            str(perm.get("type")) == "anyone"
            and str(perm.get("role")) == "reader"
            and bool(perm.get("allowFileDiscovery")) is False
        ):
            return
    service.permissions().create(
        fileId=file_id,
        body={"type": "anyone", "role": "reader", "allowFileDiscovery": False},
        supportsAllDrives=True,
    ).execute()


def upload_file(service, parent_id: str, file_path: Path) -> dict[str, Any]:
    media = MediaFileUpload(str(file_path), resumable=True)
    created = service.files().create(
        body={"name": file_path.name, "parents": [parent_id]},
        media_body=media,
        fields="id,name,webViewLink,webContentLink",
        supportsAllDrives=True,
    ).execute()
    return dict(created)


def resize_drive_image(content: bytes, max_edge: int, quality: int) -> bytes:
    with Image.open(io.BytesIO(content)) as image:
        converted = ImageOps.exif_transpose(image).convert("RGB")
        converted.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
        output = io.BytesIO()
        converted.save(output, format="JPEG", quality=quality, optimize=True, progressive=True)
        return output.getvalue()


def download_drive_file_bytes(service, file_id: str) -> bytes:
    request = service.files().get_media(fileId=file_id, supportsAllDrives=True)
    output = io.BytesIO()
    downloader = MediaIoBaseDownload(output, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    return output.getvalue()


def upload_cache_image(
    service,
    *,
    parent_id: str,
    file_name: str,
    content: bytes,
    make_public: bool,
) -> dict[str, Any]:
    existing = find_file(service, parent_id, file_name)
    if existing:
        file_id = str(existing["id"])
        if make_public:
            ensure_public(service, file_id)
        return {
            "id": file_id,
            "name": str(existing.get("name") or file_name),
            "web_url": str(existing.get("webViewLink") or existing.get("webContentLink") or ""),
        }

    with tempfile.TemporaryDirectory() as tmp_dir:
        path = Path(tmp_dir) / file_name
        path.write_bytes(content)
        file_meta = upload_file(service, parent_id, path)
    file_id = str(file_meta["id"])
    if make_public:
        ensure_public(service, file_id)
    return {
        "id": file_id,
        "name": str(file_meta.get("name") or file_name),
        "web_url": str(file_meta.get("webViewLink") or file_meta.get("webContentLink") or ""),
    }


def build_drive_cache_set(
    config: dict[str, Any],
    *,
    service,
    source_folder_id: str,
    shoot_id: str,
    files: list[dict[str, Any]],
) -> dict[str, Any]:
    proofing_cfg = config.get("proofing", {}) or {}
    google_cfg = config.get("google_drive", {}) or {}
    thumb_width = int(proofing_cfg.get("drive_thumb_width", 1200))
    full_width = int(proofing_cfg.get("drive_full_width", 2400))
    root_name = str(google_cfg.get("cache_root_folder_name", "_proofing_cache"))
    session_name = str(google_cfg.get("cache_folder_name_template", "{shoot_id}")).format(shoot_id=shoot_id)
    make_public = bool(google_cfg.get("make_public", True))

    root_id = ensure_folder(service, source_folder_id, root_name)
    session_id = ensure_folder(service, root_id, session_name)
    thumb_folder_id = ensure_folder(service, session_id, f"w{thumb_width}")
    full_folder_id = ensure_folder(service, session_id, f"w{full_width}")

    cache: dict[str, Any] = {}
    for index, item in enumerate(files):
        source_id = str(item.get("id") or "")
        if not source_id:
            continue
        source_name = Path(str(item.get("name") or f"drive_{index:04d}.jpg")).stem
        cache_name = f"{source_name}.jpg"
        existing_thumb = find_file(service, thumb_folder_id, cache_name)
        existing_full = find_file(service, full_folder_id, cache_name)

        source_bytes = b""
        if not existing_thumb or not existing_full:
            source_bytes = download_drive_file_bytes(service, source_id)

        if existing_thumb:
            thumb_meta = upload_cache_image(
                service,
                parent_id=thumb_folder_id,
                file_name=cache_name,
                content=b"",
                make_public=make_public,
            )
        else:
            thumb_meta = upload_cache_image(
                service,
                parent_id=thumb_folder_id,
                file_name=cache_name,
                content=resize_drive_image(source_bytes, thumb_width, 86),
                make_public=make_public,
            )

        if existing_full:
            full_meta = upload_cache_image(
                service,
                parent_id=full_folder_id,
                file_name=cache_name,
                content=b"",
                make_public=make_public,
            )
        else:
            full_meta = upload_cache_image(
                service,
                parent_id=full_folder_id,
                file_name=cache_name,
                content=resize_drive_image(source_bytes, full_width, 90),
                make_public=make_public,
            )

        cache[source_id] = {
            "thumb": {
                "id": thumb_meta["id"],
                "name": thumb_meta["name"],
                "width": thumb_width,
                "url": drive_image_url(str(thumb_meta["id"]), thumb_width),
                "web_url": thumb_meta["web_url"],
            },
            "full": {
                "id": full_meta["id"],
                "name": full_meta["name"],
                "width": full_width,
                "url": drive_image_url(str(full_meta["id"]), full_width),
                "web_url": full_meta["web_url"],
            },
        }

    return {
        "root_folder_id": root_id,
        "session_folder_id": session_id,
        "thumb_folder_id": thumb_folder_id,
        "full_folder_id": full_folder_id,
        "items": cache,
    }


def upload_preview_set(
    config: dict[str, Any],
    *,
    shoot_id: str,
    session_folder_name: str,
    preview_paths: list[Path],
    parent_folder_url: str = "",
) -> dict[str, Any]:
    if bool(config.get("google_drive", {}).get("mock_mode", False)):
        public_base_url = str(config.get("app", {}).get("public_base_url", "http://127.0.0.1:8787")).rstrip("/")
        uploads: list[dict[str, Any]] = []
        for path in preview_paths:
            file_id = hashlib.md5(f"{shoot_id}:{path.name}".encode("utf-8")).hexdigest()[:16]
            media_url = f"{public_base_url}/media/{shoot_id}/{path.name}"
            uploads.append(
                {
                    "id": file_id,
                    "name": path.name,
                    "thumb_url": media_url,
                    "full_url": media_url,
                    "web_url": media_url,
                }
            )
        return {
            "folder_id": f"mock-{shoot_id}",
            "folder_url": f"{public_base_url}/admin/mock/{shoot_id}",
            "uploads": uploads,
        }

    service = load_drive_service(config)
    total = len(preview_paths)
    print(f"step: drive_upload_start total={total} shoot_id={shoot_id}", flush=True)
    parent_folder_url = str(parent_folder_url or "").strip()
    if parent_folder_url:
        parent_id = extract_drive_folder_id(parent_folder_url)
    else:
        parent_id = resolve_drive_path(service, str(config.get("google_drive", {}).get("parent_drive_path", "")))
    folder_id = ensure_folder(service, parent_id, session_folder_name)
    if bool(config.get("google_drive", {}).get("make_public", True)):
        ensure_public(service, folder_id)
    folder_meta = service.files().get(
        fileId=folder_id,
        fields="id,name,webViewLink",
        supportsAllDrives=True,
    ).execute()
    uploads: list[dict[str, Any]] = []
    for index, path in enumerate(preview_paths, start=1):
        file_meta = upload_file(service, folder_id, path)
        file_id = str(file_meta["id"])
        if bool(config.get("google_drive", {}).get("make_public", True)):
            ensure_public(service, file_id)
        uploads.append(
            {
                "id": file_id,
                "name": str(file_meta.get("name") or path.name),
                "thumb_url": drive_image_url(file_id, 1200),
                "full_url": drive_image_url(file_id, 2400),
                "web_url": str(file_meta.get("webViewLink") or file_meta.get("webContentLink") or ""),
            }
        )
        if index == total or index == 1 or index % 25 == 0:
            print(f"step: drive_upload_progress {index}/{total}", flush=True)
    print(f"step: drive_upload_done total={total} folder_id={folder_id}", flush=True)
    return {
        "folder_id": str(folder_meta["id"]),
        "folder_url": str(folder_meta.get("webViewLink") or ""),
        "uploads": uploads,
    }
