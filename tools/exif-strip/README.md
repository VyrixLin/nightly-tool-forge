# exif-strip

把照片发到二手平台、论坛、客户或公开仓库之前，在本地批量清掉藏在文件里的
EXIF/GPS、XMP、IPTC 和文本元数据。零依赖、不联网、**不重编码像素**：
JPEG 的压缩扫描数据和 PNG 的 IDAT 块逐字节保留，只删元数据段。

## 用途

- JPEG：删除 APP1（EXIF，含 GPS 坐标、机身序列号、内嵌缩略图；以及 XMP）、
  APP13（IPTC/Photoshop）、COM 注释段；保留 APP0（JFIF）与 APP2（ICC 色彩配置）。
- PNG：删除 eXIf、tEXt、zTXt、iTXt（含 AI 工作流文本与 XMP）、tIME 块；
  保留 IDAT 像素块与 iCCP/gAMA 等色彩块。
- 清理后自动复检一遍清理结果，确认没有元数据段残留才写出。
- 若 EXIF 方向（Orientation）不是 1，会警告：删掉方向标记后部分查看器可能
  把照片显示成横的，应先把像素本身旋转好再清理。

## 用法

```bash
# 单张：写出 photo.clean.jpg，原图不动
python3 tools/exif-strip/tool.py photo.jpg

# 整个目录递归批量（只处理 .jpg/.jpeg/.png）
python3 tools/exif-strip/tool.py photos/

# 只检查不写文件；发现元数据退出码为 1，可进脚本/CI/提交前检查
python3 tools/exif-strip/tool.py --check photos/

# 清理结果写到指定目录 / 显式覆盖原图 / JSON 报告
python3 tools/exif-strip/tool.py --out-dir clean/ a.jpg b.png
python3 tools/exif-strip/tool.py --in-place photo.jpg
python3 tools/exif-strip/tool.py --json --check photo.jpg
```

## 示例

```text
$ python3 tools/exif-strip/tool.py --check photo.jpg
photo.jpg: found APP1 (EXIF) 48123B, APP1 (XMP) 2048B (total 50171B)
  warning: EXIF orientation was 6; after stripping some viewers may show
  this photo rotated — rotate the pixels first if it looks sideways

$ python3 tools/exif-strip/tool.py photo.jpg
photo.jpg: removed APP1 (EXIF) 48123B, APP1 (XMP) 2048B (total 50171B) -> photo.clean.jpg
```

## 已知限制

- 只支持 JPEG 与 PNG；HEIC、WebP、AVIF、GIF 会报错跳过（退出码 2），
  不会假装清理成功。
- 删除的是整个元数据段：EXIF 里的拍摄参数（光圈/快门/ISO）也会一起没了，
  需要保留拍摄信息时请先备份原图（默认写 `.clean` 副本就是为了这个）。
- 方向标记随 EXIF 一起删除且不旋转像素；Orientation ≠ 1 时工具只警告，
  不自动旋转（旋转需要重编码，与"无损"目标冲突）。
- 像素内容本身若拍到了门牌、屏幕、证件等，元数据清理帮不了，要人工检查。
- 损坏或截断的文件会报错而不是输出半成品。
