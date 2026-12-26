# paste-redact

把日志、报错、工单或合同发给 AI（ChatGPT / Claude / DeepSeek 等）之前，先在本地把密钥和个人信息替换成稳定占位符；AI 回复后再本地还原。零依赖、不联网、不上传。

## 用途

- 识别：邮箱、内地手机号、+852 香港手机号、内地身份证（校验码验证）、香港身份证 HKID（校验码验证）、银行卡（Luhn 验证）、IPv4、JWT、私钥块、常见 API key（OpenAI / Anthropic / GitHub / AWS / Google / Slack 形态）、Bearer token、URL 内嵌账密、`password=` / `token=` / `secret=` 等赋值。
- 同一个值始终变成同一个占位符（如 `[EMAIL_1]`），AI 仍能分清“谁是谁”。
- `--term` 补充人名、公司名、项目代号等模式识别不了的敏感词。
- `--check` 只报告数量、不打印原文，适合放进脚本或 git hook 里做发布前检查。

## 用法

```bash
# stdin -> stdout，同时保存还原映射
cat app.log | python3 tool.py --map map.json > clean.log

# 文件输入 + 自定义敏感词
python3 tool.py ticket.txt -o clean.txt --map map.json --term 客户甲 --term 项目代号X

# 把 AI 回复中的占位符还原（映射只在本地用）
python3 tool.py reply.txt --restore map.json

# 发布前检查：发现敏感内容退出码为 1
python3 tool.py --check app.log

# 不可逆黑块模式
python3 tool.py app.log --style block
```

## 示例

输入：

```text
user alice@example.com phone 13800138000 key=sk-xxxx…（示例已省略）
```

输出：

```text
user [EMAIL_1] phone [PHONE_1] key=[API_KEY_1]
```

stderr 会报告每类替换数量（不含原文），例如 `redacted: API_KEY×1, EMAIL×1`。

## 已知限制

- 模式识别不可能 100%：人名、地址、公司名、内部主机名等没有校验码，必须用 `--term` 补充，并人工扫一遍脱敏结果再发送。
- 香港手机号只识别带 `+852` 前缀的写法，避免把普通 8 位数字误伤；无前缀号码请用 `--term` 或人工处理。
- 已发出去的真实密钥无法靠脱敏挽回：应立即到服务商处轮换/吊销。
- `--map` 映射文件内含原文，请勿外发、勿提交到仓库；用完即删。
- 银行卡只做 Luhn 校验，约十分之一的随机长数字也可能通过，可能误伤订单号；发送前请核对占位符位置。
