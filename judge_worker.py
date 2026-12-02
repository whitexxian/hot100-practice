"""Subprocess entry point for judging from a frozen GUI executable."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import traceback
from pathlib import Path


def run_worker(request_path: str, response_path: str) -> None:
    request = json.loads(Path(request_path).read_text(encoding="utf-8"))
    stdout, stderr = io.StringIO(), io.StringIO()
    original_stdin = sys.stdin
    exit_code = 0
    try:
        sys.stdin = io.StringIO(request["stdin"])
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            try:
                exec(compile(request["source"], "<你的代码>", "exec"), {"__name__": "__main__"})
            except SystemExit as error:
                exit_code = error.code if isinstance(error.code, int) else (1 if error.code else 0)
                if error.code and not isinstance(error.code, int):
                    print(error.code, file=sys.stderr)
            except BaseException:
                exit_code = 1
                traceback.print_exc(limit=8)
    finally:
        sys.stdin = original_stdin
    Path(response_path).write_text(json.dumps({
        "stdout": stdout.getvalue(), "stderr": stderr.getvalue(), "return_code": exit_code,
    }, ensure_ascii=False), encoding="utf-8")
