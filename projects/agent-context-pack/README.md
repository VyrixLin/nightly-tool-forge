# agent-context-pack

把一个任务相关的文件、报错与笔记在本地打包成一份 Markdown 上下文包，跨 Claude Code、Codex、网页 AI 复用。全程本地、零依赖、不上传。

## 进度

- 步骤 1（2027-01-01，本地完成，待 practical-tools 建仓后推送）：打包格式、忽略规则、截断规则。`pack.py` 收集指定文件/目录，跳过 `.git`、`node_modules`、缓存、二进制与常见大文件，单文件与总大小有上限、超限明确标注，输出先文件树后内容。
- 步骤 2（待做）：复用 paste-redact 脱敏规则，共享测试向量。**在步骤 2 完成前，打包结果没有脱敏**，包头会写明；`--warn-secrets` 可先数一遍疑似密钥（只报计数）。
- 步骤 3（待做）：token 粗估与超限提示。
- 步骤 4（待做）：单文件网页版预览/复制。
- 步骤 5（待做）：各 AI 工具粘贴方式与限制说明。

## 用法

```bash
python3 pack.py src/ notes.md -o context.md
python3 pack.py . --max-file-kb 64 --max-total-kb 512 --warn-secrets -o context.md
python3 pack.py error.log --title "Bug: login fails" -o context.md
```

## 已知限制

- 还没有脱敏（步骤 2）；分享前请人工检查，或先用 nightly-tool-forge 的 paste-redact 处理。
- 忽略规则是固定清单 + `--ignore` 追加，不读 `.gitignore`。
- token 数不估算（步骤 3），只有字节上限。
