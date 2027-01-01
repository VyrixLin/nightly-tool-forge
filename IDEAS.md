# 想法池

评分：**需求证据**（0–3）· **可交付性**（0–3）· **工作量**（越小越高，0–3），总分 9。

状态：`queued` 排队中 / `doing` 正在做 / `done` 已完成 / `shelved` 暂缓 / `big` 大项目。

## 小工具候补

| 想法 | 需求证据 | 可交付性 | 工作量 | 总分 | status | 来源/备注 |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| paste-redact：发给 AI 前本地脱敏 CLI | 3 | 3 | 3 | 9 | done | 2026-12-27 已发布，见 LOG.md |
| agent-plan-diff：本地对比 AI 订阅价格/额度（手工录入、无 API key） | 2 | 2 | 2 | 6 | queued | HN Show HN「AI Plan Diff」「Provider Usage – AI Quotas」等近期条目显示额度对比需求；纯本地录入+计算 |
| md-export-check：批量文档转 Markdown 后的清单/空文本检查 | 3 | 2 | 1 | 6 | queued | [BatchOfficeFormatConverter](https://github.com/EatWorld/BatchOfficeFormatConverter) 近期更新本地 Markdown 批量导出；MinerU 文档转 Markdown 在 GitHub Trending |
| csv-dedupe：CSV 按列去重+冲突报告 | 1 | 3 | 3 | 7 | queued | 通用批量处理需求，待补最近 30 天具体来源再排期 |
| har-sanitize：HAR 抓包本地脱敏 CLI | 3 | 3 | 2 | 8 | done | 2026-12-27 夜间跑批已发布，见 LOG.md |
| exif-strip：照片 EXIF/GPS 无损批量清理 CLI（JPEG/PNG，不重编码） | 3 | 2 | 2 | 7 | done | 2026-12-29 已发布，见 LOG.md；同时推进 photo-privacy-kit 步骤 1–2 |
| env-check：.env 与 .env.example 键名对比+模板密钥扫描（只报键名） | 3 | 3 | 2 | 8 | shelved | 2026-12-28 复查：envdiff（12-05/12-22 两版）、dotenv-drift、dotenv-audit 等同类 CLI 已密集发布，暂缓避免重复造轮子 |
| jsonl-doctor：JSONL 坏行定位+字段/类型统计 CLI | 2 | 3 | 3 | 8 | queued | V2EX Neon DevTools（2026-12-21）；2026-12-28 复查 blood-jsonl（12-25）已做字段统计+坏行定位，需差异点（如 gzip 输入/日志字段）再排期 |

| mcp-doctor：MCP 配置静默失败检查 CLI（JSON/TOML 双言，只报键名） | 3 | 3 | 2 | 8 | done | 2026-12-28 已发布，见 LOG.md |
| mcp-config-convert：同一 MCP 服务器定义在 Claude/Cursor JSON 与 Codex TOML 间互转（密钥值只转 env 引用） | 3 | 3 | 2 | 8 | queued | 与 mcp-doctor 同源需求（2026-12-22 Seech 跨客户端配置不一致、12-25 promptscript 写错 Codex 配置位置）；转换时绝不复制写死密钥 |
| gz-log-peek：轮转 gzip 日志本地 grep+计数/分位统计小 CLI | 2 | 3 | 2 | 7 | queued | Show HN「Parallel grep, cat and stats for rotated gzip and plain logs」（2026-12-26）；只做零依赖单文件版，不拼并行性能 |
| gguf-fit：读本地 GGUF 文件头估算权重+KV cache 内存、判断能否装进给定显存/统一内存的离线 CLI | 3 | 2 | 2 | 7 | shelved | 2026-12-30 复查：同名 gguf-fit 已于 12-01 发布（PyPI/GitHub，GGUF 头解析+KV cache+运行时 doctor），完全同题，暂缓避免重复造轮子；原来源： Show HN FitCheck（2026-12-27）、Quantized.uk（2026-12-08）、Can-I-Run-This-LLM（2026-12-26）密集出现；差异点是只读本地文件头、零联网、给脚本用的退出码 |
| heic-meta-check：HEIC 照片元数据只读检查（先报有没有 GPS/EXIF，不假装能无损清理） | 2 | 2 | 1 | 5 | queued | V2EX「Made by Ding 工具箱」报道（2026-12-28）显示 HEIC 打不开与 EXIF 读取是真实日常需求；ISOBMFF box 解析需先验证可行性 |
| export-peek：数据导出 ZIP 本地清单+敏感文件名分类+压缩包安全标记 CLI（不解压不读内容） | 3 | 3 | 2 | 8 | done | 2026-12-30 已发布，见 LOG.md |
| takeout-photo-meta：Google Photos 导出 sidecar JSON 与照片配对，本地报告含 GPS 的张数与孤儿元数据（不读像素） | 2 | 3 | 2 | 7 | queued | Takeout 浏览器（2026-12-20）指出 Photos 元数据与图片分离、含 GPS；与 exif-strip 互补，先配对报告再决定清理 |
| transcript-audit：agent 会话 JSONL 本地审计，只报密钥类别计数与最大 tool 输出占比，绝不打印值 | 3 | 3 | 2 | 8 | done | Show HN 离线密钥扫描（2026-12-23）与 claude-transcript-clean（12-28 前后）显示会话记录含密钥且体积膨胀；差异点是只审计不改文件、计数-only 报告可贴工单；2026-12-31 已发布，见 LOG.md |

| skill-drift-check：同一 skill/指令文件在多个 AI CLI 目录（.claude/.codex/.cursor 等）间的缺失与内容漂移本地检查（只报路径与哈希前几位，不打印内容） | 3 | 3 | 2 | 8 | done | 2027-01-01 已发布，见 LOG.md；差异点是只读审计不改文件、标记 skill 内脚本 |
| clipboard-privacy-check：剪贴板/粘贴内容进 AI 前的本地隐私自检清单（与 paste-redact 区别：只报告不改写、给风险分级） | 2 | 3 | 2 | 7 | queued | Product Hunt 2026-12-29 Clyr（local-first clipboard privacy）与 Show HN 2026-12-29 RedactLatch 显示剪贴板进 AI 前的隐私需求；需先确认与 paste-redact 的差异足够再排期 |
| backup-secret-check：agent/应用备份包（tar.gz/zip）分享或恢复前本地检查有没有把密钥、会话、token 一起打包（只报文件名分类与计数） | 2 | 3 | 2 | 7 | queued | Show HN miuAgent（2026-12-29）主打备份排除 API key/MCP 密钥；与 export-peek 区别是专查备份包里的凭据类文件 |
| plugin-manifest-check：agent 插件/skill 清单文件本地校验（必填字段、路径存在、名称格式、脚本声明） | 2 | 3 | 2 | 7 | queued | cursor/plugins 登顶 GitHub Trending（2026-12-31）显示插件规范正在成型；只做离线字段校验，不联网拉取 |
| pdf-peek：PDF 分享前本地检查还带着什么（信息字段/XMP/嵌入文件/JS/签名/增量更新，只报字段名与长度不打印值） | 3 | 3 | 2 | 8 | done | 2027-01-02 已发布，见 LOG.md；同时推进 local-pdf-kit 步骤 1–2 |
| office-peek：docx/xlsx/pptx 分享前本地检查（作者/批注/修订/隐藏工作表/嵌入对象，只报计数不打印值） | 2 | 3 | 2 | 7 | queued | FileLocator 元数据清理页（2026-11-11 更新，12 月仍在传播）显示 Office 文档同样带作者/批注/路径；ZIP+XML 零依赖可做，先只读报告 |
| pdf-scrub-check：PDF 元数据清理后本地复检（清理前后字段/XMP/附件计数对比，签名失效警告） | 2 | 2 | 2 | 6 | queued | KiwiDoc（V2EX，2027-01-01 报道）主打元数据清除后自动复查；先做复检报告，清理本身需评估对象流处理再排期 |

## 大项目

| 想法 | 需求证据 | 可交付性 | 工作量 | 总分 | status | 最小可验收版本 |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| safe-paste：本地安全分享套件（CLI+网页+git hook） | 3 | 2 | 1 | 6 | big | CLI 已完成；网页版与 CLI 共用测试向量、输出一致，见 [projects/safe-paste](../projects/safe-paste/README.md) |
| local-file-forge：本地优先文件转换工作台 | 3 | 1 | 0 | 4 | big | 先做 3 种纯文本格式互转（CSV/JSON/Markdown 表格）+ 批量清单，零依赖 |
| local-pdf-kit：浏览器本地 PDF 小工具集 | 3 | 2 | 1 | 6 | big | 单文件网页先做 PDF 页数/元数据查看与图片转 PDF，不上传 |
| photo-privacy-kit：本地照片隐私清理套件（EXIF/GPS 查看+无损清理+批量报告） | 3 | 2 | 1 | 6 | big | CLI 先做 JPEG/PNG 元数据查看与无损清理，批量输出清理报告，像素字节不变 |
| agent-context-pack：本地任务上下文包（收集文件/命令输出→脱敏→单文件包，跨 AI 工具复用） | 3 | 2 | 1 | 6 | big | CLI 先做目录/文件打包为 Markdown 上下文包并复用 paste-redact 脱敏，零上传 |
| data-export-kit：本地数据导出包处理套件（清单→敏感文件剔除重打包→聊天导出转 Markdown→totals-only 年度统计） | 3 | 2 | 1 | 6 | big | CLI 先做 export-peek 清单与按分类剔除重打包（新 ZIP+校验清单，原包不动） |
| local-llm-fit-kit：本地模型适配套件（GGUF 头解析+KV cache 估算+硬件内存录入，离线判断装不装得下） | 3 | 2 | 1 | 6 | shelved | 2026-12-30 复查同 gguf-fit：已有成熟同类覆盖 MVP，暂缓；原 MVP： CLI 先做 GGUF 元数据读取与权重/KV 估算，对照手工录入的显存给出 fit/不 fit 与余量 |
| local-agent-backup-kit：本地 agent 备份/恢复套件（会话与设置打包、密钥排除清单、恢复前校验，不上传） | 2 | 2 | 1 | 5 | big | MVP：CLI 打包指定 agent 目录并生成排除清单（密钥/会话文件只报计数），恢复前校验清单与哈希 |
| local-agent-ledger：本地 agent 成本/产出台账（读各 CLI 会话与 git 记录，统计每项目花费与是否落到 PR，不上传） | 3 | 2 | 1 | 6 | big | LangChain 2026-12-29 编程 agent 成本账（约一半花费没落到 PR）与 2026-12-30 趋势扫描的 agent 工具热；MVP：CLI 读 transcript-audit 式 JSONL 统计 token/行数与 git 提交关联，totals-only 报告 |

### safe-paste（难度：中）

- 目标：同一套脱敏规则覆盖 CLI、单文件网页、git 提交前检查。
- 最小可验收版本：CLI + 网页版对同一测试向量输出一致。
- 步骤：1) ✅ CLI 核心（2026-12-27） 2) 测试向量抽为 JSON 3) 单文件网页版 4) pre-commit 示例 hook 5) 规则扩充评审流程。

### local-file-forge（难度：高）

- 目标：回应 Filee / File Converter / BentoPDF 显示的“本地转换、不上传”需求，但只做零依赖能诚实交付的格式。
- 最小可验收版本：CSV ↔ JSON ↔ Markdown 表格批量互转 + 转换清单，失败不覆盖原件。
- 步骤：1) 格式矩阵与取舍说明 2) CSV/JSON 互转 CLI 3) Markdown 表格导出 4) 批量目录模式与清单 5) 单文件网页版。

### local-pdf-kit（难度：中）

- 目标：浏览器本地处理 PDF 的最小子集，不依赖外网 CDN。
- 最小可验收版本：查看页数/元数据、图片合成 PDF，文件不出浏览器。
- 步骤：1) ✅ PDF 结构解析可行性验证（2027-01-02，标记扫描+对象流盲区明示） 2) ✅ 元数据查看（pdf-peek CLI+网页版，同上） 3) 图片转 PDF 4) 合并（若零依赖可行） 5) 限制说明与测试样本。

### photo-privacy-kit（难度：中）

- 目标：发照片到二手平台/论坛/客户前，本地批量清掉 GPS、机身序列号、内嵌缩图与 AI 工作流文本块，且不重编码、不丢 ICC。
- 最小可验收版本：CLI 清理 JPEG（去 APP1/APP13/COM，保留 APP2 ICC）与 PNG（去 eXIf/tEXt/zTXt/iTXt/tIME），清理前后像素段字节一致并输出报告。
- 步骤：1) ✅ JPEG/PNG 段解析与只读查看（exif-strip --check，2026-12-29） 2) ✅ 无损清理+字节级验证测试（exif-strip，25 项测试） 3) ✅ 批量目录模式与报告（递归+JSON 报告，同上） 4) 单文件网页版 5) WebP/HEIC 支持评估。

## 已排除

- 需要登录、付费 API key 或上传用户数据才能运行的方案，默认排除。
- 涉及绕过付费墙、DRM、反爬或伪造内容的方案，永久排除。

### agent-context-pack（难度：中）

- 目标：把一个任务相关的文件、报错与笔记在本地打包成一份可粘贴/可分享的上下文包，跨 Claude Code、Codex、网页 AI 复用，且默认先脱敏。
- 最小可验收版本：CLI 输入文件/目录清单，输出单份 Markdown 上下文包（文件树+内容+大小上限截断说明），密钥与个人信息经 paste-redact 规则脱敏，测试向量覆盖。
- 步骤：1) ✅ 打包格式与截断/忽略规则（agent-context-pack/pack.py，2027-01-01 本地完成，11 项测试，待 practical-tools 建仓后推送） 2) 复用脱敏规则并抽共享测试向量 3) token 粗估与超限提示 4) 单文件网页版预览/复制 5) 导入端说明（各 AI 工具粘贴方式与限制）。

### local-llm-fit-kit（难度：中）

- 目标：下载几十 GB 模型之前，离线判断它在自己的显存/统一内存里装不装得下、上下文能开多长，不依赖网页计算器的模型库是否收录。
- 最小可验收版本：CLI 读取本地 GGUF 文件头（架构、层数、KV 头数等元数据）或手工参数，输出权重+KV cache+余量估算与 fit 判断，公式与假设写明，测试向量覆盖 GQA 与统一内存两种情形。
- 步骤：1) GGUF 头解析与元数据提取 2) KV cache 估算公式与量化档位表 3) 硬件内存录入与余量判断 4) 与公开实测数据对照校准说明 5) 单文件网页版。

### data-export-kit（难度：中）

- 目标：年末各平台数据导出包（ChatGPT/Reddit/Takeout/Twitch 等）全程本地处理：先看清装了什么，再安全地剔除敏感文件重打包、把聊天导出转成可读 Markdown、生成不含标题与人名的 totals-only 年度统计，全程不上传、不登录。
- 最小可验收版本：export-peek 清单 + 按敏感分类剔除并重打包为新 ZIP（附剔除清单与条目数/大小校验，原包字节不变），测试向量覆盖私信/IP 日志/照片三类。
- 步骤：1) ✅ 清单与敏感分类（export-peek，2026-12-30） 2) ✅ 按分类剔除重打包+校验报告（data-export-kit/repack.py，2026-12-31 本地完成，待 practical-tools 建仓后推送） 3) ChatGPT/Claude conversations.json（含分卷）转 Markdown 4) totals-only 年度统计（按月/角色计数，不输出标题） 5) 单文件网页版清单预览。

### local-agent-ledger（难度：中）

- 目标：回答「我的 coding agent 花费到底产出了什么」：本地汇总各 CLI 会话的规模/token 粗估与 git 提交/PR 的关联，不上传会话内容，报告 totals-only。
- 最小可验收版本：CLI 扫一个项目的会话 JSONL 目录与 git log，输出按周的会话数、tool output 占比、提交数与关联率，不输出任何会话文本。
- 步骤：1) 会话元数据提取（复用 transcript-audit 分类） 2) git log 关联规则 3) totals-only 周报生成 4) 多项目汇总 5) 单文件网页版预览。

### local-agent-backup-kit（难度：中）

- 目标：换机或重装前把 agent 会话、设置与 skills 在本地打包备份，明确排除密钥与登录凭据，恢复前先校验清单，全程不上传。
- 最小可验收版本：CLI 打包指定目录生成备份包+排除清单（被排除的密钥/会话文件只报分类计数），校验命令核对清单与哈希一致。
- 步骤：1) 备份清单与排除规则 2) 打包与哈希校验 3) 恢复前 dry-run 报告 4) 多 agent 目录预设 5) 单文件网页版清单预览。
- 状态：2027-01-01 新增想法，待 Lin 决定做不做，未开工。
