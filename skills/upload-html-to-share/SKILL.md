---
name: upload-html-to-share
description: 上传并分享 HTML、TXT 或 Markdown 文件，返回公开可访问链接
---

# upload-html-to-share — HTML/TXT/Markdown 分享

## 触发

用户需要把本地 `.html`、`.txt`、`.md`、`.markdown` 文件上传成公开链接时使用本 skill。

典型场景：

- 分享 agent 生成的 HTML 报告、图表页、审计页。
- 直接分享 Markdown 笔记、调研报告、计划、复盘。
- 分享纯文本日志摘录或轻量说明。
- 用固定 slug 覆盖更新同一个公开链接。

## 不触发

- 只需要生成或美化 HTML / Markdown，但不需要公开链接。
- 需要微信公众号样式 HTML 时，先用对应转换 skill 生成内容，再按需回到本 skill 上传。
- 需要自定义视觉、交互图表、前端组件或完整页面布局时，先生成 HTML，再上传。

## CLI 入口

优先使用本 skill 自带的 CLI：

```bash
python3 scripts/htmlshare.py ...
```

如果 CLI 已安装到 PATH，也可以直接使用：

```bash
htmlshare ...
```

如果当前运行目录不是 `skills/upload-html-to-share/`，先进入这个 skill 目录再执行，或从仓库根目录运行 `python3 skills/upload-html-to-share/scripts/htmlshare.py ...`。

## 硬门禁

- 上传内容会公开访问；上传前确认文件不含 API key、cookie、私钥、内部凭证或用户未授权公开的内容。
- 用户没有明确要求公开链接时，不主动上传。
- 覆盖固定 slug 会改变已有公开链接内容；必须有用户明确授权或任务语义明确要求覆盖。
- 删除页面是外部状态变更；必须有用户明确授权，才能执行 `delete --force`。
- 不要在回复、日志或文档里打印完整 `HTMLSHARE_API_KEY`。

## 决策规则

- 已有 `.md`：直接上传 Markdown；服务端会渲染为阅读页，不要先转 HTML。
- 已有 `.html`：直接上传 HTML。
- 只有纯文本：可直接上传 `.txt`；需要结构化阅读时先整理成 Markdown。

## 最小命令

```bash
python3 scripts/htmlshare.py upload notes/report.md --title "调研报告"
python3 scripts/htmlshare.py upload output/report.html --slug report --title "Report"
python3 scripts/htmlshare.py list --json
python3 scripts/htmlshare.py delete <id-or-slug> --force
```

完整命令、配置检查和 verbose 用法见 `references/cli-usage.md`；只有需要排障或补充命令时再读。

## 错误处理

- 支持扩展名：`.html`、`.htm`、`.txt`、`.md`、`.markdown`。
- 文件大小上限：10MB。
- 缺配置时检查 `HTMLSHARE_API_KEY`、`HTMLSHARE_SERVER`、`HTMLSHARE_CONFIG`、`~/.config/htmlshare.json`，细节见 `references/cli-usage.md`。
- 返回 403 且响应含 `reason` 时，这是内容审核拒绝；把服务端 reason 原样反馈给用户，不要改写成脚本失败。
