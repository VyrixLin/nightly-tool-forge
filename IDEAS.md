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
| exif-strip：照片 EXIF/GPS 无损批量清理 CLI（JPEG/PNG，不重编码） | 3 | 2 | 2 | 7 | queued | V2EX MetaTool（2026-12-23）与多个零上传 EXIF 清理工具在 12 月下旬密集上线；CLI 批量版仍少 |
| env-check：.env 与 .env.example 键名对比+模板密钥扫描（只报键名） | 3 | 3 | 2 | 8 | queued | Show HN「100% client-side .env diff…」（2026-12-16）、envdiff/envscope 均在 12 月下旬发布；需找差异点避免重复造轮子 |
| jsonl-doctor：JSONL 坏行定位+字段/类型统计 CLI | 2 | 3 | 3 | 8 | queued | V2EX Neon DevTools（2026-12-21）的 JSONL & AI Eval Studio 显示日志排查需求；纯本地零依赖可做 |

## 大项目

| 想法 | 需求证据 | 可交付性 | 工作量 | 总分 | status | 最小可验收版本 |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| safe-paste：本地安全分享套件（CLI+网页+git hook） | 3 | 2 | 1 | 6 | big | CLI 已完成；网页版与 CLI 共用测试向量、输出一致，见 [projects/safe-paste](../projects/safe-paste/README.md) |
| local-file-forge：本地优先文件转换工作台 | 3 | 1 | 0 | 4 | big | 先做 3 种纯文本格式互转（CSV/JSON/Markdown 表格）+ 批量清单，零依赖 |
| local-pdf-kit：浏览器本地 PDF 小工具集 | 3 | 2 | 1 | 6 | big | 单文件网页先做 PDF 页数/元数据查看与图片转 PDF，不上传 |
| photo-privacy-kit：本地照片隐私清理套件（EXIF/GPS 查看+无损清理+批量报告） | 3 | 2 | 1 | 6 | big | CLI 先做 JPEG/PNG 元数据查看与无损清理，批量输出清理报告，像素字节不变 |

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
- 步骤：1) PDF 结构解析可行性验证 2) 元数据查看 3) 图片转 PDF 4) 合并（若零依赖可行） 5) 限制说明与测试样本。

### photo-privacy-kit（难度：中）

- 目标：发照片到二手平台/论坛/客户前，本地批量清掉 GPS、机身序列号、内嵌缩图与 AI 工作流文本块，且不重编码、不丢 ICC。
- 最小可验收版本：CLI 清理 JPEG（去 APP1/APP13/COM，保留 APP2 ICC）与 PNG（去 eXIf/tEXt/zTXt/iTXt/tIME），清理前后像素段字节一致并输出报告。
- 步骤：1) JPEG/PNG 段解析与只读查看 2) 无损清理+字节级验证测试 3) 批量目录模式与报告 4) 单文件网页版 5) WebP 支持评估。

## 已排除

- 需要登录、付费 API key 或上传用户数据才能运行的方案，默认排除。
- 涉及绕过付费墙、DRM、反爬或伪造内容的方案，永久排除。
