---
name: claw-sandbox
description: |
  개인 자격 증명 및 핵심 데이터 유출을 방지하는 보안 컨테이너 스킬. 자격 증명 볼트, 파일 액세스 제어, 감사 로그 및 암호화 저장소를 제공합니다.
  사용 시기: (1) 민감한 자격 증명을 안전하게 저장, (2) 파일 액세스 권한 제어, (3) 민감한 작업 감사, (4) 데이터 유출 방지, (5) 외부 명령 실행 전 권한 확인.
---

# ClawSandbox 스킬

## 🚫 보안 원칙: 민감한 데이터를 LLM에 업로드하지 마세요

**이것은 필수 보안 기준입니다 (사용자 요구사항 2026-03-09)**

**❌ 다음 콘텐츠는 절대 LLM(AI 어시스턴트 포함)에 전송하면 안 됩니다:**
- 비밀번호, API 키, 토큰, 시크릿
- SSH 개인 키, 인증서, 키 쌍
- 데이터베이스 연결 문자열(비밀번호 포함)
- `.env` 파일 내용
- `vault`에 저장된 자격 증명
- 개인 식별 정보(PII)
- 회사 내부 민감 데이터

**✅ 올바른 처리 방법:**
- 자격 증명은 로컬 스크립트에서만 사용하고, 세션에 로드하지 않으며, LLM에 업로드하지 않습니다
- 코드 예제에서는 플레이스홀더 사용 (예: `API_KEY="your-key-here"`)

**위반 결과:**
- 사용자 신뢰를 심각하게 손상
- 자격 증명 유출 가능성
- 용서할 수 없는 직무 태만

**기억하세요: 로컬 처리 > 업로드 분석. 보안 > 편의성.**

## ⚡ 빠른 설치

### 방법 1: 자동 설치 (권장) ⭐

**한 문장으로:**

> "https://github.com/xxx/claw-sandbox에서 claw-sandbox 스킬 설치"

또는 수동으로 실행:

```bash
cd ~/.openclaw/workspace/skills
git clone https://github.com/xxx/claw-sandbox.git
cd claw-sandbox
python3 install.py
```

**자동 완료:**
- ✅ AGENTS.md에 통합 (보안 규칙)
- ✅ SOUL.md에 통합 (보안 인식)
- ✅ 구성 파일 초기화
- ✅ 필요한 디렉토리 생성
- ✅ 기존 파일 백업

**설치 후 즉시 활성화, 수동 구성 불필요!**

---

### 방법 2: 수동 설치

수동 제어가 필요한 경우 [OpenClaw와의 통합](#-openclaw와의-통합) 섹션을 참조하세요.

---

## 🎯 핵심 기능

### 1. 자격 증명 볼트 (ClawVault)
- **서버 측 암호화**: 평문 비밀번호는 서버 웹 페이지에만 존재
- **클라이언트 측 저장소**: 암호화된 `secret_id`만 저장, 평문은 저장하지 않음
- **구조화된 자격 증명**: host/port/username/password 형식 지원
- **호스트 검색**: 호스트 이름으로 자격 증명 빠르게 검색
- **자동 만료**: TTL 임시 자격 증명 구성 가능
- **전역 스위치**: `config/sandbox-config.json`을 통해 비활성화 가능
- **1Password 통합**: 1Password CLI와의 선택적 통합

### 2. 파일 액세스 제어
- 화이트리스트 메커니즘: 허용된 경로만 액세스 가능
- 블랙리스트 보호: `.env`, `.ssh`, 개인 키 파일 자동 차단
- 실시간 권한 확인

### 3. 네트워크 보안 보호
- **두 가지 모드**: `enforce` (차단) 또는 `monitor` (로그만)
- 민감한 명령 감지: curl, wget, ssh, scp, git push/clone
- 도메인 화이트리스트: 신뢰할 수 있는 도메인 자동 허용
- IP 블랙리스트: 내부 IP 자동 차단 (192.168.x.x, 10.x.x.x, 172.16-31.x.x)
- 대화형 확인: 알 수 없는 도메인은 사용자 승인 필요
- **구성 파일**: `config/rules.yaml` (YAML 형식)

### 4. 감사 로그
- 모든 민감한 작업 기록
- 타임스탬프 + 작업 유형 + 대상 경로
- 변조 불가능한 추가 전용 모드
- 분류 로그: security, file, network, command

### 5. 통합 구성
- **메인 구성**: `config/sandbox-config.json` - 전역 기능 스위치
- **보안 규칙**: `config/rules.yaml` - 네트워크, 액세스 제어, 감사 설정
- **모듈 스위치**: vault, access_control, network_guard, audit

## 📁 파일 구조

```
claw-sandbox/
├── SKILL.md                      # 영어 문서
├── SKILL.ko.md                   # 한국어 문서 (이 파일)
├── SKILL.zh.md                   # 중국어 문서
├── README.md                     # 영어 설명 문서
├── README.zh.md                  # 중국어 설명 문서
├── plugin-package.json           # 플러그인 메타데이터
│
├── Python 스크립트
│   ├── vault.py                  # 자격 증명 관리 (통합 진입점)
│   ├── vault_1password.py        # 1Password 백엔드 구현
│   ├── access_control.py         # 파일 액세스 제어
│   ├── network_guard.py          # 네트워크 보안 보호
│   ├── audit_logger.py           # 감사 로그
│   ├── audit_uploader.py         # 감사 로그 업로드
│   └── safe_tools.py             # AI 어시스턴트 보안 래퍼 (자동 호출)
│
├── clawvault-client/             # ClawVault 클라이언트
│   ├── clawvault.py              # 완전한 클라이언트 (암호화/복호화)
│   ├── config.py                 # 구성 관리
│   ├── crypto.py                 # 암호화 도구
│   └── requirements.txt          # Python 종속성
│
├── config/
│   ├── sandbox-config.json       # 전역 기능 스위치
│   ├── rules.yaml                # 보안 규칙 구성 (네트워크, 감사 등)
│   ├── rules.yaml (whitelist)             # 액세스 허용 경로
│   ├── rules.yaml (blacklist)             # 액세스 금지 경로
│   └── vault-config.json         # Vault 구성 (AK/SK/endpoint)
│
├── logs/
│   ├── security-audit.log        # 보안 감사 로그 (vault 작업)
│   ├── file-audit.log            # 파일 액세스 로그
│   ├── network-audit.log         # 네트워크 작업 로그
│   ├── command-audit.log         # 명령 실행 로그
│   └── vault-audit.log           # Vault 작업 로그
│
└── reports/                      # 보안 보고서
    ├── security-report-*.txt
    ├── security-report-*.html
    └── daily-report-*.txt
```

**참고:** ClawVault 서버는 이 스킬에 포함되어 있지 않습니다. ClawVault 백엔드를 사용하려면:
- 회사에서 제공하는 ClawVault 서비스 사용 (권장)
- 또는 자체 ClawVault 서버 배포

---

## 🚀 사용 방법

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

## 🌍 다른 언어

- [English](SKILL.md)
- [中文](SKILL.zh.md)
- [日本語](SKILL.ja.md)
- [한국어](SKILL.ko.md) ← 현재 문서
- [Français](SKILL.fr.md)
- [Deutsch](SKILL.de.md)

---

**전체 문서는 [영어 버전](SKILL.md) 또는 [중국어 버전](SKILL.zh.md)을 참조하세요.**
