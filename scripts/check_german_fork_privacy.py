"""Heuristic, redacted publication guard for committed fork changes only."""
import argparse
import re
import subprocess
import sys
from pathlib import PurePosixPath

BASE = "e3d13f40dadc60c6f717389b26ab9a6de9914919"
# Do not print paths, matched tokens or file contents in CI.
PATH_DIRS = {"logs", "uploads", "backups", ".ssh", ".odysseus-dev", "research_data", "test-results", "playwright-report"}
SENSITIVE_SUFFIXES = {".backup", ".bak", ".log", ".db", ".sqlite", ".sqlite3", ".pem", ".key", ".p12", ".pfx", ".eml", ".mbox", ".pst", ".ost"}
TOKEN_PATTERNS = (
    re.compile(rb"(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})"),
    re.compile(rb"(?:sk-[A-Za-z0-9_-]{20,}|nvapi-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,})"),
    re.compile(rb"(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    re.compile(rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----"),
    re.compile(rb"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{25,}"),
)


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL)


def forbidden_path(path):
    p = PurePosixPath(path.lower())
    name = p.name
    if name in {".env.example", "secrets.env.example"}:
        return False
    return (name == ".env" or name.startswith(".env.") or name == "secrets.env"
            or name.startswith("secrets.env.") or p.suffix in SENSITIVE_SUFFIXES
            or bool(set(p.parts[:-1]) & PATH_DIRS) or p.parts[0] == "data")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", default=BASE, help="reviewed upstream base commit")
    args = parser.parse_args()
    try:
        base = git("rev-parse", "--verify", "--end-of-options", args.base + "^{commit}").strip().decode("ascii")
        # Fail closed if a shallow checkout or unrelated base hides history.
        if subprocess.run(["git", "merge-base", "--is-ancestor", base, "HEAD"],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
            raise ValueError("unrelated or missing base")
        # Inspect the snapshot of each newly reachable commit, not just HEAD.
        commits = git("rev-list", base + "..HEAD").decode("ascii").splitlines()
        problems = 0
        checked = 0
        seen = set()
        for commit in commits:
            paths = git("diff", "--no-ext-diff", "--name-only", "-z", "--diff-filter=ACMRTUXB", base, commit).split(b"\0")
            for raw in paths:
                if not raw:
                    continue
                path = raw.decode("utf-8", "surrogateescape")
                if forbidden_path(path):
                    problems += 1
                    continue
                entry = git("--literal-pathspecs", "ls-tree", "-z", commit, "--", path)
                mode = entry.split(b" ", 1)[0]
                # Symlinks and submodules can introduce content outside this guard's scope.
                if mode not in {b"100644", b"100755"}:
                    problems += 1
                    continue
                blob = entry.split(b" ", 2)[2].split(b"\t", 1)[0]
                identity = (path, blob)
                if identity in seen:
                    continue
                seen.add(identity)
                checked += 1
                data = git("cat-file", "blob", blob.decode("ascii"))
                if b"\0" in data or any(pattern.search(data) for pattern in TOKEN_PATTERNS):
                    problems += 1
        if problems:
            print(f"Privacy guard: {problems} finding(s) require private review; no findings printed.")
            return 1
        print(f"Privacy guard: {len(commits)} commit(s), {checked} changed file version(s) checked; no configured patterns matched.")
        return 0
    except (subprocess.CalledProcessError, ValueError, UnicodeError, OSError):
        print("Privacy guard: could not validate the reviewed commit range; no findings printed.")
        return 2


if __name__ == "__main__":
    sys.exit(main())
