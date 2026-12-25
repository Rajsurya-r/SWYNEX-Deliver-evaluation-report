"""Repository hygiene tests: secret scan and LF line-ending enforcement."""

import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SECRET_PATTERNS = [
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{30,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]

# Original unmodified supplied CSVs keep their original bytes; check all authored text files.
AUTHORED_ROOT_SKIP = {
    "practice-data.csv",
    "mock-input.json",
    "data-dictionary.csv",
    "validation-template.csv",
}
TEXT_SUFFIXES = {".py", ".md", ".txt", ".csv", ".json", ".yml", ".yaml"}


def _iter_authored_files():
    for path in PROJECT_ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel = path.relative_to(PROJECT_ROOT)
        parts = set(rel.parts)
        if parts & {".git", "__pycache__", ".pytest_cache", "scratch", "_tmp_video"}:
            continue
        if len(rel.parts) == 1 and rel.name in AUTHORED_ROOT_SKIP:
            continue
        if rel.parts[0] == "inputs" and rel.name in AUTHORED_ROOT_SKIP:
            continue
        if path.suffix.lower() in TEXT_SUFFIXES or rel.name in {"LICENSE", ".gitignore", ".gitattributes"}:
            yield path


def test_no_secret_patterns_in_authored_files():
    for path in _iter_authored_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        for pat in SECRET_PATTERNS:
            assert not pat.search(text), f"Potential secret pattern {pat.pattern} in {path}"


def test_authored_text_files_use_lf_line_endings():
    for path in _iter_authored_files():
        raw = path.read_bytes()
        assert b"\r\n" not in raw, f"CRLF detected in {path}"
