# 🛡️ ClawSandbox - OpenClaw セキュリティ保護スキル

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/yourusername/claw-sandbox)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Compatible-orange.svg)](https://openclaw.ai)

**個人認証情報とコアデータの漏洩を防ぐセキュリティコンテナスキル。**

OpenClaw AI アシスタント向けの完全なセキュリティ保護システムを提供します。ClawVault 認証情報管理、ファイルアクセス制御、ネットワークセキュリティ保護、包括的な監査ログを含みます。

---

## 🌍 その他の言語

- [English](README.md)
- [中文](README.zh.md)
- [日本語](README.ja.md) ← 現在のドキュメント
- [한국어](README.ko.md)
- [Français](README.fr.md)
- [Deutsch](README.de.md)

---

## 📖 ClawSandbox とは？

ClawSandbox は、AI アシスタントと機密データの間の保護層として機能する OpenClaw 用の包括的なセキュリティスキルです。以下を通じて、偶発的な認証情報の漏洩、不正なファイルアクセス、疑わしいネットワーク操作を防ぎます：

- **ClawVault 統合** - 平文パスワードはディスクに触れない
- **ファイルアクセス制御** - ホワイトリスト/ブラックリストメカニズム
- **ネットワークセキュリティガード** - ドメインホワイトリスト + IP ブラックリスト
- **包括的な監査ログ** - すべてのセキュリティ関連アクションを追跡

AI アシスタントのセキュリティガードと考えてください - AI がミスをしても、機密データは保護されます。

---

## ⚡ クイックスタート

### インストール

```bash
cd ~/.openclaw/workspace/skills
git clone <repository-url> claw-sandbox
cd claw-sandbox
python3 install.py
```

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

## 🎯 主な機能

### 1. 認証情報管理 (ClawVault)
- サーバーサイド暗号化
- クライアントサイドストレージ（暗号化された secret_id のみ）
- 1Password 統合
- 自動有効期限

### 2. ファイルアクセス制御
- ホワイトリスト/ブラックリストメカニズム
- `.env`、`.ssh`、秘密鍵の自動保護
- リアルタイム権限チェック

### 3. ネットワークセキュリティ保護
- 内部 IP の自動ブロック（192.168.x.x、10.x.x.x）
- ドメインホワイトリスト
- 機密コマンド検出（curl、wget、ssh、git）
- 2 つのモード：enforce（ブロック）/ monitor（ログのみ）

### 4. 監査ログ
- すべての機密操作を記録
- 改ざん不可能な追加専用モード
- 分類ログ：security、file、network、command
- リモートアップロード（オプション）

---

## 📚 ドキュメント

- **[SKILL.ja.md](SKILL.ja.md)** - 完全な技術ドキュメント
- **[TESTING.md](TESTING.md)** - テストケース
- **[clawvault-client/SETUP.md](clawvault-client/SETUP.md)** - Python 環境セットアップ

---

## 🚀 使用例

### 認証情報の保存

```bash
# ClawVault を使用
python3 vault.py set API_KEY cv_abc123xyz "OpenAI API Key"

# 1Password を使用
python3 vault.py link API_KEY "OpenAI API Key"
```

### 認証情報の取得

```bash
python3 vault.py get API_KEY
```

### ファイルアクセスチェック

```bash
python3 access_control.py check ~/.ssh/id_rsa
# ❌ アクセス拒否（ブラックリスト）
```

### ネットワークセキュリティチェック

```bash
python3 network_guard.py check curl http://192.168.1.1
# ❌ IP がブラックリストにあります
```

---

## 🔒 セキュリティ機能

### 5 層セキュリティ保護

```
第1層：コマンドインジェクション検出 ✅
  ↓
第2層：危険なコマンドブラックリスト ✅
  ↓
第3層：ネットワークセキュリティチェック ✅
  ↓
第4層：ファイルアクセス制御 ✅
  ↓
第5層：監査ログ記録 ✅
```

### セキュリティ原則

**❌ 絶対に LLM に送信してはいけないもの：**
- パスワード、API キー、トークン
- SSH 秘密鍵、証明書
- データベース接続文字列
- `.env` ファイルの内容
- 個人識別情報（PII）

**✅ 正しい処理方法：**
- 認証情報はローカルスクリプトでのみ使用
- コード例ではプレースホルダーを使用
- ClawVault または 1Password で管理

---

## 📊 システム要件

- **Python**: 3.8+
- **OpenClaw**: 最新版
- **オプション**: 1Password CLI（1Password バックエンド使用時）
- **オプション**: ClawVault サーバー（ClawVault バックエンド使用時）

---

## 🤝 貢献

貢献を歓迎します！以下の方法で貢献できます：

1. このリポジトリをフォーク
2. 機能ブランチを作成（`git checkout -b feature/amazing-feature`）
3. 変更をコミット（`git commit -m 'Add amazing feature'`）
4. ブランチにプッシュ（`git push origin feature/amazing-feature`）
5. プルリクエストを開く

---

## 📄 ライセンス

このプロジェクトは MIT ライセンスの下でライセンスされています - 詳細は [LICENSE](LICENSE) ファイルを参照してください。

---

## 🙏 謝辞

- [OpenClaw](https://openclaw.ai) - AI アシスタントフレームワーク
- [1Password](https://1password.com) - 認証情報管理
- すべての貢献者とユーザー

---

## 📞 サポート

- **ドキュメント**: [SKILL.ja.md](SKILL.ja.md)
- **問題**: [GitHub Issues](https://github.com/yourusername/claw-sandbox/issues)
- **ディスカッション**: [GitHub Discussions](https://github.com/yourusername/claw-sandbox/discussions)

---

**ClawSandbox で AI アシスタントを安全に保ちましょう！** 🛡️
