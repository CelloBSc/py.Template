#!/usr/bin/env python3
import json
import subprocess
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
INFO_FILE = ROOT / "info.json"

HEADER_RE = re.compile(
    r'("""\s*\n.*?"""|\'\'\'\s*\n.*?\'\'\')',
    re.DOTALL
)

def get_staged_py_files():
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
        capture_output=True,
        text=True
    )
    return [
        ROOT / f for f in result.stdout.splitlines()
        if f.endswith(".py")
    ]

def load_info():
    with open(INFO_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def build_header(info, filename):
    authors = ", ".join(info["Author(s)"])
    return f'''"""
   Project: {info["Project"]}
   Author(s): {authors}

   File: {filename}
   Version: {info["Version"]}
"""
'''

def update_file(path, info):
    text = path.read_text(encoding="utf-8")

    new_header = build_header(info, path.name)

    if HEADER_RE.match(text):
        text = HEADER_RE.sub(new_header, text, count=1)
    else:
        text = new_header + "\n" + text

    path.write_text(text, encoding="utf-8")

    subprocess.run(["git", "add", str(path)])

def main():
    if not INFO_FILE.exists():
        return

    info = load_info()
    for file in get_staged_py_files():
        update_file(file, info)

if __name__ == "__main__":
    main()
