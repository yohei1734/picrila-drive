# Piclira Drive Google OAuth setup

`Piclira Drive` 用の Google OAuth 設定値を揃えるためのメモです。

## 現在の Google Cloud project

- Project name: `Piclira Drive`
- Project ID: `lyrical-beach-498905-m5`

## OAuth consent screen

- App name: `Piclira Drive`
- User support email: `admin@piclira.com`
- Audience: `External`
- Test user: `admin@piclira.com`

本番公開までは test user を追加した状態で十分です。

## OAuth client

種別は `Web application` を使います。

必要な origin:

- `http://127.0.0.1:8787`
- `https://drive.piclira.com`

必要な redirect URI:

- `http://127.0.0.1:8787/admin/google-drive/callback`
- `https://drive.piclira.com/admin/google-drive/callback`

## Render に入れる値

Render には client JSON を置かず、環境変数で渡す前提にしています。

- `PICLIRA_DRIVE_GOOGLE_DRIVE_CLIENT_ID`
- `PICLIRA_DRIVE_GOOGLE_DRIVE_CLIENT_SECRET`
- `PICLIRA_DRIVE_GOOGLE_CLOUD_PROJECT_ID`

token 保存先は Render 永続ディスクです。

- `PICLIRA_DRIVE_GOOGLE_DRIVE_TOKEN_PATH=/var/data/drive_oauth_tokens/default.json`

## ローカル確認の流れ

1. `http://127.0.0.1:8787/admin/demo-admin-token`
2. `Google Drive を接続`
3. Google にログインして許可
4. 管理画面へ戻る
5. `Not connected` が `Connected` になる

## 本番確認の流れ

1. `https://drive.piclira.com/admin/demo-admin-token`
2. `Google Drive を接続`
3. Google にログインして許可
4. `/var/data/drive_oauth_tokens/default.json` が生成される

## 注意

今の実装は `default.json` を共通 token として扱っています。

これは最初の立ち上げには十分ですが、SaaS 化するなら後で以下を分ける必要があります。

- tenant 単位 token
- admin user 単位 token
- token revoke / reconnect 運用
