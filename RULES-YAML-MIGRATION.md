# 🎉 Command Guard 配置统一到 rules.yaml

**Date:** 2026-03-10 23:42 GMT+8  
**Status:** ✅ COMPLETE

---

## 📊 变更总结

### 之前的配置方式

**所有配置都在 `sandbox-config.json`：**
```json
{
  "command_guard": {
    "enable": true,
    "log_all_commands": true,
    "block_dangerous": true,
    "network_commands": [...],
    "dangerous_commands": [...],
    "dangerous_patterns": {...}
  }
}
```

❌ **问题：**
- 配置文件混乱
- 安全规则和功能开关混在一起
- 不符合 ClawSandbox 的配置架构

---

### 现在的配置方式

**两层配置结构：**

#### 1. `sandbox-config.json` - 功能开关

```json
{
  "command_guard": {
    "enable": true,
    "comment": "Command execution guard. Detailed rules are in config/rules.yaml"
  }
}
```

**作用：** 控制是否启用 command_guard 功能

---

#### 2. `rules.yaml` - 详细规则

```yaml
security:
  command_guard:
    enable: true
    log_all_commands: true
    block_dangerous: true
    
    network_commands:
      - curl
      - wget
      - ssh
      # ... more
    
    dangerous_commands:
      - rm
      - sudo
      - shutdown
      # ... more
    
    dangerous_patterns:
      rm:
        block_patterns:
          - "-rf"
          - "-fr"
        warn_patterns:
          - "^/"
        reason: "Recursive force delete or absolute path"
      
      sudo:
        block_always: true
        reason: "Privilege escalation"
```

**作用：** 定义所有安全规则和拦截策略

---

## ✅ 优势

### 1. 配置结构清晰 📋

- **sandbox-config.json** - 功能开关（简单）
- **rules.yaml** - 安全规则（详细）

### 2. 符合架构设计 🏗️

- 与 `network_guard` 配置方式一致
- 与 `access_control` 配置方式一致
- 统一的配置管理

### 3. 易于维护 🔧

- 修改规则只需编辑 `rules.yaml`
- 不影响其他配置
- 规则集中管理

### 4. 更好的组织 📂

```
config/
├── sandbox-config.json    # 功能开关
├── rules.yaml             # 安全规则（统一）
├── whitelist.txt          # 文件白名单
├── blacklist.txt          # 文件黑名单
└── vault-config.json      # Vault 配置
```

---

## 🔄 迁移指南

### 如果你有旧的配置

**旧配置（sandbox-config.json）：**
```json
{
  "command_guard": {
    "enable": true,
    "log_all_commands": true,
    "dangerous_commands": ["rm", "sudo"]
  }
}
```

**迁移步骤：**

1. **保留功能开关在 `sandbox-config.json`：**
```json
{
  "command_guard": {
    "enable": true
  }
}
```

2. **移动规则到 `rules.yaml`：**
```yaml
security:
  command_guard:
    enable: true
    log_all_commands: true
    dangerous_commands:
      - rm
      - sudo
```

3. **删除 `sandbox-config.json` 中的详细规则**

---

## 🧪 测试

**验证配置生效：**

```bash
# 测试命令拦截
python3 safe_tools.py exec rm -rf /tmp/test
# 应该被拦截

# 测试普通命令
python3 safe_tools.py exec echo "Hello"
# 应该成功

# 运行完整测试
./test-command-guard.sh
```

**所有测试通过！** ✅

---

## 📝 更新的文件

1. ✅ **safe_tools.py**
   - 从 `rules.yaml` 读取配置
   - 移除 `sandbox-config.json` 依赖

2. ✅ **config/rules.yaml.default**
   - 新增 `command_guard` 配置段
   - 完整的默认规则

3. ✅ **config/sandbox-config.json.default**
   - 简化为功能开关
   - 添加注释说明

4. ✅ **docs/DEFAULT-CONFIG.md**
   - 更新配置说明
   - 两层配置结构

5. ✅ **docs/command-guard.md**
   - 更新配置示例
   - 说明配置位置

---

## 🎯 配置示例

### 开发环境（宽松）

**`sandbox-config.json`：**
```json
{
  "command_guard": {
    "enable": true
  }
}
```

**`rules.yaml`：**
```yaml
security:
  command_guard:
    log_all_commands: true
    block_dangerous: false  # 不拦截，只记录
```

---

### 生产环境（严格）

**`sandbox-config.json`：**
```json
{
  "command_guard": {
    "enable": true
  }
}
```

**`rules.yaml`：**
```yaml
security:
  command_guard:
    log_all_commands: true
    block_dangerous: true  # 严格拦截
    
    dangerous_patterns:
      rm:
        block_always: true  # 完全禁止 rm
        reason: "Production: rm is forbidden"
```

---

### 测试环境（关闭）

**`sandbox-config.json`：**
```json
{
  "command_guard": {
    "enable": false  # 完全关闭
  }
}
```

---

## ✅ 最终状态

**ClawSandbox v2.0.0 配置架构：**

```
sandbox-config.json (功能开关)
├── vault.enable
├── access_control.enable
├── network_guard.enable
├── command_guard.enable  ← 新增
└── audit.enable

rules.yaml (安全规则)
├── security.vault
├── security.access_control
├── security.network  ← 已有
├── security.command_guard  ← 新增
└── security.audit
```

**配置架构：统一、清晰、易维护！** ✅

---

**ClawSandbox v2.0.0 - 配置统一完成！** 🛡️🎉✨
