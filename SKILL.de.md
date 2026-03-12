---
name: claw-sandbox
description: |
  Sicherheitscontainer-Fähigkeit zur Verhinderung von Lecks persönlicher Anmeldeinformationen und Kerndaten. Bietet Anmeldeinformations-Tresor, Dateizugriffskontrolle, Audit-Protokolle und verschlüsselten Speicher.
  Verwendung: (1) Sichere Speicherung sensibler Anmeldeinformationen, (2) Kontrolle von Dateizugriffsberechtigungen, (3) Audit sensibler Operationen, (4) Verhinderung von Datenlecks, (5) Berechtigungsprüfung vor Ausführung externer Befehle.
---

# ClawSandbox Fähigkeit

## 🚫 Sicherheitsprinzip: Laden Sie keine sensiblen Daten in das LLM hoch

**Dies ist eine obligatorische Sicherheitsbasislinie (Benutzeranforderung 2026-03-09)**

**❌ Der folgende Inhalt darf NIEMALS an das LLM (einschließlich KI-Assistent) gesendet werden:**
- Passwörter, API-Schlüssel, Token, Geheimnisse
- SSH-Privatschlüssel, Zertifikate, Schlüsselpaare
- Datenbankverbindungszeichenfolgen (mit Passwörtern)
- Inhalt von `.env`-Dateien
- In `vault` gespeicherte Anmeldeinformationen
- Personenbezogene Daten (PII)
- Interne sensible Unternehmensdaten

**✅ Korrekte Verarbeitungsmethode:**
- Anmeldeinformationen werden nur in lokalen Skripten verwendet, nicht in die Sitzung geladen und nicht in das LLM hochgeladen
- Verwenden Sie Platzhalter in Codebeispielen (z.B.: `API_KEY="your-key-here"`)

**Folgen bei Verstößen:**
- Schwerwiegender Verlust des Benutzervertrauens
- Risiko von Anmeldeinformationslecks
- Unverzeihliche Pflichtverletzung

**Denken Sie daran: Lokale Verarbeitung > Upload-Analyse. Sicherheit > Bequemlichkeit.**

## ⚡ Schnellinstallation

### Methode 1: Automatische Installation (empfohlen) ⭐

**In einem Satz:**

> "Installiere die claw-sandbox Fähigkeit von https://github.com/xxx/claw-sandbox"

Oder manuell ausführen:

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/xxx/claw-sandbox.git
cd claw-sandbox
python3 install.py
```

**Automatisch abgeschlossen:**
- ✅ Integration in AGENTS.md (Sicherheitsregeln)
- ✅ Integration in SOUL.md (Sicherheitsbewusstsein)
- ✅ Initialisierung der Konfigurationsdateien
- ✅ Erstellung erforderlicher Verzeichnisse
- ✅ Sicherung vorhandener Dateien

**Sofort nach der Installation aktiv, keine manuelle Konfiguration erforderlich!**

---

### Methode 2: Manuelle Installation

Wenn Sie manuelle Kontrolle benötigen, siehe Abschnitt [Integration mit OpenClaw](#-integration-mit-openclaw).

---

## 🎯 Kernfunktionen

### 1. Anmeldeinformations-Tresor (ClawVault)
- **Serverseitige Verschlüsselung**: Klartextpasswörter existieren nur auf der Server-Webseite
- **Clientseitige Speicherung**: Speichert nur verschlüsselte `secret_id`, niemals Klartext
- **Strukturierte Anmeldeinformationen**: Unterstützt host/port/username/password Format
- **Host-Suche**: Schnelle Suche nach Anmeldeinformationen nach Hostname
- **Automatischer Ablauf**: Konfigurierbare TTL-temporäre Anmeldeinformationen
- **Globaler Schalter**: Kann über `config/sandbox-config.json` deaktiviert werden
- **1Password-Integration**: Optionale Integration mit 1Password CLI

### 2. Dateizugriffskontrolle
- Whitelist-Mechanismus: Nur erlaubte Pfade können zugegriffen werden
- Blacklist-Schutz: Automatische Blockierung von `.env`, `.ssh`, Privatschlüsseldateien
- Echtzeit-Berechtigungsprüfung

### 3. Netzwerksicherheitsschutz
- **Zwei Modi**: `enforce` (blockieren) oder `monitor` (nur protokollieren)
- Erkennung sensibler Befehle: curl, wget, ssh, scp, git push/clone
- Domain-Whitelist: Automatische Erlaubnis vertrauenswürdiger Domains
- IP-Blacklist: Automatische Blockierung interner IPs (192.168.x.x, 10.x.x.x, 172.16-31.x.x)
- Interaktive Bestätigung: Unbekannte Domains erfordern Benutzergenehmigung
- **Konfigurationsdatei**: `config/rules.yaml` (YAML-Format)

### 4. Audit-Protokolle
- Aufzeichnung aller sensiblen Operationen
- Zeitstempel + Operationstyp + Zielpfad
- Unveränderlicher Nur-Anhängen-Modus
- Klassifizierte Protokolle: security, file, network, command

### 5. Einheitliche Konfiguration
- **Hauptkonfiguration**: `config/sandbox-config.json` - Globale Funktionsschalter
- **Sicherheitsregeln**: `config/rules.yaml` - Netzwerk-, Zugriffskontroll-, Audit-Einstellungen
- **Modulschalter**: vault, access_control, network_guard, audit

## 📁 Dateistruktur

```
claw-sandbox/
├── SKILL.md                      # Englische Dokumentation
├── SKILL.de.md                   # Deutsche Dokumentation (diese Datei)
├── SKILL.zh.md                   # Chinesische Dokumentation
├── README.md                     # Englische Erklärungsdokumentation
├── README.zh.md                  # Chinesische Erklärungsdokumentation
├── plugin-package.json           # Plugin-Metadaten
│
├── Python-Skripte
│   ├── vault.py                  # Anmeldeinformationsverwaltung (einheitlicher Einstiegspunkt)
│   ├── vault_1password.py        # 1Password-Backend-Implementierung
│   ├── access_control.py         # Dateizugriffskontrolle
│   ├── network_guard.py          # Netzwerksicherheitsschutz
│   ├── audit_logger.py           # Audit-Protokolle
│   ├── audit_uploader.py         # Audit-Protokoll-Upload
│   └── safe_tools.py             # KI-Assistenten-Sicherheits-Wrapper (automatischer Aufruf)
│
├── clawvault-client/             # ClawVault-Client
│   ├── clawvault.py              # Vollständiger Client (Verschlüsselung/Entschlüsselung)
│   ├── config.py                 # Konfigurationsverwaltung
│   ├── crypto.py                 # Verschlüsselungstools
│   └── requirements.txt          # Python-Abhängigkeiten
│
├── config/
│   ├── sandbox-config.json       # Globale Funktionsschalter
│   ├── rules.yaml                # Sicherheitsregelkonfiguration (Netzwerk, Audit usw.)
│   ├── rules.yaml (whitelist)             # Zugriff erlaubte Pfade
│   ├── rules.yaml (blacklist)             # Zugriff verbotene Pfade
│   └── vault-config.json         # Vault-Konfiguration (AK/SK/endpoint)
│
├── logs/
│   ├── security-audit.log        # Sicherheits-Audit-Protokoll (vault-Operationen)
│   ├── file-audit.log            # Dateizugriffs-Protokoll
│   ├── network-audit.log         # Netzwerkoperations-Protokoll
│   ├── command-audit.log         # Befehlsausführungs-Protokoll
│   └── vault-audit.log           # Vault-Operations-Protokoll
│
└── reports/                      # Sicherheitsberichte
    ├── security-report-*.txt
    ├── security-report-*.html
    └── daily-report-*.txt
```

**Hinweis:** Der ClawVault-Server ist nicht in dieser Fähigkeit enthalten. Um das ClawVault-Backend zu verwenden:
- Verwenden Sie den von der Firma bereitgestellten ClawVault-Service (empfohlen)
- Oder stellen Sie Ihren eigenen ClawVault-Server bereit

---

## 🚀 Verwendung

### Vault-Backend konfigurieren

**Bearbeiten Sie `config/sandbox-config.json`:**

```json
{
  "vault": {
    "enable": true,
    "backend": "clawvault",  // oder "1password"
    "comment": "backend Optionen: clawvault | 1password"
  }
}
```

---

## 🌍 Andere Sprachen

- [English](SKILL.md)
- [中文](SKILL.zh.md)
- [日本語](SKILL.ja.md)
- [한국어](SKILL.ko.md)
- [Français](SKILL.fr.md)
- [Deutsch](SKILL.de.md) ← Aktuelle Dokumentation

---

**Für die vollständige Dokumentation siehe [englische Version](SKILL.md) oder [chinesische Version](SKILL.zh.md).**
