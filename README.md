# nightly-tool-forge

每晚从最近的热点与真实需求中，锻造一个能直接使用的小工具。

A nightly pipeline that turns recent trends and real user needs into small, tested, ready-to-use tools.

在线使用 / Try them online: https://vyrixlin.github.io/nightly-tool-forge/ （全部在浏览器本地运行，不上传）
中文版：https://vyrixlin.github.io/nightly-tool-forge/zh/

## 它如何工作

1. 搜索 GitHub Trending、Hacker News、Reddit、V2EX、少数派等公开来源，寻找最近真实出现的需求。
2. 按需求证据、可交付性、工作量和风险评分，选出当晚最适合完成的小工具。
3. 实现、测试并写好文档；通过质量门禁后才发布。
4. 较大的项目想法进入 [IDEAS.md](IDEAS.md) 排队，拆成多天可验收的里程碑逐步推进。
5. 每个工具发布后寻找合适的宣发渠道，记录在 [LOG.md](LOG.md)。

## 工具索引

| 工具 | 解决什么问题 | 一行用法 | 日期 |
| --- | --- | --- | --- |
| [paste-redact](tools/paste-redact/) | 把日志/报错发给 AI 前本地脱敏（密钥、邮箱、内地/香港手机号、身份证、银行卡），占位符可还原 | `cat app.log \| python3 tools/paste-redact/tool.py --map map.json > clean.log` | 2026-12-27 |
| [har-sanitize](tools/har-sanitize/) | 把 HAR 抓包发给客服/AI 前本地脱敏（Cookie、Authorization、URL/body 里的 token 与密码），保留排查结构 | `python3 tools/har-sanitize/tool.py capture.har -o clean.har` | 2026-12-27 |
| [mcp-doctor](tools/mcp-doctor/) | 检查 MCP 配置静默失败错误（Claude/Cursor 的 `mcpServers` JSON 与 Codex 的 `[mcp_servers]` TOML 写混、缺 command/url、写死密钥），只报键名不打印值 | `python3 tools/mcp-doctor/tool.py .` | 2026-12-28 |
| [exif-strip](tools/exif-strip/) | 照片发出去前本地批量清 EXIF/GPS/XMP/IPTC 与 PNG 文本块，不重编码像素，保留 ICC，方向标记异常会警告 | `python3 tools/exif-strip/tool.py photos/` | 2026-12-29 |
| [export-peek](tools/export-peek/) | 数据导出 ZIP 先本地看清装了什么：只读中央目录清单+敏感文件名分类（私信/IP 日志/位置/令牌）+压缩包安全标记，不解压不读内容 | `python3 tools/export-peek/tool.py --check export.zip` | 2026-12-30 |
| [transcript-audit](tools/transcript-audit/) | AI agent 会话 JSONL 分享/删除前本地审计：疑似密钥与个人信息只报计数+行号、tool output 占比、最大行，绝不打印值、不改文件 | `python3 tools/transcript-audit/tool.py --check session.jsonl` | 2026-12-31 |
| [skill-drift-check](tools/skill-drift-check/) | 同一份 agent skill 在 .agents/.claude/.codex/.cursor 等目录的多份副本只读漂移审计：哈希对比、缺失、断链、frontmatter 名称不一致、skill 内脚本标记，不打印内容 | `python3 tools/skill-drift-check/tool.py --check .` | 2027-01-01 |
| [pdf-peek](tools/pdf-peek/) | PDF 发出去前本地看清还带着什么：文档信息字段/XMP/嵌入文件/JavaScript/签名/增量更新，只报字段名与长度不打印值，`--check` 可进脚本 | `python3 tools/pdf-peek/tool.py --check contract.pdf` | 2027-01-02 |

## 目录

```text
tools/      每晚产出的小工具，一个目录一个
docs/       GitHub Pages 在线工具网站（单文件，浏览器本地运行）
projects/   从 IDEAS.md 毕业的大项目
IDEAS.md    想法池：小工具候补与大项目评分、排队状态
LOG.md      每晚跑批记录：选题来源、产出、测试与宣发
RULES.md    选题、质量、安全与发布规范
scripts/    质量门禁脚本
```

## 大项目计划

想法池里的大项目会全部做完，分多天逐步推进，统一放在本仓库 [projects/](projects/) 文件夹下：

- **[data-export-kit](projects/data-export-kit/)**：数据导出包本地处理（清单、剔除敏感文件重打包、聊天导出转 Markdown、年度统计）— 步骤 1–2 已完成
- **[agent-context-pack](projects/agent-context-pack/)**：把任务文件与报错打包成一份脱敏的上下文包，跨 AI 工具复用 — 步骤 1 已完成
- **photo-privacy-kit**：本地照片隐私清理套件（EXIF/GPS 查看、无损清理、批量报告）— 步骤 1–3 已由 exif-strip 完成
- **[safe-paste](projects/safe-paste/)**：本地安全分享套件（CLI、网页版、git 提交前检查共用一套脱敏规则）— ✅ 已完成（CLI + 网页版 + pre-commit 示例，共享测试向量）
- **[local-pdf-kit](projects/local-pdf-kit/)**：浏览器本地 PDF 小工具集（页数/元数据查看、图片转 PDF，不上传）— 步骤 1–2 已完成（pdf-peek）
- **local-file-forge**：本地优先文件转换工作台（CSV / JSON / Markdown 表格互转）— 待开工

每天除当晚小工具外，再推进一个大项目里程碑，六个项目轮换进行。进度与评分见 [IDEAS.md](IDEAS.md)。

## 原则

- 只做有真实需求证据的工具，不为了日更硬凑半成品。
- 优先零依赖、本地处理、单文件可交付。
- 不上传用户数据，不绕过付费墙、DRM 或登录限制。
- 每个工具都必须有测试或可复现的验证步骤，并写明已知限制。

## License

MIT，见 [LICENSE](LICENSE)。
