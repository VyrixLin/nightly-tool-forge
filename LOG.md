# 跑批日志

每晚一条记录：日期 · 选题理由与来源 · 产出 · 测试结果 · 宣发情况。倒序排列，最新在最上面。

## 2026-12-27（夜间跑批 · Day 2）

- **选题**：`har-sanitize`——把浏览器导出的 HAR 抓包发给客服/厂商/AI 之前，本地把 Cookie、Authorization、URL 与正文里的 token/密码替换成 `[REDACTED]`，保留方法、URL、头名称与状态码等排查结构。
- **选题理由与评分**：需求证据 3 / 可交付性 3 / 工作量 2，总分 8。最近两周多个 HAR 脱敏工具上线或更新，但多为网页版或付费功能；零依赖 CLI + `--check` 退出码可进脚本/CI，报告只报分类计数不打印值，是明确差异点。候选对比：exif-strip（7 分，进想法池）、env-check（8 分但同类 CLI 已密集发布，需找差异点）、jsonl-doctor（8 分，进想法池）。
- **来源**：
  - [HAR File Sanitizer & .env Secret Scrubber (Browser-Only)](https://www.pryv.ai/tools/har-sanitizer)（2026-12-23 更新：本地去除 Cookie、Authorization、CSRF 与密钥参数再发给支持团队或 AI）
  - [HAR Sanitizer: Remove Cookies, Tokens and Bodies from HAR Files Before Sharing](https://harsanitizer.usefulweb.site/)（2026-12-12 更新）
  - [HAR File Viewer & Sanitizer](https://vayce.app/tools/har-file-viewer-sanitizer/)（2026-12-08 更新）
  - [做了 6 款 100% 离线、无订阅、零云端上传的效率插件](https://www.v2ex.com/amp/t/1266428)（V2EX 分享创造，2026-12-21：含生产 `.har` 脱敏后发 Jira/客服/AI 的需求描述）
  - [100% client-side .env diff, secret scanner and .env.example generator](https://hnshowcase.com/post/50919792/100-client-side-env-diff-secret-scanner-and-env-example-gene)（Show HN，2026-12-16，env-check 想法来源）
- **产出**：`tools/har-sanitize/`（tool.py / test.py / README.md）；更新 README 索引；IDEAS.md 新增 exif-strip、env-check、jsonl-doctor 三个小工具候补与 photo-privacy-kit 大项目。
- **周日大项目里程碑**：最高分大项目 safe-paste 的步骤 1 已于今日早些时候完成（见下一条），本晚优先保证小工具质量，步骤 2（测试向量抽 JSON）留待下个周日。
- **测试结果**：`python3 scripts/check_tool.py tools/har-sanitize` 输出 PASS；test.py 21 项断言全过（含 Cookie/Auth/URL 参数/JSON 正文脱敏、非敏感信息保留、--strip-bodies、--check 退出码、stdin 模式、脱敏后复检为 0）。
- **宣发情况**：未发帖（待 Lin 批准）。主渠道 X `@vyrixlin` 草稿如下；备选 V2EX「分享创造」。不推荐 r/privacy（禁止自我推广）与 Hacker News Show HN（新账号与 AI 文案限制），故不列入。
  > Day 2: har-sanitize — a HAR file carries your live session cookies, so attaching one to a support ticket is risky. This zero-dependency CLI redacts cookies, auth headers and tokens locally while keeping the trace readable. Usage: python3 tool.py capture.har -o clean.har https://github.com/linham821/nightly-tool-forge/tree/main/tools/har-sanitize

## 2026-12-27（第一个工具）

- **选题**：`paste-redact`——把日志/报错/工单发给 AI 之前，先在本地把密钥与个人信息替换成稳定占位符，AI 回复后本地还原。
- **选题理由与评分**：需求证据 3 / 可交付性 3 / 工作量 3，总分 9。最近两周多个同类工具上线或更新，说明“粘贴给 AI 前先脱敏”是正在发生的真实需求；本工具的差异是零依赖命令行 + 内地身份证/香港身份证校验码 + 内地/香港手机号，适合脚本与 git hook。
- **来源**：
  - [Redact Before AI — Paste-to-AI Sanitizer](https://tomai.uk/en/tools/paste-to-ai-sanitizer)（2026-12-17 更新：本地去除 API key 与个人数据再发给 ChatGPT/Claude）
  - [Remove Personal Data From Text Before Using ChatGPT](https://www.pryv.ai/tools/pii-redactor)（2026-12-23 更新）
  - [3 Tools to Redact Secrets Before Pasting Into AI](https://www.parasmadan.in/blog/tools-redact-secrets-before-pasting-ai)（Wring 2026-12-19 新增脱敏功能等）
  - [GitHub Trending Report — December 26, 2026](https://reporadar.spreix.com/reports/daily/2026-12-26)（AI 工具与本地处理为当期热点）
  - [Filee 文件转换工具](https://fossradar.com/articles/2026-12-18-filee)（本地文件转换需求，进入大项目池）
- **产出**：`tools/paste-redact/`（tool.py / test.py / README.md）；修复 `scripts/check_tool.py` 相对路径 bug（在工具目录内运行 test.py 时路径错误）；更新 README 索引与 IDEAS.md（新增 3 个小工具候补、3 个大项目）。
- **周日大项目里程碑**：最高分大项目 safe-paste 推进步骤 1（CLI 核心即当晚工具），并建立 `projects/safe-paste/README.md` 写明目标、难度、MVP 与 5 步拆分。
- **测试结果**：`python3 scripts/check_tool.py tools/paste-redact` 输出 PASS；test.py 20 项断言全过（含身份证/HKID 校验、Luhn、占位符稳定、还原往返、--check 退出码）。
- **宣发情况**：未发帖（待 Lin 批准）。建议渠道：V2EX「分享创造」（中文开发者、本地工具受众吻合）、Hacker News Show HN（英文开发者）、Reddit r/privacy（隐私工具受众）、少数派（效率工具读者）。文案草稿：
  > 做了个零依赖小工具 paste-redact：把日志发给 AI 之前，先在本地把 API key、邮箱、手机号、身份证、银行卡替换成 [EMAIL_1] 这类稳定占位符，AI 回复后还能本地还原。纯命令行、不联网，--check 模式可放进 git hook。限制也写清楚了：人名/公司名要自己用 --term 补充，脱敏结果发送前要人工扫一遍。仓库：linham821/nightly-tool-forge

## 2026-12-27

- **类型**：仓库初始化
- **产出**：README、RULES、IDEAS、LOG、质量门禁脚本与目录结构
- **下一步**：第一次热点与真实需求扫描，发布第一个小工具
