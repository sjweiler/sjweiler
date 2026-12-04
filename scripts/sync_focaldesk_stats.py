"""Copy the published FocalDesk statistics into the profile README."""

import re
import sys
from pathlib import Path
from urllib.request import urlopen


def read_stat(html, label, number_pattern):
    pattern = rf"<strong>\s*({number_pattern})\s*</strong>\s*<span>\s*{re.escape(label)}\s*</span>"
    matches = re.findall(pattern, html)
    if len(matches) != 1:
        raise SystemExit(f"Expected one portfolio statistic for {label}, found {len(matches)}")
    return matches[0]


def main():
    if len(sys.argv) > 1:
        html = Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        with urlopen("https://steveweiler.dev/focaldesk/", timeout=30) as response:
            html = response.read().decode("utf-8")

    lines = read_stat(html, "Lines of Rust", r"[1-9][0-9]{0,2}(?:,[0-9]{3})+")
    crates = read_stat(html, "Rust workspace crates", r"[1-9][0-9]*")
    readme = Path(__file__).resolve().parents[1] / "README.md"
    previous = readme.read_text(encoding="utf-8")
    start = "<!-- focaldesk-stats:start -->"
    end = "<!-- focaldesk-stats:end -->"
    updated, count = re.subn(
        rf"(?ms)^{re.escape(start)}\n.*?^{re.escape(end)}$",
        f"{start}\n**{lines} lines of Rust | {crates} crates | Open Source**\n{end}",
        previous,
    )
    if count != 1:
        raise SystemExit(f"Expected one FocalDesk stats block in README.md, found {count}")
    if updated != previous:
        readme.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
