# Piclira Drive Handoff

## 現状

`Piclira Drive` は独立プロジェクトではありません。  
現在は `studio_an_proofing` の中に、`Piclira Album` / `Studio AN` 向け運用コードと混在しています。

対象ディレクトリ:

- `/Volumes/Data/Script/Studio_AN/studio_an_proofing`

## Piclira Drive として既にあるもの

- Drive画像を並べる公開ギャラリー画面
- ギャラリーレイアウト切り替え
- スライドショー表示
- 写真ごとの Like / Memo 保存
- Driveフォルダ同期
- Driveキャッシュ生成
- 管理画面からの Drive モード設定

主な実装ファイル:

- `templates/drive_album.html`
- `static/drive_album.js`
- `drive.py`
- `webapp.py`
- `static/admin.js`
- `static/style.css`
- `tests/test_app.py`

## Piclira Drive として切り出す時の前提

切り出し先では、以下を分離する前提で進めるのが妥当です。

1. `Proofing` 専用UIを持ち込まない
2. `Studio AN` 固有の Sheets / Tasks / Slack / Gmail 業務処理を持ち込まない
3. `Render proofing` 用の送信フローを持ち込まない
4. `Piclira Drive` を「魅せるWebギャラリー」として独立させる

## そのまま流用できる部分

### 画面

- `templates/drive_album.html`
- `static/drive_album.js`
- `static/style.css` の drive 系スタイル

### Drive連携

- `drive.py`
- `webapp.py` の Drive 読み込み / キャッシュ / 公開URL生成部分

### 管理画面の一部

- `templates/admin.html` の drive モード用ブロック
- `static/admin.js` の drive 同期 / drive キャッシュ / drive レイアウト設定

### データ

- `models.py` のうち album / photo / feedback 系
- `config.py` / `config.example.yaml` の app / auth / google_drive / features の一部

## 持ち込まない方がよい部分

以下は `Piclira Drive` の別repoには基本不要です。

- `builder.py`
- `source_resolver.py` の Studio AN ローカル探索
- `notify.py`
- `ops_sync.py`
- `order_workflow.py`
- `sheets.py`
- `cli.py` の proofing workflow / mail / slack 承認系
- `templates/proofing.html`
- `templates/thank_you.html`
- `static/proofing.js`

## 依存する設定

最低限必要なのは以下です。

### アプリ設定

- `app.host`
- `app.port`
- `app.public_base_url`
- `app.secret_key`
- `app.db_path`
- `app.sessions_root`
- `app.drive_oauth_token_root`

### 認証

- `auth.required`
- `auth.allow_open_registration`
- `auth.registration_code`

### 機能フラグ

- `features.drive_mode_enabled`

### 統合モード

- `integration.mode`

`Piclira Drive` を独立させるなら、`integration.mode` は専用値に整理した方がよいです。  
今は `studio_an` 前提コードが残っています。

### Google Drive

- `google_drive.oauth_config`
- `google_drive.oauth_client_config`
- `google_drive.parent_drive_path`
- `google_drive.make_public`
- `google_drive.cache_root_folder_name`
- `google_drive.cache_folder_name_template`
- `google_drive.folder_name_template`

## 必要なSecrets

- Google OAuth client JSON
- Google Drive OAuth token 保存先
- Flask secret key

Studio AN 専用の以下は別repoでは通常不要です。

- Gmail credentials / token
- Slack webhook / token
- Sheets service account

## データモデル依存

切り出し時に最低限確認すること:

1. `models.py` で drive モード表示に必要なテーブルだけ抽出する
2. photo feedback が `Like / Memo` 保存に足りるか確認する
3. proofing の rating / flag / submission 前提カラムを削るか分離する

## ルーティング依存

`webapp.py` はかなり肥大化しています。  
別repoでは以下の単位で分割するのが前提です。

- `routes/public_drive.py`
- `routes/admin_drive.py`
- `services/drive_service.py`
- `services/gallery_service.py`
- `services/auth_service.py`

## 切り出し手順

1. 新repoを作る
2. Flask最小骨組みを作る
3. `drive.py` を移植
4. `drive_album.html` / `drive_album.js` / drive系CSSを移植
5. `webapp.py` から drive ルートだけ抽出
6. `models.py` から必要テーブルだけ抽出
7. `admin.html` と `admin.js` の drive 部分だけ再構成
8. Google OAuth / token 保存を接続
9. 既存テストから drive 系だけ移植
10. product名を `Piclira Drive` に統一

## 最初にやるべき整理

このまま別repoへ持っていくと `Album` と `Drive` の責務が混ざったままです。  
先に以下をやると後が軽くなります。

1. Drive用 route を分ける
2. Drive用 settings を `config` 内で独立させる
3. `style.css` から drive 専用スタイルを別CSS化する
4. `tests/test_app.py` から drive テストを別ファイル化する

## 引き継ぎ時の説明文

短く伝えるならこれで足ります。

> Piclira Drive は現時点では `studio_an_proofing` 内の drive モードとして実装されています。公開ギャラリー、Drive同期、Driveキャッシュ、簡易管理画面は既にありますが、Studio AN 向け proofing / order workflow と混在しています。別プロジェクト化する場合は、Drive表示・Drive連携・管理画面のDrive部分だけを抽出し、proofing / Slack / Gmail / Sheets / Tasks 連携は切り離す方針です。
