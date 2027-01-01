# 跑批日志

每晚一条记录：日期 · 选题理由与来源 · 产出 · 测试结果 · 宣发情况。倒序排列，最新在最上面。

## 2027-01-02（夜间跑批）

- **选题**：`pdf-peek`——PDF 发给别人、上传到平台或贴进工单之前，先本地看清它还带着什么：文档信息字段（标题/作者/主题/关键词/创建软件/日期，只报字段名、是否已设置与长度，默认绝不打印值）、XMP 元数据、嵌入文件、JavaScript/OpenAction/Launch 动作、表单与 XFA、批注、链接、数字签名、加密、私有应用数据，以及增量更新次数（`%%EOF` 多次意味着旧版本内容可能还在文件里）；页数估算、压缩对象流盲区明示；`--check` 有需复核项退出码 1，`--json` 给脚本，`--show-values` 才显示值；支持多文件、目录递归与 stdin，只读不改文件。
- **选题理由与评分**：需求证据 3 / 可交付性 3 / 工作量 2，总分 8。元旦当天 V2EX 本地离线 PDF 工具箱 KiwiDoc 引发围观，核心痛点正是「为了遮身份证号得先把合同原件上传」与元数据清除后复查；GitHub Trending 同日 MinerU 等文档转 Markdown 居前，PDF 本地处理热度明确。候选对比：mcp-config-convert（12 月已有多个覆盖 6–7 个客户端的网页转换器，继续排队）、plugin-manifest-check（NVIDIA SkillEvaluator 已覆盖 skill/plugin 校验且 01-01 仍在推送，差异薄，继续排队）。与已有网页清理工具差异：零依赖 CLI + 批量/退出码/JSON，且报告默认不含任何字段值、可直接贴工单。
- **来源**：
  - [合同先上傳才能遮身分證號？有人乾脆用 Rust 寫了一套不連網的 PDF 工具箱](https://phuamedia.com/blog/rust-pdf/)（2027-01-01：V2EX KiwiDoc，本地离线 PDF、元数据清除+复查、假脱敏问题）
  - [GitHub Trending Report — January 1, 2027](https://reporadar.spreix.com/reports/daily/2027-01-01)（2027-01-01 趋势：skills/plugins 与文档处理居前；SkillEvaluator 在榜）
  - [Remove Metadata from PDF, Word, Excel & Photos (No Upload)](https://filelocator.net/tools/metadata-remover/)（2026-11-11 更新：PDF 带作者/标题/XMP/编辑历史/旧版本，office-peek 想法来源）
  - [Remove PDF metadata](https://robindocs.pages.dev/remove-pdf-metadata/)（2026-12-07 更新：本地清信息字段/XMP/嵌入附件/JavaScript，签名失效提醒）
  - [MCP Config Converter (JSON & TOML)](https://www.toolkitgen.com/tool/mcp_config_converter)（2026-12-25 更新，mcp-config-convert 差异点复查）
- **产出**：`tools/pdf-peek/`（tool.py / test.py / README.md）；同步英文站 `docs/index.html` 与中文站 `docs/zh/index.html` 在线版（拖入 PDF 浏览器本地检查，中文版界面全简体中文）；更新 README 索引；IDEAS.md 新增 pdf-peek（done）、office-peek、pdf-scrub-check 两个候补。
- **大项目进度**：今晚推进 local-pdf-kit 步骤 1–2（结构解析可行性 + 元数据查看即 pdf-peek，`projects/local-pdf-kit/README.md` 建立；因 PDF 本地处理需求当天爆发，轮换顺序上先于 photo-privacy-kit 步骤 4，photo-privacy-kit 下一晚补）。其余不变：data-export-kit 步骤 1–2、agent-context-pack 步骤 1、photo-privacy-kit 步骤 1–3、safe-paste 已完成、local-file-forge 待开工。
- **测试结果**：`python3 scripts/check_tool.py tools/pdf-peek` 输出 PASS；test.py 34 项断言全过（含字段存在/长度、值默认绝不打印、--show-values、XMP/嵌入/JS/签名/加密/私有数据标记、增量更新、hex UTF-16 与转义括号、目录递归、stdin、--check 退出码、坏输入退出码 2）；中英文站 JS 逻辑用 node 验证同一样例结果一致，两站脚本语法检查通过。
- **宣发情况**：未发帖（待 Lin 批准）。主渠道 X `@vyrixlin` 草稿如下（个人日记式，主帖不放链接、不重复宣传图内容，链接单独作第一条回复）；宣传图 `promo/2027-01-02-pdf-peek.png`（本地文件，未入仓）。不推荐 r/privacy（禁止自我推广）与 Hacker News Show HN（新账号与 AI 文案限制）；其他海外社区未核对自我推广规则前不推荐。
  > Almost sent a file tonight without thinking about what else was inside it. Spent the evening on that small worry instead. Quiet night, but a useful one.
  > Try it here: https://vyrixlin.github.io/nightly-tool-forge/
  > Code: https://github.com/VyrixLin/nightly-tool-forge/tree/main/tools/pdf-peek

## 2027-01-01（大项目收官 · safe-paste）

- **产出**：Lin 今晚选定一个大项目做完，选了 safe-paste。完成剩余里程碑：单文件网页版 `projects/safe-paste/index.html`（零依赖、无外部请求、浏览器本地脱敏/还原、EN/中文切换，规则与 paste-redact CLI 一致；在线版同步到 `docs/safe-paste/`，https://vyrixlin.github.io/nightly-tool-forge/safe-paste/）；共享测试向量 `projects/safe-paste/test-vectors.json`（10 组假数据）；pre-commit 示例 `projects/safe-paste/pre-commit.example.yaml`（`--check` 拦截）；规则扩充评审流程写入项目 README。
- **测试结果**：10 组向量 CLI（Python）与网页版（Node 跑页面核心逻辑）输出、计数、还原往返全部一致；paste-redact 原有 test.py 全部通过；`--check` 对含邮箱文件退出码 1、干净文件退出码 0。
- **大项目进度**：safe-paste 五步全部完成，第一个收官的大项目。其余不变：data-export-kit 步骤 1–2、agent-context-pack 步骤 1、photo-privacy-kit 步骤 1–3、local-pdf-kit 与 local-file-forge 待开工。
- **宣发情况**：未发帖（待 Lin 批准）。

## 2027-01-01（夜间跑批）

- **选题**：`skill-drift-check`——同一份 agent skill（`SKILL.md` 文件夹）在 `.agents/skills`、`.claude/skills`、`.codex/skills`、`.cursor/skills`、`.github/skills` 里的多份副本做只读漂移审计：SHA-256 哈希对比是否逐字节一致、哪个根目录缺失、断裂软链接、缺 `SKILL.md`、frontmatter 缺 `name`/`description`、`name` 与文件夹名不一致或格式不对、`description` 超长，并标记 skill 内带的脚本/可执行文件；只报路径、哈希前 12 位与问题清单，绝不打印内容、不改任何文件，`--check` 有问题退出码 1，`--json` 给脚本用。
- **选题理由与评分**：需求证据 3 / 可交付性 3 / 工作量 2，总分 8（想法池原 skill-drift-check，今晚发布）。12 月下旬 skill 跨工具复制/漂移讨论密集，12-31 GitHub Trending 前几名几乎全是 skills/plugins；同时约 1 万个伪造 skill 诱导运行脚本的事件让「skill 里带了什么脚本」成为真实安全问题。候选对比：mcp-config-convert（网页转换器已覆盖多客户端，继续排队）、clipboard-privacy-check（与 paste-redact 差异仍薄，继续排队）。与已有同步工具差异：只读审计、不写链接不覆盖，先看清再决定怎么同步。
- **来源**：
  - [Share a SKILL.md across Claude Code, Codex and Grok Build](https://hp.addness.com/blog/share-skills-across-ai-agents)（2026-12 月底：没有一个项目目录被所有工具共同支持，需要软链接拼凑）
  - [One Setup for Claude Code, Codex, Cursor and Copilot](https://www.iconikai.com/blog/one-setup-claude-code-codex-cursor-copilot)（2026-12-24 实测：只放一个目录时另一工具 10 个 skill 全看不到且无警告）
  - [Syncing AI Coding Skills Across Cursor, Claude Code, and Codex With One Symlink Command](https://dev.to/n_aquark_g/syncing-ai-coding-skills-across-cursor-claude-code-and-codex-with-one-symlink-command-5gcp)（2026-12-26：手动复制几天就漂移，软链接会断）
  - [About 10,000 fake AI agent skills on skills.sh told Claude Code, Codex and other agents to run a Windows infostealer](https://bureauofai.org/ai-incidents/about-10-000-fake-ai-agent-skills-on-skills-sh-told-claude-code-codex-and-other-2026)（2026-12-21 首次报道、12-31 入册：伪造 skill 诱导运行脚本，盘点 skill 内脚本的理由）
  - [GitHub Trending Report — December 31, 2026](https://reporadar.spreix.com/reports/daily/2026-12-31)（2026-12-31 趋势：mattpocock/skills 等 skills 仓库居前）
  - [Show HN: Run DeepSeek Harness (AI agent) locally in a browser tab](https://icreat.ai/ai-news/items/u2lngiizehworv1uaj1dz7arv)（2026-12-29，backup-secret-check / local-agent-backup-kit 想法来源：本地备份排除密钥）
  - [AI Agent GitHub Digest — 2026-12-31](https://quidproquo.cc/posts/daily/2026-12-31-ai-agent-github-digest-en/)（2026-12-31，plugin-manifest-check 想法来源：cursor/plugins 插件规范）
- **产出**：`tools/skill-drift-check/`（tool.py / test.py / README.md）；同步英文站 `docs/index.html` 与中文站 `docs/zh/index.html` 在线版（粘贴多份 SKILL.md 对比漂移，浏览器本地运行，中文版界面全简体中文）；更新 README 索引；IDEAS.md 中 skill-drift-check 改 done，新增 backup-secret-check、plugin-manifest-check 两个小工具候补与 local-agent-backup-kit 大项目想法（待 Lin 决定做不做，未开工）。
- **大项目进度**：按轮换今晚推进 agent-context-pack 步骤 1（打包格式与截断/忽略规则，`pack.py`，11 项测试全过，本地完成；包头明示尚未脱敏，`--warn-secrets` 只报计数）。`VyrixLin/practical-tools` 仓库仍未建（今晚核查远端无此仓库），需 Lin 手动建空仓库后才能推送；其余项目进度不变（data-export-kit 步骤 1–2 本地完成、photo-privacy-kit 步骤 1–3 已由 exif-strip 完成、safe-paste CLI 完成、local-pdf-kit 与 local-file-forge 未开工）。
- **测试结果**：`python3 scripts/check_tool.py tools/skill-drift-check` 输出 PASS；test.py 19 项断言全过（含一致/漂移/缺失/名称不一致/脚本标记/缺 SKILL.md/内容绝不打印/--check 退出码/JSON/软链接与断链/坏输入退出码 2）；中英文站 JS 逻辑用 node 验证同一样例结果一致（漂移与一致两种情形），两站脚本语法检查通过。
- **宣发情况**：未发帖（待 Lin 批准）。主渠道 X `@vyrixlin` 草稿如下（个人日记式，主帖不放链接、不重复宣传图内容，链接单独作第一条回复）；宣传图 `promo/2027-01-01-skill-drift-check.png`（本地文件，未入仓）。不推荐 r/privacy（禁止自我推广）与 Hacker News Show HN（新账号与 AI 文案限制）；其他海外社区未核对自我推广规则前不推荐。
  > First night of the new year and I am already fixing a mess I made myself — the same instructions copied into too many folders, all slightly different. Quiet start, but it feels good to tidy up.
  > Try it here: https://vyrixlin.github.io/nightly-tool-forge/
  > Code: https://github.com/VyrixLin/nightly-tool-forge/tree/main/tools/skill-drift-check

## 2026-12-31（夜间跑批）

- **选题**：`transcript-audit`——AI agent 会话 JSONL 在分享到工单、发给别人或决定删不删之前，先本地审计：行数/坏 JSON 行号、行类型计数、tool output 占全文比例、最大的 5 行、疑似密钥类别计数+行号（private key/JWT/API key/Bearer/URL 凭据/赋值类）与个人信息计数（邮箱、内地/香港手机号、IPv4）；只报计数、绝不打印值、不改文件，`--check` 发现疑似密钥退出码 1，`--no-line-numbers` 报告可直接贴出；支持单文件、目录递归扫 `*.jsonl` 与 stdin。
- **选题理由与评分**：需求证据 3 / 可交付性 3 / 工作量 2，总分 8（想法池原 agent-transcript-audit，今晚发布时定名 transcript-audit）。12 月下旬会话记录含密钥的讨论密集：离线扫描器 Show HN（12-23）、V2EX 实测误报争议（12-24 报道，3 个 Critical 被复核推翻，说明计数+行号、人工复核的报告形态更诚实）、RedactLatch（12-29）。候选对比：takeout-photo-meta（12-16 至 12-27 已有多个完整 Takeout 恢复工具上线，差异变薄，继续排队）、mcp-config-convert（网页转换器已覆盖多客户端，继续排队）。与已有工具差异：不自动发现/不改文件/不展示原文时间线，只做可贴工单的计数报告 + 脚本退出码。
- **来源**：
  - [Show HN: 10s offline scanner for secrets leaked into Cursor/Claude Code logs](https://welley.social/g/hndigest/@show/posts/pt_01magfsntyemta3tfseyzwsy5t)（2026-12-23：agent shell/MCP 输出把密钥持久化进本地 JSONL/SQLite）
  - [掃完 3 個 Critical，Codex 說都不是：V2EX 這支密鑰掃描器，先被自己人驗了真偽](https://phuamedia.com/blog/agent-leak-scanner-v2ex-local-key-scan-talk/)（2026-12-24：V2EX 12-23 帖实测误报争议）
  - [Show HN: RedactLatch – Local, zero-network secret redactor for AI chats](https://icreat.ai/ai-news/items/z3a7uy32mxddfepahnwhlibzr)（2026-12-29：本地零网络脱敏需求持续）
  - [GitHub Trending: AI Agents, Render Tools, Dev Utilities](https://startupcorners.com/digest/devtools-digest-2026-12-30)（2026-12-30 趋势：skillshare 同步 skills 到所有 AI CLI，skill-drift-check 想法来源）
  - [Clyr - Local-first clipboard privacy tool](https://www.producthunt.com/products/clyr/launches/clyr)（2026-12-29 上线，clipboard-privacy-check 想法来源）
  - [shoon/takeout-helper-gphotos](https://github.com/shoon/takeout-helper-gphotos)（2026-12-16，takeout-photo-meta 差异点复查）与 [nuweshhh/takeout-studio](https://github.com/nuweshhh/takeout-studio)（2026-12-26 建仓、12-27 发版）
- **产出**：`tools/transcript-audit/`（tool.py / test.py / README.md）；同步英文站 `docs/index.html` 与中文站 `docs/zh/index.html` 在线版（粘贴/拖入 JSONL，浏览器本地审计，中文版界面与示例全简体中文、示例用大陆手机号）；更新 README 索引；IDEAS.md 中 transcript-audit 改 done，新增 skill-drift-check、clipboard-privacy-check 两个小工具候补与 local-agent-ledger 大项目想法（待 Lin 决定做不做，未开工）。
- **大项目进度**：按轮换今晚推进 data-export-kit 步骤 2（按敏感分类剔除重打包+校验清单+manifest，`repack.py`，18 项测试全过，本地完成）。`VyrixLin/practical-tools` 仓库仍未建（今晚核查远端 404），需 Lin 手动建空仓库后才能推送；其余 5 个项目进度不变（agent-context-pack 未开工、photo-privacy-kit 步骤 1–3 已由 exif-strip 完成、safe-paste CLI 完成、local-pdf-kit 与 local-file-forge 未开工）。
- **测试结果**：`python3 scripts/check_tool.py tools/transcript-audit` 输出 PASS；test.py 28 项断言全过（含计数/行号、tool output 占比、占位符不误报、CLI 与 JSON 输出绝不打印密钥/密码/邮箱、--check 退出码、目录扫描汇总、stdin、坏输入退出码 2）；中英文站 JS 逻辑用 node 验证同一样例结果一致，两站脚本语法检查通过。
- **宣发情况**：未发帖（待 Lin 批准）。主渠道 X `@vyrixlin` 草稿如下（个人日记式，主帖不放链接、不重复宣传图内容，链接单独作第一条回复）；宣传图 `promo/2026-12-31-transcript-audit.png`（本地文件，未入仓）。不推荐 r/privacy（禁止自我推广）与 Hacker News Show HN（新账号与 AI 文案限制）；其他海外社区未核对自我推广规则前不推荐。
  > Last night of the year and I am still up making small things. This one came from noticing how much my agent sessions quietly remember. Felt good to end the year with something finished.
  > Try it here: https://vyrixlin.github.io/nightly-tool-forge/
  > Code: https://github.com/VyrixLin/nightly-tool-forge/tree/main/tools/transcript-audit

## 2026-12-30（夜间跑批）

- **选题**：`export-peek`——年末各平台数据导出 ZIP（ChatGPT、Reddit、Google Takeout、Twitch 等）在丢给在线查看站、发给别人或直接解压之前，先本地看清装了什么：只读 ZIP 中央目录（或已解压目录清单）的文件名、大小与时间，不解压、不读内容；按文件名分类敏感文件（私信、IP/登录日志、位置、联系人、令牌/Cookie、支付、健康、证件、历史记录、照片），并标记压缩包安全问题（路径穿越、绝对路径、符号链接、加密条目、可执行文件、嵌套压缩包、极端压缩比、重名与大小写重名）；`--totals-only` 隐藏全部文件名，`--check` 发现敏感/不安全条目退出码 1。
- **选题理由与评分**：需求证据 3 / 可交付性 3 / 工作量 2，总分 8。12 月下旬导出包查看/年度回顾工具密集上线，但几乎都是单平台网页版、要把整个导出包拖进浏览器页面；跨平台、只读目录、计数-only 报告可贴工单、能进脚本的零依赖 CLI 仍少。候选对比：gguf-fit（复查发现同名工具 12-01 已发布且功能更全，改 shelved，local-llm-fit-kit 一并暂缓）、mcp-config-convert（12 月已有多个覆盖 6–8 个客户端的网页转换器，继续排队）、SKILL.md linter（Skillland 12-14 已发布 63 条规则版，不重复）、agent 会话瘦身（claude-transcript-clean 12-28 前后已上线，改为只审计不改文件的 agent-transcript-audit 进想法池）。
- **来源**：
  - [Reddit Wrapped & Recap 2026: Free Card (No Login Needed)](https://www.pryv.ai/tools/reddit-wrapped)（2026-12-28 更新：本地读 Reddit GDPR 导出 ZIP，跳过私信与 IP 日志，零上传）
  - [How to Export ChatGPT Data (2027): Steps, JSON & Fixes](https://www.pryv.ai/guides/how-to-export-chatgpt-data)（2026-12-27 更新：导出 ZIP 含聊天与账户详情，应妥善存放、勿交给不可信转换站）
  - [Google Takeout Archive Explorer](https://toolipedia.app/google-takeout-archive-explorer)（2026-12-20 更新：只读 ZIP 中央目录看分卷内容，Photos 元数据含 GPS 且与图片分离）
  - [Twitch Recap & Wrapped 2026: Free No-Login ZIP Analyzer](https://www.pryv.ai/tools/twitch-wrapped)（2026-12-28 更新：本地解析 Twitch 导出 ZIP，含导出隐私审计）
  - [gguf-fit · PyPI](https://pypi.org/project/gguf-fit/1.0.0/)（gguf-fit 想法复查：同名工具已发布，改 shelved）
  - [Show HN: 10s offline scanner for secrets leaked into Cursor/Claude Code logs](https://welley.social/g/hndigest/@show/posts/pt_01magfsntyemta3tfseyzwsy5t)（2026-12-23，agent-transcript-audit 想法来源）
  - [GitHub Trending: AI Agents, Rust Mail, Dev Tools](https://startupcorners.com/digest/devtools-digest-2026-12-29)（2026-12-29 趋势扫描：agent 工具与本地优先软件为主）
- **产出**：`tools/export-peek/`（tool.py / test.py / README.md）；更新 README 索引；IDEAS.md 新增 export-peek（done）、takeout-photo-meta、agent-transcript-audit 两个小工具候补与 data-export-kit 大项目，gguf-fit 与 local-llm-fit-kit 改 shelved。
- **大项目进度**：今天是周三，非周日里程碑日；export-peek 同时完成了 data-export-kit 的步骤 1（清单与敏感分类），已在 IDEAS.md 标注。safe-paste 步骤 2 仍留待周日。
- **测试结果**：`python3 scripts/check_tool.py tools/export-peek` 输出 PASS；test.py 23 项断言全过（含敏感分类、内容绝不打印、--check 退出码、--totals-only 隐藏文件名、路径穿越/绝对路径/符号链接/可执行/嵌套包/重名/大小写重名标记、多分卷、目录模式、坏输入退出码 2、极端压缩比）。
- **宣发情况**：未发帖（待 Lin 批准）。主渠道 X `@vyrixlin` 草稿如下（个人日记式，无天数计数/系列标签/emoji）；不推荐 r/privacy（禁止自我推广）与 Hacker News Show HN（新账号与 AI 文案限制），故不列入；其他海外社区未核对自我推广规则前不推荐。
  > Year-end data exports keep landing in my downloads, and each ZIP quietly mixes chats, IP logs and photos. Tonight I made export-peek, a small local CLI that lists what is inside an export archive without extracting it or reading any file contents. It flags sensitive-looking file names and unsafe entries like path traversal or symlinks, and a totals-only mode hides every file name when I want to share the report.
  > https://github.com/VyrixLin/nightly-tool-forge/tree/main/tools/export-peek

## 2026-12-29（夜间跑批）

- **选题**：`exif-strip`——照片发到二手平台、论坛、客户或公开仓库之前，本地批量清掉 EXIF/GPS、XMP、IPTC 与 PNG 文本块，不重编码像素（JPEG 扫描数据与 PNG IDAT 逐字节保留），保留 ICC 色彩配置；EXIF 方向标记异常时警告照片可能显示成横的；`--check` 只报告、发现元数据退出码 1，可进脚本/提交前检查；清理后自动复检确认无残留。
- **选题理由与评分**：需求证据 3 / 可交付性 2 / 工作量 2，总分 7。12 月下旬多个零上传 EXIF/GPS 清理工具密集上线或更新，但几乎都是网页版（拖拽、逐张下载）；能递归批量、给退出码、进脚本的零依赖 CLI 仍少。候选对比：mcp-config-convert（8 分，但 12-25 已有覆盖 6 个客户端的网页转换器上线，差异点变薄，继续排队）、gguf-fit（新想法，7 分，进想法池）、jsonl-doctor（仍缺差异点）。
- **来源**：
  - [Metadata Remover - Strip EXIF, GPS & PDF Data](https://toolsaid.com/metadata-remover)（2026-12-19 更新：无损删元数据块、批量、零上传）
  - [AIMetaStrip Review](https://scoutforge.net/apps/aimetastrip)（2026-12-28 前后：字节级清 C2PA/EXIF/GPS/XMP，批量上限 100 张，网页版）
  - [Batch Strip EXIF, GPS & Camera Serial Metadata Offline](https://avifbatch.pages.dev/guides/strip-exif-gps-batch-product-images/)（2026-12-22 前后：商品图 GPS/机身序列号泄露与批量清理需求）
  - [EXIF Metadata Viewer & Stripper - Remove GPS](https://www.toolfesto.com/tools/exif-metadata-remover)（2026-12-25 前后：本地查看 GPS 并清理，二手/房产照片场景）
  - [MCP Config Converter (JSON & TOML)](https://www.toolkitgen.com/tool/mcp_config_converter)（2026-12-25 更新，mcp-config-convert 差异点复查）
  - [Show HN: FitCheck – estimate which local AI models your GPU can run](https://icreat.ai/ai-news/items/tw2rfu3irysg3ynmaa74u4e70)（2026-12-27，gguf-fit / local-llm-fit-kit 想法来源）
  - [那些煩人的小雜事，終於有人替你收進同一個抽屜：Made by Ding 工具箱的廚房筆記](https://yipnews.com/blog/made-by-ding-browser-toolbox-kitchen-drawer-story/)（2026-12-28，V2EX 本地优先工具箱，含 HEIC/EXIF 需求，heic-meta-check 想法来源）
- **产出**：`tools/exif-strip/`（tool.py / test.py / README.md）；更新 README 索引；IDEAS.md 中 exif-strip 改 done，新增 gguf-fit、heic-meta-check 两个小工具候补与 local-llm-fit-kit 大项目。
- **大项目进度**：今天是周二，非周日里程碑日；但 exif-strip 同时完成了 photo-privacy-kit 的步骤 1–3（段解析/只读查看、无损清理+字节级测试、批量目录+JSON 报告），已在 IDEAS.md 标注。safe-paste 步骤 2 仍留待周日。
- **测试结果**：`python3 scripts/check_tool.py tools/exif-strip` 输出 PASS；test.py 25 项断言全过（含 EXIF/XMP/IPTC/COM 与 eXIf/tEXt/zTXt/iTXt/tIME 删除、ICC/iCCP 保留、扫描数据与 IDAT 逐字节不变、方向警告、损坏文件拒绝、--check 退出码、批量 .clean 副本、JSON 报告）。
- **宣发情况**：未发帖（待 Lin 批准）。主渠道 X `@vyrixlin` 草稿如下（个人日记式，无天数计数/系列标签/emoji）；不推荐 r/privacy（禁止自我推广）与 Hacker News Show HN（新账号与 AI 文案限制），故不列入；其他海外社区未核对自我推广规则前不推荐。
  > Tonight I made a small CLI for something I keep forgetting: photos carry GPS coordinates and camera serials inside the file. exif-strip removes EXIF/XMP/IPTC metadata from JPEGs and PNGs locally, in batches, without re-encoding the pixels. It keeps the ICC profile, warns if the orientation flag would have rotated the photo, and --check mode exits non-zero if metadata is still there, so it can sit in a script before I share anything.
  > https://github.com/VyrixLin/nightly-tool-forge/tree/main/tools/exif-strip

## 2026-12-28（夜间跑批 · Day 3）

- **选题**：`mcp-doctor`——本地检查 MCP 客户端配置的静默失败错误：Claude Code / Claude Desktop / Cursor 读 JSON 的 `mcpServers`、VS Code 读 `servers`、Codex 读 TOML 的 `[mcp_servers.<name>]`，写混、缺 `command`/`url`、`command` 写成列表、明文 http、写死疑似密钥等问题一次列清，只报文件名/服务器名/键名，绝不打印值。
- **选题理由与评分**：需求证据 3 / 可交付性 3 / 工作量 2，总分 8。最近一周多条来源指向同一痛点：跨客户端配置格式不一致、配置写错位置导致服务器静默不加载。候选对比：env-check（同类 CLI 在 12 月已密集发布，改为 shelved）、jsonl-doctor（blood-jsonl 12-25 已做近似功能，需差异点）、exif-strip（7 分，网页版已密集，CLI 版留待后续）。
- **来源**：
  - [What Broke Connecting Grok Build (Cursor), Claude Code, and Codex to One Remote HTTP MCP Server](https://useseech.com/blog/remote-http-mcp-gotchas-across-coding-agents)（2026-12-22：各客户端根键、传输字段与文件路径不一致）
  - [fix(formatters): write the MCP servers of Codex to .codex/config.toml](https://github.com/mrwogu/promptscript/issues/1196)（2026-12-25：把 Codex 的 MCP 写进 .codex/mcp.json 导致 Codex 看不到服务器）
  - [Codex MCP server failed to start: causes and fixes](https://asitis.app/guides/codex-mcp-server-failed-to-start)（2026-12-25 前后：表名写错、缺 command/url 等静默失败原因清单）
  - [做了 6 个免登录、纯浏览器本地运行的阅读与 MCP 小工具](https://neewp.com/ja/product/v2ex-1263450)（V2EX 分享创造，2026-12-09：MCP 客户端配置 JSON/TOML 格式与路径总记混）
  - [Show HN: Parallel grep, cat and stats for rotated gzip and plain logs, in Rust](https://trendoday.com/hacker-news/story/51061019-show-hn-parallel-grep-cat-and-stats-for-rotated-gzip-and)（2026-12-26，gz-log-peek 想法来源）
  - [Show HN: Ctx – Share context across agents and devices using three words](https://wpnews.pro/news/show-hn-ctx-share-context-across-agents-and-devices-using-three-words)（2026-12-18，agent-context-pack 大项目来源）
- **产出**：`tools/mcp-doctor/`（tool.py / test.py / README.md）；更新 README 索引；IDEAS.md 新增 mcp-config-convert、gz-log-peek 两个小工具候补与 agent-context-pack 大项目，env-check 改 shelved、jsonl-doctor 补注差异点要求。
- **大项目进度**：今天是周一，非周日里程碑日；最高分大项目 safe-paste 步骤 2（测试向量抽 JSON）留待下个周日。
- **测试结果**：`python3 scripts/check_tool.py tools/mcp-doctor` 输出 PASS；test.py 17 项断言全过（含双言根键写错、缺 transport、command 列表、写死密钥警告且不打印值、--strict、明文 http、VS Code servers、目录扫描、JSON 输出、缺文件退出码 2）。
- **宣发情况**：未发帖（待 Lin 批准）。主渠道 X `@vyrixlin` 草稿如下；备选 V2EX「分享创造」。不推荐 r/privacy（禁止自我推广）与 Hacker News Show HN（新账号与 AI 文案限制），故不列入；其他海外社区未核对自我推广规则前不推荐。
  > Day 3: mcp-doctor — MCP configs fail silently when formats get mixed up: Claude/Cursor use mcpServers in JSON, Codex uses [mcp_servers] in TOML. This little local checker flags that and other mistakes, without printing secret values.
  > python3 tool.py .
  > https://github.com/VyrixLin/nightly-tool-forge/tree/main/tools/mcp-doctor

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
  > Day 2: har-sanitize — a HAR file carries your live session cookies, so attaching one to a support ticket is risky. This zero-dependency CLI redacts cookies, auth headers and tokens locally while keeping the trace readable. Usage: python3 tool.py capture.har -o clean.har https://github.com/VyrixLin/nightly-tool-forge/tree/main/tools/har-sanitize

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
  > 做了个零依赖小工具 paste-redact：把日志发给 AI 之前，先在本地把 API key、邮箱、手机号、身份证、银行卡替换成 [EMAIL_1] 这类稳定占位符，AI 回复后还能本地还原。纯命令行、不联网，--check 模式可放进 git hook。限制也写清楚了：人名/公司名要自己用 --term 补充，脱敏结果发送前要人工扫一遍。仓库：VyrixLin/nightly-tool-forge

## 2026-12-27

- **类型**：仓库初始化
- **产出**：README、RULES、IDEAS、LOG、质量门禁脚本与目录结构
- **下一步**：第一次热点与真实需求扫描，发布第一个小工具
