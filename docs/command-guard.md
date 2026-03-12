# 🛡️ Command Guard - 命令执行防护

**Version:** v2.0.0  
**Updated:** 2026-03-10

---

## 📋 功能概述

Command Guard 是 ClawSandbox 的命令执行防护模块，提供：

1. ✅ **记录所有命令** - 完整的命令执行审计
2. ✅ **拦截高危命令** - 阻止破坏性操作
3. ✅ **网络命令检查** - 验证网络访问目标
4. ✅ **可配置规则** - 自定义命令列表和拦截策略

---

## 🎯 核心功能

### 1. 记录所有命令 📝

**默认启用：** `log_all_commands: true`

**记录内容：**
- 命令名称和参数
- 执行时间
- 执行结果（SUCCESS/FAILED/BLOCKED）

**日志格式：**
```
[2026-03-10 23:29:54] EXEC_ATTEMPT | echo Hello World | CHECKING
[2026-03-10 23:29:54] EXEC | echo Hello World | SUCCESS
[2026-03-10 23:29:54] EXEC_ATTEMPT | rm -rf /tmp/test | CHECKING
[2026-03-10 23:29:54] EXEC | rm -rf /tmp/test | BLOCKED_DANGEROUS
```

**日志位置：** `logs/command-exec.log`

---

### 2. 拦截高危命令 🚫

**默认启用：** `block_dangerous: true`

#### 高危命令列表

**系统破坏类：**
- `rm -rf` - 递归强制删除
- `dd` - 磁盘直接写入
- `mkfs` - 格式化文件系统
- `fdisk` - 磁盘分区

**系统控制类：**
- `shutdown` - 关机
- `reboot` - 重启
- `halt` - 停机
- `poweroff` - 断电

**权限提升类：**
- `sudo` - 超级用户执行
- `su` - 切换用户
- `passwd` - 修改密码

**进程控制类：**
- `kill` - 终止进程
- `killall` - 批量终止
- `pkill` - 模式匹配终止

**权限修改类：**
- `chmod 777` - 危险权限
- `chown` - 修改所有者
- `chgrp` - 修改组

#### 拦截策略

**完全拦截：**
```bash
# rm -rf (递归强制删除)
$ python3 safe_tools.py exec rm -rf /tmp/test
❌ Dangerous command blocked: rm -rf

# sudo (权限提升)
$ python3 safe_tools.py exec sudo ls
❌ Dangerous command blocked: sudo (privilege escalation)

# shutdown (系统控制)
$ python3 safe_tools.py exec shutdown -h now
❌ Dangerous command blocked: shutdown
```

**警告但允许：**
```bash
# rm 单个文件（绝对路径）
$ python3 safe_tools.py exec rm /tmp/file.txt
⚠️  rm with absolute path: /tmp/file.txt
✅ Executed (with warning)

# chmod 普通权限
$ python3 safe_tools.py exec chmod 644 file.txt
⚠️  Dangerous command detected: chmod
✅ Executed (with warning)
```

**完全允许：**
```bash
# rm 单个文件（相对路径）
$ python3 safe_tools.py exec rm file.txt
✅ Safe rm operation: file.txt

# 普通命令
$ python3 safe_tools.py exec echo "Hello"
✅ Executed
```

---

### 3. 网络命令检查 🌐

**网络命令列表：**
```
curl, wget, ssh, scp, rsync, git, nc, telnet,
ftp, sftp, ping, traceroute, nslookup, dig,
netcat, socat
```

**检查内容：**
- ✅ 内网 IP 拦截（192.168.x.x, 10.x.x.x, 172.16-31.x.x）
- ✅ 域名白名单验证
- ✅ DNS 解析检查

**示例：**
```bash
# 访问公开 API（允许）
$ python3 safe_tools.py exec curl https://api.openai.com
✅ Allowed: api.openai.com

# 访问内网（拦截）
$ python3 safe_tools.py exec curl http://192.168.1.100
❌ DENIED: Internal IP blocked: 192.168.1.100
```

---

## ⚙️ 配置

### 配置文件

**主开关：** `config/sandbox-config.json`

```json
{
  "command_guard": {
    "enable": true
  }
}
```

**详细规则：** `config/rules.yaml`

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

---

### 配置说明

**两层配置结构：**

1. **sandbox-config.json** - 功能开关
   - 控制是否启用 command_guard
   - 简单的 enable/disable

2. **rules.yaml** - 详细规则
   - 所有命令列表
   - 所有匹配规则
   - 所有拦截策略

---

### 配置选项说明

#### 1. enable (boolean)
- **位置：** `sandbox-config.json` 和 `rules.yaml`
- **默认：** `true`
- **说明：** 是否启用命令防护
- **禁用后：** 所有命令直接执行，不做任何检查

#### 2. log_all_commands (boolean)
- **位置：** `rules.yaml`
- **默认：** `true`
- **说明：** 是否记录所有命令执行
- **推荐：** 保持启用，便于审计

#### 3. block_dangerous (boolean)
- **位置：** `rules.yaml`
- **默认：** `true`
- **说明：** 是否拦截高危命令
- **禁用后：** 高危命令只记录警告，不拦截

#### 4. network_commands (array)
- **位置：** `rules.yaml`
- **默认：** 16 个常见网络命令
- **说明：** 需要进行网络检查的命令列表
- **自定义：** 可添加或删除命令

#### 5. dangerous_commands (array)
- **位置：** `rules.yaml`
- **默认：** 21 个高危命令
- **说明：** 需要拦截或警告的命令列表
- **自定义：** 可添加或删除命令

#### 6. dangerous_patterns (object)
- **位置：** `rules.yaml`
- **默认：** 11 个命令的匹配规则
- **说明：** 定义每个命令的具体拦截规则
- **配置项：**
  - `block_always: true` - 总是拦截该命令
  - `block_patterns: [...]` - 匹配到任一模式则拦截
  - `warn_patterns: [...]` - 匹配到则警告但允许（支持正则）
  - `reason: "..."` - 拦截时显示的原因

**示例：**
```yaml
dangerous_patterns:
  rm:
    block_patterns:
      - "-rf"
      - "-fr"
    warn_patterns:
      - "^/"
    reason: "Recursive force delete or absolute path"
  
  shutdown:
    block_always: true
    reason: "System control"
  
  your-command:
    block_patterns:
      - "--force"
      - "--no-confirm"
    reason: "Dangerous flags"
```

**工作原理：**
1. 检查命令是否在 `dangerous_commands` 列表中
2. 如果在，查找 `dangerous_patterns` 中的规则
3. 如果有 `block_always: true`，直接拦截
4. 如果有 `block_patterns`，检查参数是否匹配，匹配则拦截
5. 如果有 `warn_patterns`，检查参数是否匹配，匹配则警告但允许
6. 如果没有匹配规则，警告但允许

---

## 📊 使用场景

### 场景 1：开发环境

**需求：** 记录所有命令，但不拦截

**配置：**
```json
{
  "command_guard": {
    "enable": true,
    "log_all_commands": true,
    "block_dangerous": false
  }
}
```

---

### 场景 2：生产环境

**需求：** 严格拦截，完整审计

**配置：**
```json
{
  "command_guard": {
    "enable": true,
    "log_all_commands": true,
    "block_dangerous": true
  }
}
```

---

### 场景 3：测试环境

**需求：** 完全放开，不做限制

**配置：**
```json
{
  "command_guard": {
    "enable": false
  }
}
```

---

## 🧪 测试

### 运行测试脚本

```bash
cd ~/.openclaw/workspace/skills/claw-sandbox
./test-command-guard.sh
```

### 测试用例

1. ✅ 普通命令（echo）- 应该成功
2. ❌ rm -rf - 应该被拦截
3. ❌ sudo - 应该被拦截
4. ❌ shutdown - 应该被拦截
5. ⚠️  rm 单个文件 - 警告但允许

---

## 📈 审计日志分析

### 查看最近的命令

```bash
tail -50 logs/command-exec.log
```

### 查找被拦截的命令

```bash
grep "BLOCKED" logs/command-exec.log
```

### 统计命令类型

```bash
awk -F'|' '{print $2}' logs/command-exec.log | sort | uniq -c | sort -rn
```

### 生成安全报告

```bash
python3 audit_report.py daily
```

---

## 🔒 安全建议

### 1. 保持 log_all_commands 启用

**原因：**
- 完整的审计追踪
- 发现异常行为
- 事后分析

### 2. 生产环境启用 block_dangerous

**原因：**
- 防止误操作
- 阻止恶意命令
- 保护系统安全

### 3. 定期审查日志

**频率：** 每天或每周

**检查内容：**
- 被拦截的命令
- 异常的命令模式
- 高频执行的命令

### 4. 自定义命令列表

**根据实际需求：**
- 添加特定的高危命令
- 移除不需要拦截的命令
- 调整网络命令列表

---

## 🆘 常见问题

### Q1: 为什么我的命令被拦截了？

**A:** 检查以下几点：
1. 命令是否在 `dangerous_commands` 列表中
2. `block_dangerous` 是否为 `true`
3. 查看日志了解具体原因

### Q2: 如何允许特定的高危命令？

**A:** 两种方式：
1. 从 `dangerous_commands` 列表中移除该命令
2. 设置 `block_dangerous: false`（不推荐）

### Q3: 日志文件太大怎么办？

**A:** 定期清理或归档：
```bash
# 归档旧日志
mv logs/command-exec.log logs/command-exec-$(date +%Y%m%d).log

# 或清空日志
> logs/command-exec.log
```

### Q4: 如何临时禁用命令防护？

**A:** 编辑配置：
```json
{
  "command_guard": {
    "enable": false
  }
}
```

---

## 📚 相关文档

- [DEFAULT-CONFIG.md](DEFAULT-CONFIG.md) - 配置说明
- [TESTING.md](../TESTING.md) - 测试用例
- [audit-log-format.md](audit-log-format.md) - 日志格式

---

**Command Guard - 让 AI 助手的命令执行更安全、更可控！** 🛡️✨
