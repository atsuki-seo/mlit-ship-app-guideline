#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "citations" / "mlit-guideline.pdf"
GUIDELINE_SHA256 = "3a5e9e6964e7a2be33801e0a080dd1b33221ace9386d86850b602dfd755d76bf"


def pdf_sha256() -> str:
    return hashlib.sha256(PDF.read_bytes()).hexdigest()


def page_count() -> int:
    out = subprocess.check_output(["pdfinfo", str(PDF)], text=True)
    for line in out.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise RuntimeError("pdfinfo did not report Pages")


def page_text(pdf_page: int, layout: bool = True) -> str:
    cmd = ["pdftotext"]
    if layout:
        cmd.append("-layout")
    cmd.extend(["-f", str(pdf_page), "-l", str(pdf_page), str(PDF), "-"])
    return subprocess.check_output(cmd, text=True)


def normalize(text: str) -> str:
    return "".join(text.split())


def _longest_prefix_at(needle: str, hay: str, start: int) -> tuple[int, int]:
    best = 0
    best_at = -1
    lo, hi = 1, len(needle)
    while lo <= hi:
        mid = (lo + hi) // 2
        at = hay.find(needle[:mid], start)
        if at >= 0:
            best = mid
            best_at = at
            lo = mid + 1
        else:
            hi = mid - 1
    return best, best_at


def text_on_page(quote: str, page: str) -> bool:
    needle = normalize(quote)
    hay = normalize(page)
    if not needle:
        return False
    if needle in hay:
        return True
    i = 0
    j = 0
    while j < len(needle):
        length, at = _longest_prefix_at(needle[j:], hay, i)
        if length == 0:
            return False
        i = at + length
        j += length
    return True


def quote_on_pdf_page(quote: str, pdf_page: int) -> bool:
    return text_on_page(quote, page_text(pdf_page, True)) or text_on_page(
        quote, page_text(pdf_page, False)
    )


def all_pages() -> dict[int, str]:
    if pdf_sha256() != GUIDELINE_SHA256:
        raise SystemExit("bundled guideline PDF hash mismatch")
    return {n: page_text(n) for n in range(1, page_count() + 1)}
