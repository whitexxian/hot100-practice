"""Cache illustrations referenced by locally saved authorized statements.

Run after sync_official.py to make supported HTTP(S) illustrations available offline.
"""
from __future__ import annotations

from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from official_content import CONTENT_PATH, load_content

MAX_IMAGE_BYTES = 5 * 1024 * 1024
EXTENSIONS = {"image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif", "image/webp": ".webp", "image/svg+xml": ".svg"}


class Images(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.sources: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "img":
            for name, value in attrs:
                if name == "src" and value is not None:
                    self.sources.append(value)


def cache_images(html: str, slug: str, folder: Path) -> tuple[str, int, list[str]]:
    parser = Images()
    parser.feed(html)
    failures: list[str] = []
    cached = 0
    for source in dict.fromkeys(parser.sources):
        url = source if not source.startswith("//") else "https:" + source
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            continue
        try:
            request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urlopen(request, timeout=12) as response:
                mime = response.headers.get_content_type()
                if mime not in EXTENSIONS:
                    raise ValueError(f"Unsupported image type: {mime}")
                body = response.read(MAX_IMAGE_BYTES + 1)
                if len(body) > MAX_IMAGE_BYTES:
                    raise ValueError("Image too large")
            name = sha256(url.encode("utf-8")).hexdigest()[:20] + EXTENSIONS[mime]
            destination = folder / slug / name
            destination.parent.mkdir(parents=True, exist_ok=True)
            if not destination.exists():
                destination.write_bytes(body)
            relative = (Path("official_assets") / slug / name).as_posix()
            # The source in HTML may have escaped ampersands, unlike HTMLParser.
            html = html.replace(escape(source, quote=True), relative).replace(source, relative)
            cached += 1
        except (HTTPError, URLError, TimeoutError, OSError, ValueError) as error:
            failures.append(f"{slug}: {url}: {error}")
    return html, cached, failures


def sync_assets(path: Path = CONTENT_PATH) -> tuple[int, list[str]]:
    original = load_content(path)
    data = {slug: {"html": question.html, "examples": question.examples,
                   "template": question.template,
                   "cases": [{"args": list(case.args), "expected": case.expected, "note": case.note} for case in question.cases]}
            for slug, question in original.items()}
    count, failures = 0, []
    for slug, question in original.items():
        updated, success, errors = cache_images(question.html, slug, path.parent / "official_assets")
        failures.extend(errors)
        count += success
        if success:
            data[slug]["html"] = updated
            temporary = path.with_suffix(path.suffix + ".tmp")
            temporary.write_text(json.dumps({"problems": data}, ensure_ascii=False, indent=2), encoding="utf-8")
            temporary.replace(path)
            print(f"{slug}: 缓存 {success} 张图片", flush=True)
    return count, failures


if __name__ == "__main__":
    total, errors = sync_assets()
    print(f"已缓存 {total} 张；失败 {len(errors)} 张。")
    for error in errors:
        print(error)

