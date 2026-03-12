# 🛡️ ClawSandbox - Compétence de protection de sécurité OpenClaw

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/yourusername/claw-sandbox)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Compatible-orange.svg)](https://openclaw.ai)

**Une compétence de conteneur de sécurité pour prévenir les fuites d'informations d'identification personnelles et de données essentielles.**

Fournit un système complet de protection de sécurité pour les assistants IA OpenClaw, incluant la gestion des informations d'identification ClawVault, le contrôle d'accès aux fichiers, la protection de la sécurité réseau et la journalisation d'audit complète.

---

## 🌍 Autres langues

- [English](README.md)
- [中文](README.zh.md)
- [日本語](README.ja.md)
- [한국어](README.ko.md)
- [Français](README.fr.md) ← Document actuel
- [Deutsch](README.de.md)

---

## 📖 Qu'est-ce que ClawSandbox ?

ClawSandbox est une compétence de sécurité complète pour OpenClaw qui agit comme une couche de protection entre votre assistant IA et les données sensibles. Il prévient les fuites accidentelles d'informations d'identification, l'accès non autorisé aux fichiers et les opérations réseau suspectes grâce à :

- **Intégration ClawVault** - Les mots de passe en clair ne touchent jamais le disque
- **Contrôle d'accès aux fichiers** - Mécanisme de liste blanche/noire
- **Garde de sécurité réseau** - Liste blanche de domaines + liste noire d'IP
- **Journalisation d'audit complète** - Toutes les actions liées à la sécurité sont suivies

Considérez-le comme un garde de sécurité pour votre assistant IA - il garantit que même si l'IA fait une erreur, vos données sensibles restent protégées.

---

## ⚡ Démarrage rapide

### Installation

```bash
cd ~/.openclaw/workspace/skills
git clone <repository-url> claw-sandbox
cd claw-sandbox
python3 install.py
```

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

## 🎯 Fonctionnalités principales

### 1. Gestion des informations d'identification (ClawVault)
- Chiffrement côté serveur
- Stockage côté client (secret_id chiffré uniquement)
- Intégration 1Password
- Expiration automatique

### 2. Contrôle d'accès aux fichiers
- Mécanisme de liste blanche/noire
- Protection automatique de `.env`, `.ssh`, clés privées
- Vérification des autorisations en temps réel

### 3. Protection de la sécurité réseau
- Blocage automatique des IP internes (192.168.x.x, 10.x.x.x)
- Liste blanche de domaines
- Détection de commandes sensibles (curl, wget, ssh, git)
- Deux modes : enforce (bloquer) / monitor (journal uniquement)

### 4. Journaux d'audit
- Enregistrement de toutes les opérations sensibles
- Mode ajout uniquement inaltérable
- Journaux classifiés : security, file, network, command
- Téléchargement à distance (optionnel)

---

## 📚 Documentation

- **[SKILL.fr.md](SKILL.fr.md)** - Documentation technique complète
- **[TESTING.md](TESTING.md)** - Cas de test
- **[clawvault-client/SETUP.md](clawvault-client/SETUP.md)** - Configuration de l'environnement Python

---

## 🚀 Exemples d'utilisation

### Stocker des informations d'identification

```bash
# Utiliser ClawVault
python3 vault.py set API_KEY cv_abc123xyz "OpenAI API Key"

# Utiliser 1Password
python3 vault.py link API_KEY "OpenAI API Key"
```

### Récupérer des informations d'identification

```bash
python3 vault.py get API_KEY
```

### Vérifier l'accès aux fichiers

```bash
python3 access_control.py check ~/.ssh/id_rsa
# ❌ Accès refusé (liste noire)
```

### Vérifier la sécurité réseau

```bash
python3 network_guard.py check curl http://192.168.1.1
# ❌ IP dans la liste noire
```

---

## 🔒 Fonctionnalités de sécurité

### Protection de sécurité à 5 couches

```
Couche 1 : Détection d'injection de commandes ✅
  ↓
Couche 2 : Liste noire de commandes dangereuses ✅
  ↓
Couche 3 : Vérification de la sécurité réseau ✅
  ↓
Couche 4 : Contrôle d'accès aux fichiers ✅
  ↓
Couche 5 : Enregistrement des journaux d'audit ✅
```

### Principes de sécurité

**❌ Ne jamais envoyer au LLM :**
- Mots de passe, clés API, jetons
- Clés privées SSH, certificats
- Chaînes de connexion à la base de données
- Contenu des fichiers `.env`
- Informations personnellement identifiables (PII)

**✅ Méthode de traitement correcte :**
- Les informations d'identification ne sont utilisées que dans les scripts locaux
- Utilisez des espaces réservés dans les exemples de code
- Gérez avec ClawVault ou 1Password

---

## 📊 Exigences système

- **Python** : 3.8+
- **OpenClaw** : Dernière version
- **Optionnel** : 1Password CLI (lors de l'utilisation du backend 1Password)
- **Optionnel** : Serveur ClawVault (lors de l'utilisation du backend ClawVault)

---

## 🤝 Contribution

Les contributions sont les bienvenues ! Vous pouvez contribuer de la manière suivante :

1. Forker ce dépôt
2. Créer une branche de fonctionnalité (`git checkout -b feature/amazing-feature`)
3. Commiter vos modifications (`git commit -m 'Add amazing feature'`)
4. Pousser vers la branche (`git push origin feature/amazing-feature`)
5. Ouvrir une Pull Request

---

## 📄 Licence

Ce projet est sous licence MIT - voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

## 🙏 Remerciements

- [OpenClaw](https://openclaw.ai) - Framework d'assistant IA
- [1Password](https://1password.com) - Gestion des informations d'identification
- Tous les contributeurs et utilisateurs

---

## 📞 Support

- **Documentation** : [SKILL.fr.md](SKILL.fr.md)
- **Problèmes** : [GitHub Issues](https://github.com/yourusername/claw-sandbox/issues)
- **Discussions** : [GitHub Discussions](https://github.com/yourusername/claw-sandbox/discussions)

---

**Gardez votre assistant IA en sécurité avec ClawSandbox !** 🛡️
