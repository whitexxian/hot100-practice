"""Fetch licensed public question text into the app's offline content file.

This does not claim access to LeetCode's private judge or hidden test cases.
Use only with permission to store this content. No credentials are required.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from official_content import CONTENT_PATH, SLUGS, load_content
from problems import PROBLEMS

URL = "https://leetcode.cn/graphql/"
QUERY = "query questionData($titleSlug: String!) { question(titleSlug: $titleSlug) { content translatedContent exampleTestcases titleSlug codeSnippets { langSlug code } } }"


def fetch_question(slug: str, timeout: int = 15) -> tuple[str, str, str]:
    """Return official HTML and displayed example input, if publicly exposed."""
    if slug not in SLUGS:
        raise ValueError(f"未知题目：{slug}")
    body = json.dumps({"query": QUERY, "variables": {"titleSlug": slug}, "operationName": "questionData"}).encode("utf-8")
    request = Request(URL, data=body, headers={
        "Content-Type": "application/json", "Accept": "application/json",
        "Origin": "https://leetcode.cn", "Referer": f"https://leetcode.cn/problems/{slug}/",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
    })
    with urlopen(request, timeout=timeout) as response:
        payload = json.load(response)
    question = payload.get("data", {}).get("question") or {}
    content = question.get("translatedContent") or question.get("content")
    if not isinstance(content, str) or not content.strip():
        raise ValueError(f"接口没有返回 {slug} 的题干。")
    examples = question.get("exampleTestcases") or ""
    snippets = question.get("codeSnippets") or []
    template = next((item["code"] for item in snippets
                     if item.get("langSlug") == "python3" and isinstance(item.get("code"), str)), "")
    return content, examples if isinstance(examples, str) else "", template


def sync(slugs: list[str], path: Path = CONTENT_PATH, force: bool = False,
         templates_only: bool = False) -> tuple[int, list[str]]:
    # Preserve user-provided cases, manual edits, and previously cached content.
    existing = load_content(path)
    data = {slug: {"html": question.html, "examples": question.examples,
                   "template": question.template,
                   "cases": [{"args": list(case.args), "expected": case.expected, "note": case.note} for case in question.cases]}
            for slug, question in existing.items()}
    count, failures = 0, []
    for slug in slugs:
        if slug in data and not force and (not templates_only or data[slug].get("template")):
            continue
        try:
            html, examples, template = fetch_question(slug)
        except (HTTPError, URLError, OSError, ValueError, TimeoutError, json.JSONDecodeError) as error:
            failures.append(f"{slug}: {type(error).__name__}: {error}")
            continue
        previous = data.get(slug, {})
        data[slug] = {"html": previous.get("html", html) if templates_only else html,
                      "examples": previous.get("examples", examples) if templates_only else examples,
                      "cases": previous.get("cases", []),
                      "template": template or previous.get("template", "")}
        temporary = path.with_suffix(path.suffix + ".tmp")
        temporary.write_text(json.dumps({"problems": data}, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(path)
        count += 1
        print(f"[{count}] 已保存 {slug}", flush=True)
    return count, failures


def main() -> None:
    parser = argparse.ArgumentParser(description="Sync authorized public statements for offline practice")
    parser.add_argument("--slug", choices=sorted(SLUGS), help="Only fetch one problem")
    parser.add_argument("--force", action="store_true", help="Replace cached HTML while keeping imported cases")
    parser.add_argument("--templates-only", action="store_true", help="Update starter templates without replacing cached HTML")
    args = parser.parse_args()
    targets = [args.slug] if args.slug else [problem.slug for problem in PROBLEMS]
    count, failures = sync(targets, force=args.force, templates_only=args.templates_only)
    print(f"本次新增题干 {count} 道；失败 {len(failures)} 道。")
    for message in failures:
        print(message)


if __name__ == "__main__":
    main()



