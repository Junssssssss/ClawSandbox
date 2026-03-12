---
name: claw-sandbox
description: |
  Compétence de conteneur de sécurité pour prévenir les fuites d'informations d'identification personnelles et de données essentielles. Fournit un coffre-fort d'informations d'identification, un contrôle d'accès aux fichiers, des journaux d'audit et un stockage crypté.
  Utiliser quand : (1) Stocker en toute sécurité des informations d'identification sensibles, (2) Contrôler les autorisations d'accès aux fichiers, (3) Auditer les opérations sensibles, (4) Prévenir les fuites de données, (5) Vérifier les autorisations avant l'exécution de commandes externes.
---

# Compétence ClawSandbox

## 🚫 Principe de sécurité : Ne téléchargez pas de données sensibles vers le LLM

**Ceci est une ligne de base de sécurité obligatoire (exigence utilisateur 2026-03-09)**

**❌ Le contenu suivant ne doit JAMAIS être envoyé au LLM (y compris l'assistant IA) :**
- Mots de passe, clés API, jetons, secrets
- Clés privées SSH, certificats, paires de clés
- Chaînes de connexion à la base de données (avec mots de passe)
- Contenu des fichiers `.env`
- Informations d'identification stockées dans `vault`
- Informations personnellement identifiables (PII)
- Données sensibles internes de l'entreprise

**✅ Méthode de traitement correcte :**
- Les informations d'identification ne sont utilisées que dans les scripts locaux, ne sont pas chargées dans la session et ne sont pas téléchargées vers le LLM
- Utilisez des espaces réservés dans les exemples de code (par exemple : `API_KEY="your-key-here"`)

**Conséquences de la violation :**
- Perte grave de la confiance de l'utilisateur
- Risque de fuite d'informations d'identification
- Négligence professionnelle impardonnable

**Rappelez-vous : Traitement local > Analyse par téléchargement. Sécurité > Commodité.**

## ⚡ Installation rapide

### Méthode 1 : Installation automatique (recommandée) ⭐

**En une phrase :**

> "Installer la compétence claw-sandbox depuis https://github.com/xxx/claw-sandbox"

Ou exécuter manuellement :

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/xxx/claw-sandbox.git
cd claw-sandbox
python3 install.py
```

**Complété automatiquement :**
- ✅ Intégration dans AGENTS.md (règles de sécurité)
- ✅ Intégration dans SOUL.md (conscience de sécurité)
- ✅ Initialisation des fichiers de configuration
- ✅ Création des répertoires nécessaires
- ✅ Sauvegarde des fichiers existants

**Actif immédiatement après l'installation, aucune configuration manuelle nécessaire !**

---

### Méthode 2 : Installation manuelle

Si vous avez besoin d'un contrôle manuel, consultez la section [Intégration avec OpenClaw](#-intégration-avec-openclaw).

---

## 🎯 Fonctionnalités principales

### 1. Coffre-fort d'informations d'identification (ClawVault)
- **Chiffrement côté serveur** : Les mots de passe en clair n'existent que sur la page Web du serveur
- **Stockage côté client** : Stocke uniquement le `secret_id` chiffré, jamais en clair
- **Informations d'identification structurées** : Prend en charge le format host/port/username/password
- **Recherche par hôte** : Recherche rapide des informations d'identification par nom d'hôte
- **Expiration automatique** : Informations d'identification temporaires TTL configurables
- **Commutateur global** : Peut être désactivé via `config/sandbox-config.json`
- **Intégration 1Password** : Intégration optionnelle avec 1Password CLI

### 2. Contrôle d'accès aux fichiers
- Mécanisme de liste blanche : Seuls les chemins autorisés peuvent être accédés
- Protection par liste noire : Blocage automatique des fichiers `.env`, `.ssh`, clés privées
- Vérification des autorisations en temps réel

### 3. Protection de la sécurité réseau
- **Deux modes** : `enforce` (bloquer) ou `monitor` (journal uniquement)
- Détection de commandes sensibles : curl, wget, ssh, scp, git push/clone
- Liste blanche de domaines : Autorisation automatique des domaines de confiance
- Liste noire d'IP : Blocage automatique des IP internes (192.168.x.x, 10.x.x.x, 172.16-31.x.x)
- Confirmation interactive : Les domaines inconnus nécessitent l'approbation de l'utilisateur
- **Fichier de configuration** : `config/rules.yaml` (format YAML)

### 4. Journaux d'audit
- Enregistrement de toutes les opérations sensibles
- Horodatage + type d'opération + chemin cible
- Mode ajout uniquement inaltérable
- Journaux classifiés : security, file, network, command

### 5. Configuration unifiée
- **Configuration principale** : `config/sandbox-config.json` - Commutateurs de fonctionnalités globales
- **Règles de sécurité** : `config/rules.yaml` - Paramètres réseau, contrôle d'accès, audit
- **Commutateurs de modules** : vault, access_control, network_guard, audit

## 📁 Structure des fichiers

```
claw-sandbox/
├── SKILL.md                      # Documentation anglaise
├── SKILL.fr.md                   # Documentation française (ce fichier)
├── SKILL.zh.md                   # Documentation chinoise
├── README.md                     # Documentation explicative anglaise
├── README.zh.md                  # Documentation explicative chinoise
├── plugin-package.json           # Métadonnées du plugin
│
├── Scripts Python
│   ├── vault.py                  # Gestion des informations d'identification (point d'entrée unifié)
│   ├── vault_1password.py        # Implémentation du backend 1Password
│   ├── access_control.py         # Contrôle d'accès aux fichiers
│   ├── network_guard.py          # Protection de la sécurité réseau
│   ├── audit_logger.py           # Journaux d'audit
│   ├── audit_uploader.py         # Téléchargement des journaux d'audit
│   └── safe_tools.py             # Wrapper de sécurité de l'assistant IA (appel automatique)
│
├── clawvault-client/             # Client ClawVault
│   ├── clawvault.py              # Client complet (chiffrement/déchiffrement)
│   ├── config.py                 # Gestion de la configuration
│   ├── crypto.py                 # Outils de chiffrement
│   └── requirements.txt          # Dépendances Python
│
├── config/
│   ├── sandbox-config.json       # Commutateurs de fonctionnalités globales
│   ├── rules.yaml                # Configuration des règles de sécurité (réseau, audit, etc.)
│   ├── rules.yaml (whitelist)             # Chemins d'accès autorisés
│   ├── rules.yaml (blacklist)             # Chemins d'accès interdits
│   └── vault-config.json         # Configuration Vault (AK/SK/endpoint)
│
├── logs/
│   ├── security-audit.log        # Journal d'audit de sécurité (opérations vault)
│   ├── file-audit.log            # Journal d'accès aux fichiers
│   ├── network-audit.log         # Journal des opérations réseau
│   ├── command-audit.log         # Journal d'exécution des commandes
│   └── vault-audit.log           # Journal des opérations Vault
│
└── reports/                      # Rapports de sécurité
    ├── security-report-*.txt
    ├── security-report-*.html
    └── daily-report-*.txt
```

**Remarque :** Le serveur ClawVault n'est pas inclus dans cette compétence. Pour utiliser le backend ClawVault :
- Utilisez le service ClawVault fourni par l'entreprise (recommandé)
- Ou déployez votre propre serveur ClawVault

---

## 🚀 Utilisation

### Configuration du backend Vault

**Modifier `config/sandbox-config.json` :**

```json
{
  "vault": {
    "enable": true,
    "backend": "clawvault",  // ou "1password"
    "comment": "options backend : clawvault | 1password"
  }
}
```

---

## 🌍 Autres langues

- [English](SKILL.md)
- [中文](SKILL.zh.md)
- [日本語](SKILL.ja.md)
- [한국어](SKILL.ko.md)
- [Français](SKILL.fr.md) ← Document actuel
- [Deutsch](SKILL.de.md)

---

**Pour la documentation complète, veuillez consulter la [version anglaise](SKILL.md) ou la [version chinoise](SKILL.zh.md).**
