from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"

class AssetParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("src", "href"):
            value = attrs.get(key, "")
            if not value or value.startswith(("#", "https://", "http://", "mailto:", "tel:", "data:", "javascript:")):
                continue
            path = urlsplit(value).path
            if path:
                self.refs.append(path)

def main():
    errors = []
    html_files = sorted(WEB.rglob("*.html"))
    if not html_files:
        errors.append("No HTML files found under web/")
    for html in html_files:
        parser = AssetParser()
        parser.feed(html.read_text(encoding="utf-8"))
        for ref in parser.refs:
            target = (html.parent / ref).resolve()
            if not target.exists():
                errors.append(f"{html.relative_to(ROOT)} -> missing local asset: {ref}")
    if errors:
        print("\n".join(errors))
        return 1
    print(f"Checked {len(html_files)} HTML pages: local href/src targets exist.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
