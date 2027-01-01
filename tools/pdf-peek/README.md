# pdf-peek

发 PDF 之前，先在本地看清它还带着什么：文档信息字段（标题/作者/主题/关键词/创建软件/日期）、XMP 元数据、嵌入文件、JavaScript 动作、表单、批注、链接、数字签名、加密，以及增量更新次数（旧版本内容可能还在文件里）。只读、不改文件、不联网。**默认不打印字段值**，只报字段名、是否已设置和长度，所以报告可以直接贴到工单或聊天里；想看值时自己加 `--show-values`。

Before sharing a PDF, see what it still carries — document-info fields, XMP metadata, embedded files, JavaScript, forms, annotations, links, signatures, encryption, and incremental updates that may keep removed content in the file. Read-only, local, zero dependencies. Values are hidden by default so the report is safe to paste anywhere.

## 用法

```bash
# 看一份 PDF 带了什么（值不打印）
python3 tools/pdf-peek/tool.py contract.pdf

# 分享前检查：有需要复核的项就退出码 1，可放进脚本
python3 tools/pdf-peek/tool.py --check contract.pdf

# 批量扫一个目录（递归 *.pdf），JSON 输出给脚本用
python3 tools/pdf-peek/tool.py --json ~/Documents/contracts/

# 自己确认时才显示字段值
python3 tools/pdf-peek/tool.py --show-values contract.pdf

# stdin
cat contract.pdf | python3 tools/pdf-peek/tool.py -
```

## 示例

```text
$ python3 tools/pdf-peek/tool.py --check contract.pdf
contract.pdf: PDF 1.7, 48213 bytes, pages ~3 (3 page object(s) visible), %%EOF x2
  document info fields present (values hidden; --show-values to reveal):
    /Title: set, length 21
    /Author: set, length 9
    /Creator: set, length 14
  markers: annotations x2, uri_links x1, xmp_metadata x1
  check before sharing:
    ! XMP metadata stream
    ! document info field /Author is set (value not shown)
    ! document info field /Title is set (value not shown)
    ! 2 incremental updates (%%EOF x2); earlier versions may still contain removed content
（退出码 1）
```

干净的 PDF 输出 `check before sharing: nothing flagged`，`--check` 退出码 0。不是 PDF 或文件不存在时退出码 2。

在线版：https://vyrixlin.github.io/nightly-tool-forge/ （中文版 https://vyrixlin.github.io/nightly-tool-forge/zh/），把 PDF 拖进浏览器本地检查，不上传。

## 已知限制

- 这是结构标记扫描，不是完整 PDF 解析器：压缩对象流（object streams）里的字典看不见，报告会标注 `object_streams` 提醒可能有遗漏；页数是 `/Count` 与可见 page 对象的估算。
- 只报告、不清理：它告诉你发出去之前该处理什么，不修改文件（清理元数据请用你信任的 PDF 工具，并注意清理会使已有数字签名失效）。
- 字段值可能以其他编码或间接引用存放，此时长度/是否已设置是尽力而为的估算；加密 PDF 只能看到外层结构。
- 标记出现在页面内容流的文本里时可能误报；`--check` 的含义是「值得人工看一眼」，不是「一定有问题」。
