# 跑批日志

每晚一条记录：日期 · 选题理由与来源 · 产出 · 测试结果 · 宣发情况。倒序排列，最新在最上面。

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
