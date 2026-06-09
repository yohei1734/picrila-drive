# Piclira Drive Render setup

`Piclira Drive` を `drive.piclira.com` で公開するための最小手順です。

## 1. この repo を Render に接続

- Render で `New +` -> `Web Service`
- 対象 repo: `Picrila`
- Blueprint を使う場合は repo 直下の `render.yaml` をそのまま利用
- 手動作成の場合:
  - Runtime: `Python`
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `gunicorn --bind 0.0.0.0:$PORT wsgi:app`

## 2. 永続ディスクを必ず付ける

以下は Render の ephemeral filesystem に置かない方がいいです。

- SQLite DB
- OAuth token
- session file
- download cache

そのため `render.yaml` では `/var/data` にマウントしています。

## 3. Render に入れる環境変数

最低限必要なのは以下です。

- `PICLIRA_DRIVE_PUBLIC_BASE_URL=https://drive.piclira.com`
- `PICLIRA_DRIVE_SECRET_KEY=<Render generate>`
- `PICLIRA_DRIVE_GOOGLE_DRIVE_CLIENT_ID=<Google OAuth client id>`
- `PICLIRA_DRIVE_GOOGLE_DRIVE_CLIENT_SECRET=<Google OAuth client secret>`
- `PICLIRA_DRIVE_GOOGLE_CLOUD_PROJECT_ID=lyrical-beach-498905-m5`

永続化パスは `render.yaml` 側で設定済みです。

## 4. Google Cloud 側で揃える値

OAuth client の設定は次で揃える。

- Authorized JavaScript origins
  - `https://drive.piclira.com`
- Authorized redirect URIs
  - `https://drive.piclira.com/admin/google-drive/callback`

ローカル確認用は別で残してよいです。

- `http://127.0.0.1:8787`
- `http://127.0.0.1:8787/admin/google-drive/callback`

## 5. Render の独自ドメイン

Render 側で service 作成後に Custom Domain へ以下を追加します。

- `drive.piclira.com`

その後、ムームードメイン側 DNS で Render 指定値を設定します。

`piclira.com` の apex と `drive.piclira.com` の用途は分ける前提です。

- `drive.piclira.com`: Piclira Drive
- `piclira.com`: 会社/製品トップまたは後で Album 側

## 6. 初回デプロイ後の接続確認

1. `https://drive.piclira.com/admin/demo-admin-token`
2. `Google Drive を接続`
3. Google OAuth 完了
4. `/var/data/drive_oauth_tokens/default.json` が生成される

## 7. 未解決の実装項目

この段階では Render に載せても、まだ最低限の骨組みです。

- demo session を本番用のデータモデルに置き換える
- token を session 単位で持つか tenant 単位で持つかを確定する
- 実 Drive 同期処理を管理画面から呼べるようにする
- album 本体との責務分離を詰める
