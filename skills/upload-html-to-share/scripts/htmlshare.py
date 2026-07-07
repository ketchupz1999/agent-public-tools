#!/usr/bin/env python3
"""htmlshare — CLI for sharing HTML, text, and Markdown files."""

import argparse
import json
import os
import sys
import webbrowser

try:
    import requests
except ImportError:
    print("Error: 'requests' is required. Install it with: pip install requests", file=sys.stderr)
    sys.exit(1)

DEFAULT_SERVER = "https://share.goutuizi.top"
CONFIG_PATH = os.path.expanduser(os.environ.get("HTMLSHARE_CONFIG", "~/.config/htmlshare.json"))


def load_config():
    env_key = os.environ.get("HTMLSHARE_API_KEY")
    if env_key:
        return {
            "server": os.environ.get("HTMLSHARE_SERVER", DEFAULT_SERVER),
            "api_key": env_key,
        }

    if not os.path.exists(CONFIG_PATH):
        print(
            f"Error: Config file not found at {CONFIG_PATH}\n"
            "Either set HTMLSHARE_API_KEY in the environment, or create the config file:\n"
            "Create it with:\n"
            '  mkdir -p ~/.config\n'
            f'  echo \'{{"server": "https://share.goutuizi.top", "api_key": "sk-xxxxxxxxxxxx"}}\' > {CONFIG_PATH}',
            file=sys.stderr,
        )
        sys.exit(1)
    try:
        with open(CONFIG_PATH) as f:
            cfg = json.load(f)
    except json.JSONDecodeError as e:
        print(f"Error: Config file is not valid JSON: {e}", file=sys.stderr)
        sys.exit(1)

    if "server" not in cfg or "api_key" not in cfg:
        print(
            f"Error: Config file must contain 'server' and 'api_key' fields.",
            file=sys.stderr,
        )
        sys.exit(1)
    return cfg


def make_headers(cfg):
    return {"Authorization": f"Bearer {cfg['api_key']}"}


def handle_response(resp, verbose=False):
    """Print error from API response and exit if status is not 2xx."""
    if verbose:
        print(json.dumps(resp.json() if resp.content else {}, indent=2, ensure_ascii=False))
    if not resp.ok:
        try:
            body = resp.json()
            msg = body.get("error") or body.get("message") or json.dumps(body)
        except Exception:
            msg = resp.text or f"HTTP {resp.status_code}"
        print(f"Error ({resp.status_code}): {msg}", file=sys.stderr)
        sys.exit(1)
    return resp.json() if resp.content else {}


def _mime_for_file(filename):
    """Infer multipart MIME from file extension."""
    lower = filename.lower()
    if lower.endswith((".html", ".htm")):
        return "text/html"
    if lower.endswith(".txt"):
        return "text/plain"
    if lower.endswith((".md", ".markdown")):
        return "text/markdown"
    return "application/octet-stream"


def cmd_upload(args, cfg):
    if not os.path.isfile(args.file):
        print(f"Error: File not found: {args.file}", file=sys.stderr)
        sys.exit(1)

    url = f"{cfg['server'].rstrip('/')}/api/upload"
    data = {}
    if args.slug:
        data["slug"] = args.slug
    if args.title:
        data["title"] = args.title

    mime_type = _mime_for_file(args.file)
    try:
        with open(args.file, "rb") as fh:
            resp = requests.post(
                url,
                headers=make_headers(cfg),
                files={"file": (os.path.basename(args.file), fh, mime_type)},
                data=data,
                timeout=30,
            )
    except requests.ConnectionError:
        print(f"Error: Could not connect to {cfg['server']}", file=sys.stderr)
        sys.exit(1)
    except requests.Timeout:
        print("Error: Request timed out.", file=sys.stderr)
        sys.exit(1)

    body = handle_response(resp, verbose=args.verbose)

    page_url = body.get("url") or f"{cfg['server'].rstrip('/')}/{body.get('slug', '')}"
    if not args.verbose:
        print(page_url)
    if args.open:
        webbrowser.open(page_url)


def cmd_list(args, cfg):
    url = f"{cfg['server'].rstrip('/')}/api/list"
    try:
        resp = requests.get(url, headers=make_headers(cfg), timeout=15)
    except requests.ConnectionError:
        print(f"Error: Could not connect to {cfg['server']}", file=sys.stderr)
        sys.exit(1)
    except requests.Timeout:
        print("Error: Request timed out.", file=sys.stderr)
        sys.exit(1)

    body = handle_response(resp, verbose=args.verbose)

    pages = body if isinstance(body, list) else body.get("pages", [])

    if args.json or args.verbose:
        print(json.dumps(pages, indent=2, ensure_ascii=False))
        return

    if not pages:
        print("No pages found.")
        return

    # Print a simple table
    col_id    = max(len("ID"),    max(len(str(p.get("id", "")))    for p in pages))
    col_slug  = max(len("SLUG"),  max(len(str(p.get("slug", "")))  for p in pages))
    col_title = max(len("TITLE"), max(len(str(p.get("title", ""))) for p in pages))
    col_url   = len("URL")

    header = f"{'ID':<{col_id}}  {'SLUG':<{col_slug}}  {'TITLE':<{col_title}}  URL"
    print(header)
    print("-" * len(header))
    for p in pages:
        page_id    = str(p.get("id", ""))
        slug       = str(p.get("slug", ""))
        title      = str(p.get("title", ""))
        page_url   = str(p.get("url", f"{cfg['server'].rstrip('/')}/{slug}"))
        print(f"{page_id:<{col_id}}  {slug:<{col_slug}}  {title:<{col_title}}  {page_url}")


def cmd_delete(args, cfg):
    if not args.force:
        answer = input(f"Delete page '{args.id}'? [y/N] ").strip().lower()
        if answer not in ("y", "yes"):
            print("Aborted.")
            return

    url = f"{cfg['server'].rstrip('/')}/api/pages/{args.id}"
    try:
        resp = requests.delete(url, headers=make_headers(cfg), timeout=15)
    except requests.ConnectionError:
        print(f"Error: Could not connect to {cfg['server']}", file=sys.stderr)
        sys.exit(1)
    except requests.Timeout:
        print("Error: Request timed out.", file=sys.stderr)
        sys.exit(1)

    handle_response(resp, verbose=args.verbose)
    if not args.verbose:
        print(f"Deleted page {args.id}.")


def cmd_open(args, cfg):
    page_url = f"{cfg['server'].rstrip('/')}/p/{args.id}"
    print(f"Opening {page_url}")
    webbrowser.open(page_url)


def main():
    parser = argparse.ArgumentParser(
        prog="htmlshare",
        description="Upload HTML, TXT, or Markdown files and get shareable public URLs.",
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Print full JSON response")

    subparsers = parser.add_subparsers(dest="command", required=True)

    # upload
    p_upload = subparsers.add_parser("upload", help="Upload an HTML, TXT, or Markdown file")
    p_upload.add_argument("file", help="Path to the .html, .txt, .md, or .markdown file")
    p_upload.add_argument("--slug", help="Custom URL slug")
    p_upload.add_argument("--title", help="Page title")
    p_upload.add_argument("--open", action="store_true", help="Open the URL in browser after upload")
    p_upload.add_argument("--verbose", "-v", action="store_true", default=argparse.SUPPRESS, help="Print full JSON response")

    # list
    p_list = subparsers.add_parser("list", help="List all uploaded pages")
    p_list.add_argument("--json", action="store_true", help="Output raw JSON")
    p_list.add_argument("--verbose", "-v", action="store_true", default=argparse.SUPPRESS, help="Print full JSON response")

    # delete
    p_delete = subparsers.add_parser("delete", help="Delete a page by ID")
    p_delete.add_argument("id", help="Page ID")
    p_delete.add_argument("--force", "-f", action="store_true", help="Skip confirmation prompt")
    p_delete.add_argument("--verbose", "-v", action="store_true", default=argparse.SUPPRESS, help="Print full JSON response")

    # open
    p_open = subparsers.add_parser("open", help="Open a page URL in browser")
    p_open.add_argument("id", help="Page ID or slug")
    p_open.add_argument("--verbose", "-v", action="store_true", default=argparse.SUPPRESS, help="Print full JSON response")

    args = parser.parse_args()
    cfg = load_config()

    if args.command == "upload":
        cmd_upload(args, cfg)
    elif args.command == "list":
        cmd_list(args, cfg)
    elif args.command == "delete":
        cmd_delete(args, cfg)
    elif args.command == "open":
        cmd_open(args, cfg)


if __name__ == "__main__":
    main()
