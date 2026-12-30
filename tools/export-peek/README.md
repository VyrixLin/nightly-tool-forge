# export-peek

年末一堆平台发来数据导出包（ChatGPT、Reddit、Google Takeout、Twitch……），
每个都是一个 ZIP，里面混着私信、IP 日志、位置记录和照片。在把导出包丢给
某个在线查看站、发给别人或直接解压之前，先在本地看清它到底装了什么。

零依赖、不联网、**不解压、不读文件内容**：只读 ZIP 中央目录里的文件名、
大小和时间（或已解压目录的清单），所以几十 GB 的分卷导出也能秒开。

## 用途

- 清单：文件数、解压后总大小、按顶层文件夹和扩展名的分布、最大文件、
  条目日期范围；多个分卷一次传入一起看。
- 敏感文件提示（只按文件名判断）：私信/聊天记录、IP 与登录日志、位置、
  联系人、密码/令牌/Cookie、支付、健康、证件、搜索/观看历史、照片媒体。
- 压缩包安全标记：路径穿越（`../`）、绝对路径、符号链接、加密条目、
  可执行文件、嵌套压缩包、极端压缩比、重名条目、大小写不敏感重名
  （在 Windows/macOS 上解压会互相覆盖）。
- `--totals-only` 隐藏全部文件名，只留分类计数，适合截图或贴到工单里。
- `--check` 发现敏感或不安全条目时退出码为 1，可进脚本/提交前检查。

## 用法

```bash
# 单个导出包
python3 tools/export-peek/tool.py export.zip

# 分卷导出（Takeout 等）一起看
python3 tools/export-peek/tool.py takeout-001.zip takeout-002.zip

# 只报计数、不露文件名；发现敏感文件退出码 1
python3 tools/export-peek/tool.py --check --totals-only export.zip

# 已解压的目录 / JSON 报告
python3 tools/export-peek/tool.py extracted-folder/
python3 tools/export-peek/tool.py --json export.zip
```

## 示例

```text
$ python3 tools/export-peek/tool.py export.zip
export.zip: 5 file(s), 36 B uncompressed, 46 B compressed
  entry dates: 2026-12-29 .. 2026-12-29
  by top folder:
    conversations.json: 1 file(s), 29 B
    ...
  sensitive-looking files (by name only, contents not read):
    ip / login logs: 1 file(s)
      ip_logs.csv
    private messages: 2 file(s)
      conversations.json
      messages.csv
```

## 已知限制

- 敏感判断只看文件名/路径关键词，不读内容：改过名的私信文件查不出来，
  文件名里带 "history" 的普通文件也可能被误报。它是提醒，不是审计结论。
- 只支持 ZIP 与已解压目录；`.tgz`/`.7z`/`.rar` 没有中央目录，需先解压
  再用目录模式（或在导出时选 ZIP 格式）。
- 加密条目只能标记存在，无法也不尝试解密；压缩比标记是启发式的，
  大量重复文本的正常导出也可能触发。
- 条目日期来自 ZIP 时间戳（无时区、2 秒精度），只能当粗略范围看。
- 报告默认会打印文件名，文件名本身可能含私人信息；分享报告前请用
  `--totals-only` 并人工扫一遍。
