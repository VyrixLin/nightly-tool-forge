# skill-drift-check

只读审计：同一个 agent skill（`SKILL.md` 文件夹）在 `.agents/skills`、`.claude/skills`、`.codex/skills`、`.cursor/skills`、`.github/skills` 里的多份副本有没有漂移。

不同 AI 工具读不同的 skill 目录，同一份 skill 很容易被复制三四份：改了一份忘了其他份、某个工具里根本没有、软链接断了、frontmatter 里的 `name` 和文件夹名对不上。同步工具会直接改文件；这个工具只报告，先看清再决定怎么同步。报告只给路径、哈希前 12 位和问题清单，绝不打印文件内容。

它还会标记 skill 里带的脚本/可执行文件（`.sh`、`.ps1`、`.exe` 等）——2026 年 12 月出现过大量伪造 skill 诱导 agent 运行脚本的事件，装新 skill 前先盘点一遍更安心。

## 用法

```bash
python3 tools/skill-drift-check/tool.py .        # 扫项目目录下的已知 skill 根目录
python3 tools/skill-drift-check/tool.py ~        # 扫 home 目录
python3 tools/skill-drift-check/tool.py --check .   # 有问题退出码 1，可进脚本/CI
python3 tools/skill-drift-check/tool.py --json .    # JSON 报告
python3 tools/skill-drift-check/tool.py .claude/skills .agents/skills  # 显式指定根目录
```

在线版（粘贴多份 `SKILL.md` 对比，浏览器本地运行）：https://vyrixlin.github.io/nightly-tool-forge/ （中文版 https://vyrixlin.github.io/nightly-tool-forge/zh/ ）

## 示例

```text
Skill roots:
  agents: /home/you/project/.agents/skills
  claude: /home/you/project/.claude/skills
Skills found: 2

alpha [ok]
  agents: hash 3f9a1c2b8d04 files 1
  claude: hash 3f9a1c2b8d04 files 1

beta [DRIFT]
  agents: hash 91be77aa10c2 files 2
  claude: hash 04d5e6f7a891 files 2
  ! copies differ (drift)
```

检查项：副本是否逐字节一致（SHA-256）、某根目录缺失、断裂软链接、缺 `SKILL.md`、frontmatter 缺 `name`/`description`、`name` 与文件夹名不一致、`name` 不是小写连字符格式、`description` 超过 1024 字符、skill 内含脚本/可执行文件。

## 已知限制

- 只读报告，不同步、不修复、不删除任何文件；怎么处理由你决定。
- 哈希覆盖 skill 文件夹内全部文件（含子目录）；只改了无关文件也会报漂移。
- frontmatter 只解析简单的 `key: value` 行，不支持多行 YAML 值。
- 脚本标记只看扩展名与可执行位，不判断脚本是否恶意；无扩展名且不可执行的脚本可能漏报。
- 已知根目录是 2026 年 12 月各工具的常见路径；工具改路径后可用显式根目录参数绕过。
- 在线版只能对比粘贴的 `SKILL.md` 文本，不能扫本地目录，也看不到 skill 里的其他文件。
