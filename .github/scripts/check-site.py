#!/usr/bin/env python3
"""Checks the site before it deploys: every page links only to files that exist, and nothing
private is about to be published. Run locally with:  python3 .github/scripts/check-site.py"""
import pathlib, re, sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[2]
errors = []

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k in ("href", "src") and v:
                self.refs.append(v)

def site_files():
    for p in sorted(ROOT.rglob("*")):
        rel = p.relative_to(ROOT)
        if p.is_file() and not any(part.startswith(".") for part in rel.parts) and rel.name != "README.md":
            yield p

pages = [p for p in site_files() if p.suffix == ".html"]
if not (ROOT / "index.html").is_file():
    errors.append("missing index.html")
if not (ROOT / "_headers").is_file():
    errors.append("missing _headers (security headers)")

for page in pages:
    parser = Links()
    parser.feed(page.read_text(encoding="utf-8"))
    for ref in parser.refs:
        if re.match(r"^(https?:|mailto:|tel:|#|data:|//)", ref):
            continue
        path = ref.split("#")[0].split("?")[0]
        if not path:
            continue
        target = (ROOT / path.lstrip("/")) if path.startswith("/") else (page.parent / path)
        if target.is_dir() or path.endswith("/"):
            target = target / "index.html"
        if not target.resolve().is_file():
            errors.append(f"{page.relative_to(ROOT)}: broken link {ref!r}")

for f in site_files():
    if f.suffix.lower() in (".env", ".pem", ".key", ".zip") or f.name.lower() in ("credentials.json", "id_rsa"):
        errors.append(f"{f.relative_to(ROOT)}: file type that should never be published")
    elif f.suffix in (".html", ".js", ".css", ".txt") or f.name == "_headers":
        if re.search(r"(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"]{8,}", f.read_text(encoding="utf-8"), re.I):
            errors.append(f"{f.relative_to(ROOT)}: looks like it contains a secret")

for e in errors:
    print("FAIL:", e)
print(f"Checked {len(pages)} pages. {'FAILED' if errors else 'PASSED'}: {len(errors)} problem(s)")
sys.exit(1 if errors else 0)
