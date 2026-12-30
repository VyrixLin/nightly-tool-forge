# 跑批日志

每晚一条记录：日期 · 选题理由与来源 · 产出 · 测试结果 · 宣发情况。倒序排列，最新在最上面。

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
  > https://github.com/linham821/nightly-tool-forge/tree/main/tools/export-peek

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
  > https://github.com/linham821/nightly-tool-forge/tree/main/tools/exif-strip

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
  > https://github.com/linham821/nightly-tool-forge/tree/main/tools/mcp-doctor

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
