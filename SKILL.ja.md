---
name: claw-sandbox
description: |
  個人認証情報とコアデータの漏洩を防ぐセキュリティコンテナスキル。認証情報ボールト、ファイルアクセス制御、監査ログ、暗号化ストレージを提供します。
  使用場面：(1) 機密認証情報の安全な保存、(2) ファイルアクセス権限の制御、(3) 機密操作の監査、(4) データ漏洩の防止、(5) 外部コマンド実行前の権限チェック。
---

# ClawSandbox スキル

## 🚫 セキュリティ原則：機密データをLLMにアップロードしない

**これは必須のセキュリティベースライン（ユーザー要件 2026-03-09）**

**❌ 以下のコンテンツは絶対にLLM（AIアシスタントを含む）に送信してはいけません：**
- パスワード、APIキー、トークン、シークレット
- SSH秘密鍵、証明書、鍵ペア
- データベース接続文字列（パスワード付き）
- `.env` ファイルの内容
- `vault` に保存された認証情報
- 個人識別情報（PII）
- 会社の内部機密データ

**✅ 正しい処理方法：**
- 認証情報はローカルスクリプトでのみ使用し、セッションに読み込まず、LLMにアップロードしない
- コード例ではプレースホルダーを使用（例：`API_KEY="your-key-here"`）

**違反の結果：**
- ユーザーの信頼を深刻に損なう
- 認証情報漏洩の可能性
- 許されない職務怠慢

**覚えておいてください：ローカル処理 > アップロード分析。セキュリティ > 利便性。**

## ⚡ クイックインストール

### 方法 1：自動インストール（推奨）⭐

**一言で：**

> "https://github.com/xxx/claw-sandbox から claw-sandbox スキルをインストール"

または手動で実行：

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/xxx/claw-sandbox.git
cd claw-sandbox
python3 install.py
```

**自動完了：**
- ✅ AGENTS.md に統合（セキュリティルール）
- ✅ SOUL.md に統合（セキュリティ意識）
- ✅ 設定ファイルの初期化
- ✅ 必要なディレクトリの作成
- ✅ 既存ファイルのバックアップ

**インストール後すぐに有効、手動設定不要！**

---

### 方法 2：手動インストール

手動制御が必要な場合は、[OpenClaw との統合](#-openclaw-との統合) セクションを参照してください。

---

## 🎯 コア機能

### 1. 認証情報ボールト（ClawVault）
- **サーバーサイド暗号化**：平文パスワードはサーバーのWebページにのみ存在
- **クライアントサイドストレージ**：暗号化された `secret_id` のみを保存、平文は保存しない
- **構造化認証情報**：host/port/username/password 形式をサポート
- **ホスト検索**：ホスト名で認証情報を素早く検索
- **自動有効期限**：TTL 一時認証情報の設定可能
- **グローバルスイッチ**：`config/sandbox-config.json` で無効化可能
- **1Password 統合**：1Password CLI とのオプション統合

### 2. ファイルアクセス制御
- ホワイトリストメカニズム：許可されたパスのみアクセス可能
- ブラックリスト保護：`.env`、`.ssh`、秘密鍵ファイルを自動ブロック
- リアルタイム権限チェック

### 3. ネットワークセキュリティ保護
- **2つのモード**：`enforce`（ブロック）または `monitor`（ログのみ）
- 機密コマンド検出：curl、wget、ssh、scp、git push/clone
- ドメインホワイトリスト：信頼できるドメインを自動許可
- IP ブラックリスト：内部 IP を自動ブロック（192.168.x.x、10.x.x.x、172.16-31.x.x）
- インタラクティブ確認：未知のドメインはユーザー承認が必要
- **設定ファイル**：`config/rules.yaml`（YAML 形式）

### 4. 監査ログ
- すべての機密操作を記録
- タイムスタンプ + 操作タイプ + ターゲットパス
- 改ざん不可能な追加専用モード
- 分類ログ：security、file、network、command

### 5. 統一設定
- **メイン設定**：`config/sandbox-config.json` - グローバル機能スイッチ
- **セキュリティルール**：`config/rules.yaml` - ネットワーク、アクセス制御、監査設定
- **モジュールスイッチ**：vault、access_control、network_guard、audit

## 📁 ファイル構造

```
claw-sandbox/
├── SKILL.md                      # 英語ドキュメント
├── SKILL.ja.md                   # 日本語ドキュメント（このファイル）
├── SKILL.zh.md                   # 中国語ドキュメント
├── README.md                     # 英語説明ドキュメント
├── README.zh.md                  # 中国語説明ドキュメント
├── plugin-package.json           # プラグインメタデータ
│
├── Python スクリプト
│   ├── vault.py                  # 認証情報管理（統一エントリ）
│   ├── vault_1password.py        # 1Password バックエンド実装
│   ├── access_control.py         # ファイルアクセス制御
│   ├── network_guard.py          # ネットワークセキュリティ保護
│   ├── audit_logger.py           # 監査ログ
│   ├── audit_uploader.py         # 監査ログアップロード
│   └── safe_tools.py             # AI アシスタントセキュリティラッパー（自動呼び出し）
│
├── clawvault-client/             # ClawVault クライアント
│   ├── clawvault.py              # 完全なクライアント（暗号化/復号化）
│   ├── config.py                 # 設定管理
│   ├── crypto.py                 # 暗号化ツール
│   └── requirements.txt          # Python 依存関係
│
├── config/
│   ├── sandbox-config.json       # グローバル機能スイッチ
│   ├── rules.yaml                # セキュリティルール設定（ネットワーク、監査など）
│   ├── rules.yaml (whitelist)             # アクセス許可パス
│   ├── rules.yaml (blacklist)             # アクセス禁止パス
│   └── vault-config.json         # Vault 設定（AK/SK/endpoint）
│
├── logs/
│   ├── security-audit.log        # セキュリティ監査ログ（vault 操作）
│   ├── file-audit.log            # ファイルアクセスログ
│   ├── network-audit.log         # ネットワーク操作ログ
│   ├── command-audit.log         # コマンド実行ログ
│   └── vault-audit.log           # Vault 操作ログ
│
└── reports/                      # セキュリティレポート
    ├── security-report-*.txt
    ├── security-report-*.html
    └── daily-report-*.txt
```

**注意：** ClawVault サーバーはこのスキルに含まれていません。ClawVault バックエンドを使用するには：
- 会社提供の ClawVault サービスを使用（推奨）
- または独自の ClawVault サーバーをデプロイ

---

## 🚀 使用方法

### Vault バックエンドの設定

**`config/sandbox-config.json` を編集：**

```json
{
  "vault": {
    "enable": true,
    "backend": "clawvault",  // または "1password"
    "comment": "backend オプション: clawvault | 1password"
  }
}
```

---

## 🌍 その他の言語

- [English](SKILL.md)
- [中文](SKILL.zh.md)
- [日本語](SKILL.ja.md) ← 現在のドキュメント
- [한국어](SKILL.ko.md)
- [Français](SKILL.fr.md)
- [Deutsch](SKILL.de.md)

---

**完全なドキュメントについては、[英語版](SKILL.md) または [中国語版](SKILL.zh.md) を参照してください。**
