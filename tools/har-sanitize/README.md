# har-sanitize

把浏览器导出的 `.har` 抓包文件发给客服、厂商或 AI 之前，先在本地把里面的
Cookie、Authorization、token 和密码替换成 `[REDACTED]`，同时保留请求方法、
URL、头名称、状态码等排查问题真正需要的信息。

HAR 文件记录了完整 URL、请求头、Cookie 和正文，直接附件发送等于把登录会话
一起交出去。现有同类工具多为网页版或付费功能；这个是零依赖命令行版本，
可以脚本化、可以放进 CI，报告只输出分类计数、绝不打印被脱敏的值。

## 用途

- 发支持工单 / 给厂商排查前脱敏抓包文件
- 把 HAR 片段粘给 AI 分析前先清理
- `--check` 模式在提交或分享前拦截带密钥的 HAR（有发现时退出码为 1）

## 用法

```bash
# 脱敏并写出新文件（原文件不动）
python3 tools/har-sanitize/tool.py capture.har -o capture.sanitized.har

# 只检查不写文件：发现密钥退出码 1，干净退出码 0
python3 tools/har-sanitize/tool.py capture.har --check

# 管道模式
cat capture.har | python3 tools/har-sanitize/tool.py - > clean.har

# 连正文一起去掉，并补充自定义敏感字段名
python3 tools/har-sanitize/tool.py capture.har --strip-bodies --extra-name x-tenant-id

# 顺带脱敏邮箱
python3 tools/har-sanitize/tool.py capture.har --redact-emails
```

默认脱敏范围：

- `Cookie` / `Set-Cookie` 头与 cookies 数组的值（名称保留）
- `Authorization` / `Proxy-Authorization`（保留 `Bearer` 等方案词）
- 名称含 password / secret / token / api-key / csrf / session / signature
  等片段的头、URL query 参数、表单字段和 JSON 键（支持 camelCase，如 `refreshToken`）
- URL 里的 `user:password@` 密码、重定向 URL 中的敏感参数
- 正文与剩余文本中形似 JWT、Bearer token 及常见 API key 前缀的字符串

## 示例

```text
$ python3 tools/har-sanitize/tool.py capture.har -o clean.har
har-sanitize: 14 redaction(s): auth_headers=1, body_fields=2, cookies=4, ...
```

脱敏前后（节选）：

```text
"url": "https://api.example.com/login?next=/home&access_token=[REDACTED]"
{"name": "Authorization", "value": "Bearer [REDACTED]"}
{"name": "User-Agent", "value": "TestBrowser/1.0"}   ← 非敏感信息保留
```

## 已知限制

- 按名称和已知格式脱敏：自定义命名的敏感字段（如公司内部的租户 ID 头）
  需要用 `--extra-name` 补充，发送前仍应人工扫一遍输出。
- 不理解业务语义：正文里的姓名、订单号、账号 ID 等默认保留；
  不确定时用 `--strip-bodies` 直接去掉正文。
- 只处理 HAR 1.2 的常见结构（`log.entries`）；WebSocket 消息帧、
  注释字段等非常规位置只做 token 格式扫描。
- 脱敏不可逆（不保存映射），需要对照原文时请保留原文件在本地。
- 邮箱默认保留（支持工单常需要），用 `--redact-emails` 可一并脱敏。
