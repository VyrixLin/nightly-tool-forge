# safe-paste（大项目）

把一晚做好的 `tools/paste-redact` 扩成一套“发给 AI / 发到公开渠道之前”的本地安全分享工具：命令行、单文件网页版、git 提交前检查共用同一套规则与测试样本。

## 目标

- 同一份脱敏规则在 CLI 与浏览器里行为一致（同一组测试向量两边都过）。
- 全程本地处理、零依赖、无账号、无上传；映射文件只留在用户手里。

## 用法

### 网页版（单文件，双击可用）

打开 [`index.html`](index.html)（或在线版 <https://vyrixlin.github.io/nightly-tool-forge/safe-paste/>）：

1. 粘贴原文，点「脱敏」，复制脱敏结果发给 AI。
2. AI 回复粘回页面，点「还原」，占位符换回原文。
3. 人名 / 公司 / 项目代号填在「自定义敏感词」里（逗号分隔）。
4. 界面右上角可切换 EN / 中文。映射只留在页面内存里，关掉页面即消失。

### 命令行

```bash
cat app.log | python3 ../../tools/paste-redact/tool.py --map map.json > clean.log
python3 ../../tools/paste-redact/tool.py reply.txt --restore map.json
python3 ../../tools/paste-redact/tool.py --check app.log   # 有敏感内容退出码 1
```

### git 提交前检查

把 [`pre-commit.example.yaml`](pre-commit.example.yaml) 复制为你仓库根目录的
`.pre-commit-config.yaml`，改好 paste-redact 路径后 `pre-commit install`。
提交时会对暂存的文本文件跑 `--check`，发现密钥/个人信息就拦下，只报数量不报原文。

## 规则（CLI 与网页版一致）

邮箱、内地/香港手机号、内地身份证与 HKID（校验码验证）、银行卡（Luhn 验证）、
JWT、私钥块、常见 API key、Bearer token、URL 内嵌凭据、`password=` 类赋值、
自定义敏感词。同一值对应同一稳定占位符（如 `[EMAIL_1]`），可还原。

共享测试向量在 [`test-vectors.json`](test-vectors.json)：10 组假数据用例，
CLI（Python）与网页版（JS）对同一输入必须给出同一输出、同一计数，且还原往返一致。

## 拆分步骤

1. ✅ CLI 核心 + 测试 + `--check` 模式（2026-12-27）。
2. ✅ 抽出共享测试向量 `test-vectors.json`（2027-01-01）。
3. ✅ 单文件网页版 `index.html`，用向量文件验证与 CLI 一致（2027-01-01）。
4. ✅ git pre-commit 示例 `pre-commit.example.yaml`（2027-01-01）。
5. ✅ 规则扩充评审流程（见下，2027-01-01 定稿）。

## 规则扩充评审流程

新增一种检测格式前，必须同时满足：

- 有校验手段（校验码 / Luhn / 固定前缀等），或明确写清误伤场景与可接受理由；
- 在 `test-vectors.json` 补至少一组命中用例和一组「长得像但不该命中」的用例；
- CLI 与网页版同步改，全部向量两边全过才发布；
- 占位符标签用大写下划线命名，与现有标签不冲突。

## 已知限制

- 规则匹配不是万能的：人名、地址、公司名等自由文本靠自定义敏感词补充。
- 发送前请人工扫一遍脱敏结果；占位符映射含原文，不要外发映射文件。
- 网页版映射不落盘，刷新或关闭页面后无法还原，请在同一页面内完成往返。
- 银行卡只认通过 Luhn 的 13–19 位数字；订单号等长数字若恰好过 Luhn 会被误伤。

## 里程碑记录

- 2026-12-27：完成步骤 1，`tools/paste-redact` 通过质量门禁。
- 2027-01-01：完成步骤 2–5，safe-paste 大项目收官：网页版 + 共享向量
  （CLI 与网页版 10/10 一致）+ pre-commit 示例 + 规则评审流程。
