# Piclira Drive New Repo Structure

## 推奨構成

```text
piclira_drive/
  app.py
  wsgi.py
  requirements.txt
  README.md
  .env.example
  config/
    config.example.yaml
  piclira_drive/
    __init__.py
    config.py
    models.py
    db.py
    routes/
      auth.py
      public_drive.py
      admin_drive.py
    services/
      drive_service.py
      gallery_service.py
      auth_service.py
    templates/
      base.html
      auth.html
      drive_album.html
      admin_drive.html
      error_page.html
      not_found.html
    static/
      drive_album.js
      admin_drive.js
      drive.css
      base.css
      piclira-logo.png
  tests/
    test_drive_public.py
    test_drive_admin.py
    test_drive_auth.py
```

## この構成にする理由

- `Album` と `Drive` の責務を分けられる
- `webapp.py` の肥大化を止められる
- Drive表示と管理画面を別routeにできる
- Studio AN 専用の order workflow と分離できる
- 後で SaaS 化しやすい

## 最低限のMVP

新repoで最初に動けばよいのは以下です。

1. ログイン
2. Google Drive 連携
3. Driveフォルダ指定
4. ギャラリー公開
5. 管理画面でレイアウト変更
6. Like / Memo 保存

## 後回しでよいもの

- 高度な管理分析
- 課金機能
- 多テナント請求
- Render本番運用の業務自動化
- Studio AN 専用 order / tasks / sheets 連携

## 別repoで最初に消すべき結合

1. `proofing` という名称
2. `Studio AN` 固有パス
3. `SmugMug` fallback
4. Gmail通知
5. Slack承認
6. Sheets更新
7. Tasks更新

## 命名方針

- プロダクト名: `Piclira Drive`
- 公開ギャラリー: `Drive Gallery`
- 管理画面: `Drive Admin`
- 旧 `proofing` という文言は除去

## デプロイ方針

最初は Render で十分です。  
ただし repo 分離時点で以下は分けてください。

- app config
- secret management
- Drive OAuth client
- token storage path
- DB path

## 引き継ぎ時にセットで渡すべきもの

1. この文書
2. `PICLIRA_DRIVE_HANDOFF.md`
3. `PICLIRA_DRIVE_FILE_MAP.md`
4. 現行 `config.example.yaml`
5. 現行 `tests/test_app.py` の drive 関連ケース
