# 🛡️ ClawSandbox - OpenClaw Sicherheitsschutz-Fähigkeit

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/yourusername/claw-sandbox)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Compatible-orange.svg)](https://openclaw.ai)

**Eine Sicherheitscontainer-Fähigkeit zur Verhinderung von Lecks persönlicher Anmeldeinformationen und Kerndaten.**

Bietet ein vollständiges Sicherheitsschutzsystem für OpenClaw KI-Assistenten, einschließlich ClawVault-Anmeldeinformationsverwaltung, Dateizugriffskontrolle, Netzwerksicherheitsschutz und umfassender Audit-Protokollierung.

---

## 🌍 Andere Sprachen

- [English](README.md)
- [中文](README.zh.md)
- [日本語](README.ja.md)
- [한국어](README.ko.md)
- [Français](README.fr.md)
- [Deutsch](README.de.md) ← Aktuelles Dokument

---

## 📖 Was ist ClawSandbox?

ClawSandbox ist eine umfassende Sicherheitsfähigkeit für OpenClaw, die als Schutzschicht zwischen Ihrem KI-Assistenten und sensiblen Daten fungiert. Es verhindert versehentliche Lecks von Anmeldeinformationen, unbefugten Dateizugriff und verdächtige Netzwerkoperationen durch:

- **ClawVault-Integration** - Klartextpasswörter berühren niemals die Festplatte
- **Dateizugriffskontrolle** - Whitelist/Blacklist-Mechanismus
- **Netzwerksicherheitswächter** - Domain-Whitelist + IP-Blacklist
- **Umfassende Audit-Protokollierung** - Alle sicherheitsrelevanten Aktionen werden verfolgt

Betrachten Sie es als Sicherheitswächter für Ihren KI-Assistenten - es stellt sicher, dass selbst wenn die KI einen Fehler macht, Ihre sensiblen Daten geschützt bleiben.

---

## ⚡ Schnellstart

### Installation

```bash
cd ~/.openclaw/workspace/skills
git clone <repository-url> claw-sandbox
cd claw-sandbox
python3 install.py
```

### Vault-Backend konfigurieren

**`config/sandbox-config.json` bearbeiten:**

```json
{
  "vault": {
    "enable": true,
    "backend": "clawvault",  // oder "1password"
    "comment": "backend-Optionen: clawvault | 1password"
  }
}
```

---

## 🎯 Hauptfunktionen

### 1. Anmeldeinformationsverwaltung (ClawVault)
- Serverseitige Verschlüsselung
- Clientseitige Speicherung (nur verschlüsselte secret_id)
- 1Password-Integration
- Automatischer Ablauf

### 2. Dateizugriffskontrolle
- Whitelist/Blacklist-Mechanismus
- Automatischer Schutz von `.env`, `.ssh`, Privatschlüsseln
- Echtzeit-Berechtigungsprüfung

### 3. Netzwerksicherheitsschutz
- Automatische Blockierung interner IPs (192.168.x.x, 10.x.x.x)
- Domain-Whitelist
- Erkennung sensibler Befehle (curl, wget, ssh, git)
- Zwei Modi: enforce (blockieren) / monitor (nur protokollieren)

### 4. Audit-Protokolle
- Aufzeichnung aller sensiblen Operationen
- Unveränderlicher Nur-Anhängen-Modus
- Klassifizierte Protokolle: security, file, network, command
- Remote-Upload (optional)

---

## 📚 Dokumentation

- **[SKILL.de.md](SKILL.de.md)** - Vollständige technische Dokumentation
- **[TESTING.md](TESTING.md)** - Testfälle
- **[clawvault-client/SETUP.md](clawvault-client/SETUP.md)** - Python-Umgebungseinrichtung

---

## 🚀 Verwendungsbeispiele

### Anmeldeinformationen speichern

```bash
# ClawVault verwenden
python3 vault.py set API_KEY cv_abc123xyz "OpenAI API Key"

# 1Password verwenden
python3 vault.py link API_KEY "OpenAI API Key"
```

### Anmeldeinformationen abrufen

```bash
python3 vault.py get API_KEY
```

### Dateizugriff prüfen

```bash
python3 access_control.py check ~/.ssh/id_rsa
# ❌ Zugriff verweigert (Blacklist)
```

### Netzwerksicherheit prüfen

```bash
python3 network_guard.py check curl http://192.168.1.1
# ❌ IP in der Blacklist
```

---

## 🔒 Sicherheitsfunktionen

### 5-Schichten-Sicherheitsschutz

```
Schicht 1: Befehlsinjektionserkennung ✅
  ↓
Schicht 2: Blacklist gefährlicher Befehle ✅
  ↓
Schicht 3: Netzwerksicherheitsprüfung ✅
  ↓
Schicht 4: Dateizugriffskontrolle ✅
  ↓
Schicht 5: Audit-Protokollierung ✅
```

### Sicherheitsprinzipien

**❌ Niemals an LLM senden:**
- Passwörter, API-Schlüssel, Token
- SSH-Privatschlüssel, Zertifikate
- Datenbankverbindungszeichenfolgen
- Inhalt von `.env`-Dateien
- Personenbezogene Daten (PII)

**✅ Korrekte Verarbeitungsmethode:**
- Anmeldeinformationen werden nur in lokalen Skripten verwendet
- Verwenden Sie Platzhalter in Codebeispielen
- Verwalten Sie mit ClawVault oder 1Password

---

## 📊 Systemanforderungen

- **Python**: 3.8+
- **OpenClaw**: Neueste Version
- **Optional**: 1Password CLI (bei Verwendung des 1Password-Backends)
- **Optional**: ClawVault-Server (bei Verwendung des ClawVault-Backends)

---

## 🤝 Beitragen

Beiträge sind willkommen! Sie können auf folgende Weise beitragen:

1. Dieses Repository forken
2. Feature-Branch erstellen (`git checkout -b feature/amazing-feature`)
3. Änderungen committen (`git commit -m 'Add amazing feature'`)
4. Zum Branch pushen (`git push origin feature/amazing-feature`)
5. Pull Request öffnen

---

## 📄 Lizenz

Dieses Projekt ist unter der MIT-Lizenz lizenziert - siehe die Datei [LICENSE](LICENSE) für Details.

---

## 🙏 Danksagungen

- [OpenClaw](https://openclaw.ai) - KI-Assistenten-Framework
- [1Password](https://1password.com) - Anmeldeinformationsverwaltung
- Alle Mitwirkenden und Benutzer

---

## 📞 Support

- **Dokumentation**: [SKILL.de.md](SKILL.de.md)
- **Probleme**: [GitHub Issues](https://github.com/yourusername/claw-sandbox/issues)
- **Diskussionen**: [GitHub Discussions](https://github.com/yourusername/claw-sandbox/discussions)

---

**Halten Sie Ihren KI-Assistenten mit ClawSandbox sicher!** 🛡️
