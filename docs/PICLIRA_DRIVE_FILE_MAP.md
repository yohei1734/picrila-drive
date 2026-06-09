# Piclira Drive File Map

## そのまま持っていく

- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/templates/drive_album.html`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/static/drive_album.js`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/drive.py`

## 抽出して持っていく

- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/webapp.py`
  - Drive公開ページ
  - Drive管理画面
  - Drive同期API
  - DriveキャッシュAPI
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/static/admin.js`
  - Drive layout
  - Drive sync
  - Drive cache
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/templates/admin.html`
  - drive mode ブロック
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/static/style.css`
  - drive gallery
  - drive viewer
  - drive admin preview
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/models.py`
  - album / photo / feedback 系
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/config.py`
  - Driveに必要な設定ロード
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/config.example.yaml`
  - Driveに必要な設定キー

## 参考として見る

- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/tests/test_app.py`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/README.md`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/RENDER_DEPLOY.md`

## 原則として持っていかない

- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/builder.py`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/source_resolver.py`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/order_workflow.py`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/ops_sync.py`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/sheets.py`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/notify.py`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/static/proofing.js`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/templates/proofing.html`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/templates/thank_you.html`
- `/Volumes/Data/Script/Studio_AN/studio_an_proofing/templates/pending.html`

## 境界があいまいなので注意

以下は混在しています。丸ごとコピーせず、見ながら切り出してください。

- `webapp.py`
- `admin.html`
- `admin.js`
- `style.css`
- `models.py`
- `config.py`
