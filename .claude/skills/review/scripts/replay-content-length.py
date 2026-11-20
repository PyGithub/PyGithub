"""
Compare the Content-Length header of each response in the given replay data files with the byte length of the
stored response body.

Responses without Content-Length (chunked) or with Content-Encoding (Content-Length is the compressed size) are
skipped, as they give no signal. See ARCHITECTURE.md "Replay Data" for how bodies are stored.

Usage (from the repository root): python replay-content-length.py tests/ReplayData/<Class>.<test>.txt …
"""

from __future__ import annotations

import ast
import base64
import sys


def check(path: str) -> None:
    lines = open(path, encoding="utf-8").read().split("\n")
    for i, line in enumerate(lines):
        if line not in ("http", "https") or i + 9 >= len(lines):
            continue
        try:
            headers = {k.lower(): v for k, v in ast.literal_eval(lines[i + 8])}
        except (ValueError, SyntaxError):
            continue
        if "content-length" not in headers or "content-encoding" in headers:
            continue
        body = lines[i + 9 : lines.index("", i + 9)]  # binary bodies: several base64 lines
        raw = b"".join(map(base64.b64decode, body)) if len(body) > 1 else "".join(body).encode("utf-8")
        declared, actual = int(headers["content-length"]), len(raw)
        status = "ok" if declared == actual else f"MISMATCH ({actual - declared:+d} bytes)"
        print(f"{lines[i + 1]} {lines[i + 4]}: declared {declared}, actual {actual}, {status}")


for path in sys.argv[1:]:
    print(f"== {path}")
    check(path)
