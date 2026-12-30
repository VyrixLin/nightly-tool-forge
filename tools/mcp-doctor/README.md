# mcp-doctor

检查 MCP 客户端配置文件里那些「静默失败」的常见错误：Claude Code /
Claude Desktop / Cursor 读 JSON 的 `mcpServers`，VS Code 读 JSON 的
`servers`，Codex 读 TOML 的 `[mcp_servers.<name>]`——写混了客户端通常
不报错，服务器就是不出现。这个零依赖、只读、不联网的命令行工具把这类
问题一次列清，报告只报文件名、服务器名和键名，绝不打印任何值。

## 用途

- 新增/修改 MCP 服务器后，先本地检查再重启客户端，少猜「为什么没加载」
- 同一个项目同时给 Claude Code 和 Codex 配 MCP 时，检查两边格式有没有串
- 提交 `.mcp.json` 等可能进 git 的配置前，拦截写死的疑似真实密钥
- `--strict` 放进 CI / pre-commit，警告也让退出码为 1

## 用法

```bash
# 检查单个文件（按扩展名识别 JSON / TOML）
python3 tools/mcp-doctor/tool.py .mcp.json

# 一次检查多个客户端的配置
python3 tools/mcp-doctor/tool.py .mcp.json .cursor/mcp.json ~/.codex/config.toml

# 扫描项目目录，自动找已知位置的配置文件
python3 tools/mcp-doctor/tool.py .

# 机器可读输出 + 警告也失败（CI 用）
python3 tools/mcp-doctor/tool.py .mcp.json --format json --strict
```

检查项包括：

- 根键/表名写错方言（JSON 里写 `mcp_servers`、TOML 里写 `[mcpServers]`）
- 服务器既没有 `command` 也没有 `url`（invalid transport），或两者都写
- `command` 写成列表、`args` 不是字符串列表、`env`/`headers` 值不是字符串
- `type: http/sse` 却只有 `command`，或 `type: stdio` 却只有 `url`
- Codex 里用 `headers` 而非 `http_headers`、`startup_timeout_sec` 非正数、
  JSON 里误用 Codex 专属的 `env_vars` / `bearer_token_env_var`
- 远程 `url` 用明文 http（localhost 除外）
- `env` / `headers` / `args` 里形似真实密钥的写死值（`${VAR}` 等占位符不报）

退出码：`0` 无错误（警告默认不影响）、`1` 有错误或 `--strict` 下有警告、
`2` 文件不存在/不可读/扩展名不支持。

## 示例

```text
$ python3 tools/mcp-doctor/tool.py .mcp.json ~/.codex/config.toml
error: .mcp.json [docs] neither `command` nor `url` set; clients reject or silently skip this server (invalid transport)
warning: .mcp.json [docs] `env.API_KEY` looks like a literal secret; reference an environment variable instead, especially if this file is committed
mcp-doctor: 2 file(s), 3 server(s), 1 error(s), 1 warning(s)
```

## 已知限制

- 只做静态结构检查：不启动服务器、不验证命令是否存在于 PATH、不测试
  URL 连通性，也不验证某个客户端版本的全部字段语义。
- 密钥识别是启发式的（常见前缀形状），认不出的写死密钥不会报；占位符
  写法超出 `${VAR}` / `$VAR` / `<...>` 等常见形式时可能误报。
- TOML 检查需要 Python 3.11+（标准库 `tomllib`）；JSON 检查无此要求。
- 目录扫描只看已知位置（`.mcp.json`、`.cursor/mcp.json`、
  `.vscode/mcp.json`、`.codex/config.toml`、`claude_desktop_config.json`），
  其他位置请直接传文件路径。
- 客户端格式在演进（如改名、字段调整）；发现与最新版客户端不一致时，
  以客户端官方文档为准。
