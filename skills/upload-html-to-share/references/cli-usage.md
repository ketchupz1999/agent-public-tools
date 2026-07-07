# upload-html-to-share CLI Usage

## 配置读取顺序

CLI 按顺序读取：

1. `HTMLSHARE_API_KEY`，可选 `HTMLSHARE_SERVER`。
2. `HTMLSHARE_CONFIG` 指定的 JSON 文件。
3. 默认 `~/.config/htmlshare.json`。

缺配置时先检查：

```bash
python3 - <<'PY'
import os, pathlib
p = pathlib.Path(os.environ.get("HTMLSHARE_CONFIG", "~/.config/htmlshare.json")).expanduser()
print("config_path=", p)
print("config_exists=", p.exists())
print("has_env_key=", bool(os.environ.get("HTMLSHARE_API_KEY")))
PY
```

如果没有配置也没有环境变量，向用户索取 API key 或让用户设置 `HTMLSHARE_API_KEY`。不要打印完整 key。

## 常用命令

```bash
# 上传 Markdown，返回公开 URL
python3 scripts/htmlshare.py upload notes/report.md --title "调研报告"

# 上传 HTML
python3 scripts/htmlshare.py upload output/report.html --title "Dashboard"

# 上传纯文本
python3 scripts/htmlshare.py upload output/log.txt --title "错误日志摘录"

# 指定固定 slug；再次上传同 slug 会覆盖同一链接
python3 scripts/htmlshare.py upload notes/daily.md --slug daily-brief --title "Daily Brief"

# 列出当前账号页面
python3 scripts/htmlshare.py list
python3 scripts/htmlshare.py list --json

# 删除页面
python3 scripts/htmlshare.py delete <id-or-slug> --force

# 打开页面
python3 scripts/htmlshare.py open <id-or-slug>

# 查看 API 原始响应
python3 scripts/htmlshare.py upload notes/report.md -v
```

`--verbose/-v` 可以放在子命令前后：

```bash
python3 scripts/htmlshare.py -v upload notes/report.md
python3 scripts/htmlshare.py upload notes/report.md -v
```
