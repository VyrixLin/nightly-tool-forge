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

## 大项目

| 想法 | 需求证据 | 可交付性 | 工作量 | 总分 | status | 最小可验收版本 |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| safe-paste：本地安全分享套件（CLI+网页+git hook） | 3 | 2 | 1 | 6 | big | CLI 已完成；网页版与 CLI 共用测试向量、输出一致，见 [projects/safe-paste](../projects/safe-paste/README.md) |
| local-file-forge：本地优先文件转换工作台 | 3 | 1 | 0 | 4 | big | 先做 3 种纯文本格式互转（CSV/JSON/Markdown 表格）+ 批量清单，零依赖 |
| local-pdf-kit：浏览器本地 PDF 小工具集 | 3 | 2 | 1 | 6 | big | 单文件网页先做 PDF 页数/元数据查看与图片转 PDF，不上传 |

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

## 已排除

- 需要登录、付费 API key 或上传用户数据才能运行的方案，默认排除。
- 涉及绕过付费墙、DRM、反爬或伪造内容的方案，永久排除。
