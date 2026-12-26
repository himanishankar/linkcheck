"""Find broken web links in Markdown files.

Usage: python linkcheck.py [folder]
"""
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

LINK = re.compile(r"https?://[^\s)\]>\"'`]+")


def find_links(folder):
    """Yield (file, line number, url) for each link in the .md files."""
    for path in Path(folder).rglob("*.md"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        for number, line in enumerate(text.splitlines(), 1):
            for url in LINK.findall(line):
                yield path, number, url.rstrip(".,;:")


def check(url, method="HEAD"):
    """Return None if the link works, else the reason it failed."""
    request = urllib.request.Request(
        url, method=method, headers={"User-Agent": "linkcheck/0.1"}
    )
    try:
        with urllib.request.urlopen(request, timeout=10):
            return None
    except urllib.error.HTTPError as error:
        if method == "HEAD":  # some servers reject HEAD, so retry with GET
            return check(url, "GET")
        return f"HTTP {error.code}"
    except Exception as error:
        return str(error)


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else "."
    if not Path(folder).is_dir():
        sys.exit(f"Not a folder: {folder}")

    results = {}  # check each URL only once
    broken = 0
    for path, number, url in find_links(folder):
        if url not in results:
            results[url] = check(url)
        if results[url]:
            broken += 1
            print(f"{path}:{number}: {url} -> {results[url]}")

    print(f"Checked {len(results)} unique links, {broken} broken.")
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()