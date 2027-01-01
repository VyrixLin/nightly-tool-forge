# transcript-audit

AI 编程 agent 的会话记录（Claude Code / Codex 等的 JSONL）会悄悄存下它看过的一切：shell 输出、文件内容、令牌、数据库连接串。把会话文件发到工单里、分享给别人或决定删不删之前，先在本地看清里面有什么——**只报计数，绝不打印任何值**。

An agent session transcript quietly stores everything the agent saw. Audit it locally before sharing: counts only, values never printed, file never modified.

## 用途

- 统计行数、解析成功/坏 JSON 行数（坏行给行号，不静默跳过）。
- 按行类型计数（user / assistant / tool_call / tool_output 等，兼容 Claude Code、Codex 与通用 JSONL 的常见形状）。
- 报告 tool output 占全文字符的比例，以及最大的 5 行（行号+大小+类型），定位体积膨胀来源。
- 按类别统计疑似密钥（private key、JWT、API key、Bearer、URL 凭据、`password=` 类赋值）与个人信息（邮箱、内地/香港手机号、IPv4），密钥给行号方便自己去看，值永不输出。
- `--check` 发现疑似密钥时退出码 1，可放进脚本；`--no-line-numbers` 让报告更适合直接贴出去。

## 用法

```bash
python3 tools/transcript-audit/tool.py session.jsonl
python3 tools/transcript-audit/tool.py ~/.claude/projects/   # 递归扫 *.jsonl 并汇总
cat session.jsonl | python3 tools/transcript-audit/tool.py -
python3 tools/transcript-audit/tool.py --check session.jsonl
python3 tools/transcript-audit/tool.py --json --no-line-numbers session.jsonl
```

在线版（浏览器本地运行，不上传）：https://vyrixlin.github.io/nightly-tool-forge/ 的 transcript-audit 页；中文版 https://vyrixlin.github.io/nightly-tool-forge/zh/

## 示例

```text
session.jsonl: 6 line(s), 812 byte(s), 4 parsed, 1 bad JSON
  kinds: assistant=1, tool_call=1, tool_output=1, unparsed=1, user=1
  tool output share: 71.2% of characters
  largest: line 3 (540B, tool_output), ...
  secret-like [api_key]: 1 on line(s) 3
  personal-data-like: email=1, phone_cn_hk=1
Counts only: no transcript values were printed. ...
```

（示例为虚构数据。）

## 已知限制

- 模式匹配会有误报与漏报：占位符（`[REDACTED]`、`${TOKEN}` 等）已排除，但长得像密钥的测试数据仍会被计入；自定义格式的密钥可能漏检。计数为 0 不等于可以放心分享。
- 行类型是尽力而为的启发式分类，各 agent 的内部格式会变；无法识别的行计入 `other`/`unparsed`，不会被丢弃。
- 只读审计：不脱敏、不瘦身、不删除。需要改文件请用专门工具，并先备份。
- 邮箱/手机号/IP 计数包含示例与公开地址，仅作提示，不参与 `--check` 退出码。
- 大文件按整文件读入内存；数百 MB 的会话文件请先分卷。
