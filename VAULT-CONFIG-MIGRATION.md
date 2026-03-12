# 🎉 Vault 配置移动到 vault-config.json

**Date:** 2026-03-10 23:59 GMT+8  
**Status:** ✅ COMPLETE

---

## 📊 变更总结

### 之前的配置方式

**Vault 配置在 `rules.yaml`：**

```yaml
security:
  vault:
    auto_expire: 3600
    max_size: 1024
    cleanup_interval: 300
  
  access_control:
    # ...
```

❌ **问题：**
- Vault 配置和安全规则混在一起
- 不符合"功能配置独立"原则

---

### 现在的配置方式

**Vault 配置在 `vault-config.json`：**

```json
{
  "version": "1.0",
  "endpoint": "http://localhost:9090",
  "ak": "...",
  "sk": "...",
  "security": {
    "auto_expire": 3600,
    "max_size": 1024,
    "cleanup_interval": 300
  }
}
```

**安全规则在 `rules.yaml`：**

```yaml
security:
  access_control:
    # ...
  network:
    # ...
  command_guard:
    # ...
```

✅ **优势：**
- Vault 配置独立管理
- 安全规则更清晰
- 符合配置架构设计

---

## ✅ 完成的工作

### 1. 更新 vault-config.json
- ✅ 添加 `security` 配置段
- ✅ 添加 `auto_expire` (3600 秒 = 1 小时)
- ✅ 添加 `max_size` (1024 字节 = 1KB)
- ✅ 添加 `cleanup_interval` (300 秒 = 5 分钟)
- ✅ 添加注释说明

### 2. 创建 vault-config.json.default
- ✅ 完整的默认模板
- ✅ 详细的注释说明
- ✅ 空的 ak/sk（需要初始化）

### 3. 更新 rules.yaml.default
- ✅ 移除 `vault` 配置段
- ✅ 保持其他安全规则不变

### 4. 更新 rules.yaml
- ✅ 同步 .default 的变更

---

## 📂 最终配置架构

```
ClawSandbox v2.0.0 配置架构

sandbox-config.json (功能开关)
├── vault.enable
├── access_control.enable
├── network_guard.enable
├── command_guard.enable
└── audit.enable

vault-config.json (Vault 专用配置)
├── version
├── endpoint
├── ak / sk
└── security
    ├── auto_expire          ← 从 rules.yaml 移动
    ├── max_size             ← 从 rules.yaml 移动
    └── cleanup_interval     ← 从 rules.yaml 移动

rules.yaml (安全规则)
├── security.access_control
│   ├── whitelist
│   └── blacklist
├── security.network
├── security.command_guard
└── security.audit
```

---

## 🎯 配置说明

### vault-config.json 配置项

#### 1. auto_expire (number)
- **默认：** 3600 秒（1 小时）
- **说明：** 凭证自动过期时间
- **用途：** 临时凭证的有效期

#### 2. max_size (number)
- **默认：** 1024 字节（1KB）
- **说明：** 单个凭证的最大大小
- **用途：** 防止存储过大的数据

#### 3. cleanup_interval (number)
- **默认：** 300 秒（5 分钟）
- **说明：** 清理过期凭证的间隔
- **用途：** 定期清理过期数据

---

## 📝 配置示例

### 开发环境（宽松）

```json
{
  "security": {
    "auto_expire": 7200,
    "max_size": 2048,
    "cleanup_interval": 600
  }
}
```

**说明：** 凭证有效期 2 小时，最大 2KB，每 10 分钟清理

---

### 生产环境（严格）

```json
{
  "security": {
    "auto_expire": 1800,
    "max_size": 512,
    "cleanup_interval": 180
  }
}
```

**说明：** 凭证有效期 30 分钟，最大 512 字节，每 3 分钟清理

---

### 测试环境（永久）

```json
{
  "security": {
    "auto_expire": 0,
    "max_size": 4096,
    "cleanup_interval": 0
  }
}
```

**说明：** 凭证不过期（0 = 禁用），最大 4KB，不自动清理

---

## 🔄 迁移指南

### 如果你有自定义的 rules.yaml

**步骤 1：检查是否有 vault 配置**
```bash
grep -A5 "vault:" config/rules.yaml
```

**步骤 2：如果有，复制到 vault-config.json**
```json
{
  "security": {
    "auto_expire": <your_value>,
    "max_size": <your_value>,
    "cleanup_interval": <your_value>
  }
}
```

**步骤 3：从 rules.yaml 中删除 vault 配置**
```bash
# 使用新的 rules.yaml.default
cp config/rules.yaml.default config/rules.yaml
```

---

## ✅ 最终状态

**配置分离度：100%** 🎉

- ✅ Vault 配置 - vault-config.json（独立）
- ✅ 安全规则 - rules.yaml（统一）
- ✅ 功能开关 - sandbox-config.json（简洁）

**每个配置文件职责清晰，易于管理！** 🛡️

---

**ClawSandbox v2.0.0 - Vault 配置独立完成！** 🎉✨
