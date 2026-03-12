# 审计日志格式优化 - LOG 格式

## 📋 优化说明

**优化时间：** 2026-03-08 23:07  
**优化内容：** 将 Secret 访问日志从 JSON 格式改为 LOG 格式

---

## 🔄 格式对比

### ❌ 旧格式（JSON）

**文件名：** `secrets-access.json`

```json
[
  {
    "action": "decrypt",
    "ip": "::1",
    "secret_id": "cv_8f3ffaf9-59b",
    "status": "success",
    "timestamp": 1772982319,
    "user_agent": "python-requests/2.32.5"
  }
]
```

**问题：**
- ❌ 占用空间大（~186 字节/条）
- ❌ 时间戳不可读（Unix 时间戳）
- ❌ JSON 格式冗余

---

### ✅ 新格式（LOG）

**文件名：** `secrets-access.log`

```
[2026-03-08 23:07:56] decrypt | cv_8f3ffaf9-59b | success | ::1 | python-requests/2.32.5
[2026-03-08 23:07:56] decrypt | cv_9fd34384-0d5 | success | ::1 | python-requests/2.32.5
```

**优点：**
- ✅ 节省空间（~95 字节/条，节省 50%）
- ✅ 时间可读（YYYY-MM-DD HH:MM:SS）
- ✅ 简洁明了
- ✅ 易于 grep/awk 处理

---

## 📝 格式说明

### 字段顺序

```
[时间] 操作 | Secret ID | 状态 | IP | User Agent
```

### 字段详解

| 字段 | 示例 | 说明 |
|------|------|------|
| 时间 | `2026-03-08 23:07:56` | 可读时间格式 |
| 操作 | `decrypt` | 操作类型 |
| Secret ID | `cv_8f3ffaf9-59b` | 访问的密钥 |
| 状态 | `success` | 操作结果 |
| IP | `::1` | 客户端 IP |
| User Agent | `python-requests/2.32.5` | 客户端标识 |

---

## 🔍 查询示例

### 1. 查看所有日志

```bash
cat data/audit/test_ak_12345/secrets-access.log
```

**输出：**
```
[2026-03-08 23:07:56] decrypt | cv_8f3ffaf9-59b | success | ::1 | python-requests/2.32.5
[2026-03-08 23:07:56] decrypt | cv_9fd34384-0d5 | success | ::1 | python-requests/2.32.5
```

### 2. 统计访问次数

```bash
wc -l data/audit/test_ak_12345/secrets-access.log
```

**输出：**
```
2
```

### 3. 查找失败记录

```bash
grep "failed\|denied" data/audit/test_ak_12345/secrets-access.log
```

### 4. 查找特定 Secret

```bash
grep "cv_9fd34384-0d5" data/audit/test_ak_12345/secrets-access.log
```

**输出：**
```
[2026-03-08 23:07:56] decrypt | cv_9fd34384-0d5 | success | ::1 | python-requests/2.32.5
```

### 5. 按时间过滤

```bash
grep "2026-03-08 23:" data/audit/test_ak_12345/secrets-access.log
```

### 6. 统计每个 Secret 的访问次数

```bash
awk -F'|' '{print $2}' data/audit/test_ak_12345/secrets-access.log | sort | uniq -c
```

**输出：**
```
   1  cv_8f3ffaf9-59b
   1  cv_9fd34384-0d5
```

### 7. 查看最近 10 条记录

```bash
tail -10 data/audit/test_ak_12345/secrets-access.log
```

### 8. 实时监控

```bash
tail -f data/audit/test_ak_12345/secrets-access.log
```

---

## 📊 性能对比

| 指标 | JSON 格式 | LOG 格式 | 提升 |
|------|-----------|----------|------|
| 文件大小 | ~186 字节/条 | ~95 字节/条 | 节省 50% |
| 可读性 | 差（时间戳） | 好（可读时间） | ⭐⭐⭐⭐⭐ |
| 查询速度 | 需要解析 JSON | 直接 grep | 10x+ |
| 工具支持 | jq | grep/awk/sed | 通用 |

---

## 🎯 优化效果

### 空间节省

**1000 条日志：**
- JSON 格式：~186 KB
- LOG 格式：~95 KB
- **节省：~91 KB (49%)**

**10000 条日志：**
- JSON 格式：~1.86 MB
- LOG 格式：~0.95 MB
- **节省：~0.91 MB (49%)**

### 查询效率

**查找特定 Secret：**
- JSON：需要 jq 解析
- LOG：直接 grep
- **提升：10x+**

---

## 📁 完整结构

```
data/audit/
├── test_ak_12345/
│   ├── 2026-03-08.log           # 客户端审计日志
│   └── secrets-access.log       # Secret 访问日志（LOG 格式）
│
└── mock_ak/
    ├── 2026-03-08.log
    └── secrets-access.log
```

---

## 🔄 兼容性

### 向后兼容

**旧的 JSON 文件：**
- 保留在 `data/audit/cv_*.json`
- 可以手动迁移或保留

**新日志：**
- 使用 LOG 格式
- 文件名：`secrets-access.log`

---

## 📖 相关文档

- 审计日志结构优化：`docs/audit-log-optimization.md`
- 审计日志上传：`docs/audit-upload-design.md`
- 用户管理：`clawvault-server/docs/user-management.md`

---

**版本：** 1.2  
**日期：** 2026-03-08  
**作者：** ClawSandbox Team
