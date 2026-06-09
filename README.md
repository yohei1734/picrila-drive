# Picrila Drive

`Picrila Drive` の独立 repo 骨組みです。

現時点では `/Volumes/Data/Script/Studio_AN/studio_an_proofing` の Drive 機能から、
公開ギャラリー用の資産と Google Drive 連携コードを先に分離しています。

含めているもの:

- `piclira_drive/drive.py`
- `piclira_drive/templates/drive_album.html`
- `piclira_drive/static/drive_album.js`
- `piclira_drive/static/drive.css`
- Drive 専用の最小 Flask 構成
- 既存切り出し資料 `docs/`

まだ含めていないもの:

- `webapp.py` からの本番 Drive ルート完全移植
- `admin.js` / `admin.html` の Drive 管理 UI 抽出
- `models.py` の Drive 専用テーブル抽出
- OAuth callback / token 保存の本実装接続
- 既存 `tests/test_app.py` からの Drive テスト移植

## Render デプロイ準備

`drive.piclira.com` 前提の Render 用雛形を追加しています。

- `render.yaml`
- `.env.render.example`
- `docs/RENDER_SETUP.md`
- `docs/GOOGLE_OAUTH_SETUP.md`

Google OAuth の本番 callback は以下で揃えます。

- `https://drive.piclira.com/admin/google-drive/callback`

## セットアップ

```bash
cd /Users/yohei/Documents/Picrila
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env.local
```

## 起動

```bash
cd /Users/yohei/Documents/Picrila
source .venv/bin/activate
python app.py
```

初期状態では以下を確認できます。

- `/` : リポジトリ説明
- `/drive/demo` : Drive ギャラリーの静的デモ
- `/admin` : Drive Admin プレースホルダ

## 参照資料

- [PICLIRA_DRIVE_HANDOFF.md](/Users/yohei/Documents/Picrila/docs/PICLIRA_DRIVE_HANDOFF.md)
- [PICLIRA_DRIVE_FILE_MAP.md](/Users/yohei/Documents/Picrila/docs/PICLIRA_DRIVE_FILE_MAP.md)
- [PICLIRA_DRIVE_NEW_REPO_STRUCTURE.md](/Users/yohei/Documents/Picrila/docs/PICLIRA_DRIVE_NEW_REPO_STRUCTURE.md)
- [RENDER_SETUP.md](/Users/yohei/Documents/Picrila/docs/RENDER_SETUP.md)
- [GOOGLE_OAUTH_SETUP.md](/Users/yohei/Documents/Picrila/docs/GOOGLE_OAUTH_SETUP.md)
