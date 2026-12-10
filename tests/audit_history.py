"""Heuristic local history audit. Never print matched secret or contact values."""
import re
import subprocess
from collections import defaultdict
from pathlib import PurePosixPath

def git(*args):
    return subprocess.check_output(["git", *args])

patterns = {
    "email/contact reference": re.compile(rb"mailto:|[\w.+-]+@[\w.-]+\.[a-z]{2,}", re.I),
    "recognizable credential pattern": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|(?:ghp_|github_pat_|sk_live_|sk-proj-)[a-zA-Z0-9_-]{20,}|AKIA[A-Z0-9]{16}"),
    "personal-data form fields": re.compile(rb"""(?:type|name|id)=["'](?:tel|telefono|direccion|address|postal|codigopostal)""", re.I),
}
commits = git("rev-list", "HEAD").decode().splitlines()
seen = set()
findings = defaultdict(set)
count = 0
for commit in commits:
    for row in git("ls-tree", "-r", "-z", commit).split(b"\0"):
        if not row:
            continue
        meta, raw_path = row.split(b"\t", 1)
        mode, kind, sha = meta.split()
        path = raw_path.decode("utf-8", errors="replace")
        if kind != b"blob" or (sha, path) in seen:
            continue
        seen.add((sha, path))
        if PurePosixPath(path).suffix.lower() not in {".html",".css",".js",".txt",".md",".json",".yaml",".yml",".env",".xml",".svg",".py"}:
            continue
        if path.startswith(("tests/", ".github/")):
            continue
        data = git("cat-file", "blob", sha.decode())
        count += 1
        for category, pattern in patterns.items():
            if pattern.search(data):
                findings[category].add(path)
print(f"Historical commits: {len(commits)}; distinct text/path versions: {count}")
for category, paths in sorted(findings.items()):
    print(f"{category}: {len(paths)} affected paths")
    for path in sorted(paths):
        print(f"  {path}")
print("Heuristic only: no guarantee of absence; binary metadata and asset licensing excluded.")
