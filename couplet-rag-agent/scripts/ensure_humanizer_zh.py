#!/usr/bin/env python3
"""Check whether the Humanizer-zh skill exists locally; if not, download it
into skills/humanizer-zh/ inside this repo (git clone first, ZIP fallback if git is unavailable).
"""

import io
import os
import shutil
import subprocess
import sys
import urllib.request
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_LOCAL_DIR = os.path.join(ROOT, "skills", "humanizer-zh")
REPO_URL = "https://github.com/op7418/Humanizer-zh.git"
ZIP_URL = "https://github.com/op7418/Humanizer-zh/archive/refs/heads/main.zip"

CANDIDATE_DIRS = [
    os.path.expanduser("~/.claude/skills/humanizer-zh"),
    os.path.expanduser("~/.claude/skills/Humanizer-zh"),
    os.path.expanduser("~/.gemini/skills/humanizer-zh"),
    os.path.expanduser("~/.codex/skills/humanizer-zh"),
    os.path.join(ROOT, ".claude", "skills", "humanizer-zh"),
    REPO_LOCAL_DIR,
]


def find_existing():
    for d in CANDIDATE_DIRS:
        skill_md = os.path.join(d, "SKILL.md")
        if os.path.isfile(skill_md):
            return skill_md
    return None


def clone_with_git():
    if shutil.which("git") is None:
        return False
    os.makedirs(os.path.dirname(REPO_LOCAL_DIR), exist_ok=True)
    res = subprocess.run(
        ["git", "clone", "--depth", "1", REPO_URL, REPO_LOCAL_DIR],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return res.returncode == 0 and os.path.isfile(os.path.join(REPO_LOCAL_DIR, "SKILL.md"))


def download_zip():
    os.makedirs(REPO_LOCAL_DIR, exist_ok=True)
    req = urllib.request.Request(ZIP_URL, headers={"User-Agent": "couplet-rag-agent/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for member in zf.infolist():
            parts = member.filename.split("/", 1)
            if len(parts) < 2 or not parts[1]:
                continue
            rel = parts[1]
            dest = os.path.join(REPO_LOCAL_DIR, rel)
            if member.is_dir():
                os.makedirs(dest, exist_ok=True)
            else:
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with zf.open(member) as src, open(dest, "wb") as dst:
                    shutil.copyfileobj(src, dst)
    return os.path.isfile(os.path.join(REPO_LOCAL_DIR, "SKILL.md"))


def main():
    existing = find_existing()
    if existing:
        print(f"FOUND: {existing}")
        return 0

    print(f"Humanizer-zh not found locally. Fetching into {REPO_LOCAL_DIR} ...")
    if clone_with_git():
        print(f"INSTALLED (git): {os.path.join(REPO_LOCAL_DIR, 'SKILL.md')}")
        return 0

    print("git unavailable or failed; falling back to GitHub ZIP download ...")
    try:
        if download_zip():
            print(f"INSTALLED (zip): {os.path.join(REPO_LOCAL_DIR, 'SKILL.md')}")
            return 0
    except Exception as exc:
        print(f"ERROR: failed to download Humanizer-zh ({exc}).", file=sys.stderr)
        return 1

    print(f"ERROR: downloaded archive missing SKILL.md: {REPO_LOCAL_DIR}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
