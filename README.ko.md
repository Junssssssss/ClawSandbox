# 🛡️ ClawSandbox - OpenClaw 보안 보호 스킬

[![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)](https://github.com/yourusername/claw-sandbox)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-Compatible-orange.svg)](https://openclaw.ai)

**개인 자격 증명 및 핵심 데이터 유출을 방지하는 보안 컨테이너 스킬.**

OpenClaw AI 어시스턴트를 위한 완전한 보안 보호 시스템을 제공합니다. ClawVault 자격 증명 관리, 파일 액세스 제어, 네트워크 보안 보호 및 포괄적인 감사 로그를 포함합니다.

---

## 🌍 다른 언어

- [English](README.md)
- [中文](README.zh.md)
- [日本語](README.ja.md)
- [한국어](README.ko.md) ← 현재 문서
- [Français](README.fr.md)
- [Deutsch](README.de.md)

---

## 📖 ClawSandbox란?

ClawSandbox는 AI 어시스턴트와 민감한 데이터 사이의 보호 계층 역할을 하는 OpenClaw용 포괄적인 보안 스킬입니다. 다음을 통해 우발적인 자격 증명 유출, 무단 파일 액세스 및 의심스러운 네트워크 작업을 방지합니다:

- **ClawVault 통합** - 평문 비밀번호는 디스크에 닿지 않음
- **파일 액세스 제어** - 화이트리스트/블랙리스트 메커니즘
- **네트워크 보안 가드** - 도메인 화이트리스트 + IP 블랙리스트
- **포괄적인 감사 로그** - 모든 보안 관련 작업 추적

AI 어시스턴트의 보안 가드로 생각하세요 - AI가 실수를 해도 민감한 데이터는 보호됩니다.

---

## ⚡ 빠른 시작

### 설치

```bash
cd ~/.openclaw/workspace/skills
git clone <repository-url> claw-sandbox
cd claw-sandbox
python3 install.py
```

### Vault 백엔드 구성

**`config/sandbox-config.json` 편집:**

```json
{
  "vault": {
    "enable": true,
    "backend": "clawvault",  // 또는 "1password"
    "comment": "backend 옵션: clawvault | 1password"
  }
}
```

---

## 🎯 주요 기능

### 1. 자격 증명 관리 (ClawVault)
- 서버 측 암호화
- 클라이언트 측 저장소 (암호화된 secret_id만)
- 1Password 통합
- 자동 만료

### 2. 파일 액세스 제어
- 화이트리스트/블랙리스트 메커니즘
- `.env`, `.ssh`, 개인 키 자동 보호
- 실시간 권한 확인

### 3. 네트워크 보안 보호
- 내부 IP 자동 차단 (192.168.x.x, 10.x.x.x)
- 도메인 화이트리스트
- 민감한 명령 감지 (curl, wget, ssh, git)
- 두 가지 모드: enforce (차단) / monitor (로그만)

### 4. 감사 로그
- 모든 민감한 작업 기록
- 변조 불가능한 추가 전용 모드
- 분류 로그: security, file, network, command
- 원격 업로드 (선택 사항)

---

## 📚 문서

- **[SKILL.ko.md](SKILL.ko.md)** - 완전한 기술 문서
- **[TESTING.md](TESTING.md)** - 테스트 케이스
- **[clawvault-client/SETUP.md](clawvault-client/SETUP.md)** - Python 환경 설정

---

## 🚀 사용 예제

### 자격 증명 저장

```bash
# ClawVault 사용
python3 vault.py set API_KEY cv_abc123xyz "OpenAI API Key"

# 1Password 사용
python3 vault.py link API_KEY "OpenAI API Key"
```

### 자격 증명 가져오기

```bash
python3 vault.py get API_KEY
```

### 파일 액세스 확인

```bash
python3 access_control.py check ~/.ssh/id_rsa
# ❌ 액세스 거부 (블랙리스트)
```

### 네트워크 보안 확인

```bash
python3 network_guard.py check curl http://192.168.1.1
# ❌ IP가 블랙리스트에 있습니다
```

---

## 🔒 보안 기능

### 5계층 보안 보호

```
제1계층: 명령 주입 감지 ✅
  ↓
제2계층: 위험한 명령 블랙리스트 ✅
  ↓
제3계층: 네트워크 보안 확인 ✅
  ↓
제4계층: 파일 액세스 제어 ✅
  ↓
제5계층: 감사 로그 기록 ✅
```

### 보안 원칙

**❌ 절대 LLM에 전송하면 안 되는 것:**
- 비밀번호, API 키, 토큰
- SSH 개인 키, 인증서
- 데이터베이스 연결 문자열
- `.env` 파일 내용
- 개인 식별 정보 (PII)

**✅ 올바른 처리 방법:**
- 자격 증명은 로컬 스크립트에서만 사용
- 코드 예제에서는 플레이스홀더 사용
- ClawVault 또는 1Password로 관리

---

## 📊 시스템 요구사항

- **Python**: 3.8+
- **OpenClaw**: 최신 버전
- **선택 사항**: 1Password CLI (1Password 백엔드 사용 시)
- **선택 사항**: ClawVault 서버 (ClawVault 백엔드 사용 시)

---

## 🤝 기여

기여를 환영합니다! 다음 방법으로 기여할 수 있습니다:

1. 이 저장소 포크
2. 기능 브랜치 생성 (`git checkout -b feature/amazing-feature`)
3. 변경 사항 커밋 (`git commit -m 'Add amazing feature'`)
4. 브랜치에 푸시 (`git push origin feature/amazing-feature`)
5. 풀 리퀘스트 열기

---

## 📄 라이센스

이 프로젝트는 MIT 라이센스에 따라 라이센스가 부여됩니다 - 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

---

## 🙏 감사의 말

- [OpenClaw](https://openclaw.ai) - AI 어시스턴트 프레임워크
- [1Password](https://1password.com) - 자격 증명 관리
- 모든 기여자와 사용자

---

## 📞 지원

- **문서**: [SKILL.ko.md](SKILL.ko.md)
- **문제**: [GitHub Issues](https://github.com/yourusername/claw-sandbox/issues)
- **토론**: [GitHub Discussions](https://github.com/yourusername/claw-sandbox/discussions)

---

**ClawSandbox로 AI 어시스턴트를 안전하게 유지하세요!** 🛡️
