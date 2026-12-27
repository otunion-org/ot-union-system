from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1] / "frontend"
ERRORS: list[str] = []


class FrontendParser(HTMLParser):
    def __init__(self, source: Path) -> None:
        super().__init__(convert_charrefs=True)
        self.source = source
        self.ids: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        element_id = values.get("id")
        if element_id:
            if element_id in self.ids:
                ERRORS.append(f"{self.source.relative_to(ROOT)}: duplicate id={element_id!r}")
            self.ids.add(element_id)

        for attr in ("src", "href"):
            value = values.get(attr)
            if not value:
                continue
            parsed = urlsplit(value)
            if parsed.scheme or parsed.netloc or value.startswith(("#", "/")):
                continue
            target = (self.source.parent / parsed.path).resolve()
            if not target.exists():
                ERRORS.append(
                    f"{self.source.relative_to(ROOT)}: missing local {attr} target {value!r}"
                )


def main() -> int:
    html_files = sorted(ROOT.glob("*.html"))
    if not html_files:
        ERRORS.append("No HTML entry files found in frontend/")

    for source in html_files:
        parser = FrontendParser(source)
        try:
            parser.feed(source.read_text(encoding="utf-8"))
            parser.close()
        except Exception as exc:  # report parser/read errors as CI failures
            ERRORS.append(f"{source.relative_to(ROOT)}: {exc}")

    if ERRORS:
        print("\n".join(f"ERROR: {item}" for item in ERRORS))
        return 1

    print(f"Checked {len(html_files)} HTML files and their local href/src references.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
