# agent-public-tools

Open, reusable agent skills and helper scripts.

## Contents

| Path | Purpose |
| --- | --- |
| `scripts/htmlshare.py` | CLI for uploading HTML, Markdown, or text files to a compatible html-sharing-site server. |
| `skills/upload-html-to-share/` | Codex skill instructions for using the htmlshare CLI safely. |

## htmlshare CLI

Configure with environment variables:

```bash
export HTMLSHARE_SERVER="https://share.example.com"
export HTMLSHARE_API_KEY="sk-your-key"
python3 scripts/htmlshare.py upload report.html --title "Report"
```

Or with a JSON config:

```bash
mkdir -p ~/.config
cat > ~/.config/htmlshare.json <<'JSON'
{
  "server": "https://share.example.com",
  "api_key": "sk-your-key"
}
JSON
```

Then run:

```bash
python3 scripts/htmlshare.py upload notes.md --title "Notes"
python3 scripts/htmlshare.py list
python3 scripts/htmlshare.py open <id-or-slug>
```

## Safety

Uploaded content becomes publicly accessible on the target server. Review files before upload and never publish secrets, cookies, private keys, API keys, or private user data.

## License

BSD Zero Clause License. See `LICENSE`.
