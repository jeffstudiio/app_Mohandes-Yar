#!/usr/bin/env python3
"""Compare working tree (modified/untracked files) against origin/main blobs.
Reports which files are byte-identical, different, or missing in origin/main."""
import subprocess, sys

def sh(*args):
    return subprocess.run(args, capture_output=True, text=True).stdout.strip()

def _classify(path, same, diff, missing, new):
    h = sh("git", "hash-object", path)
    if not h:
        missing.append(path); return
    oh = sh("git", "rev-parse", f"origin/main:{path}")
    if not oh:
        new.append(path)
    elif oh == h:
        same.append(path)
    else:
        diff.append(path)

st = sh("git", "status", "--porcelain")
lines = [l for l in st.splitlines() if l.strip()]
same, diff, missing, new = [], [], [], []
for l in lines:
    code, path = l[:2], l[3:].strip().strip('"')
    if path.endswith("/"):
        # directory untracked: list files inside
        out = subprocess.run(["git", "ls-files", "-o", "--exclude-standard", path],
                             capture_output=True, text=True).stdout.split()
        for p in out:
            _classify(p, same, diff, missing, new)
    else:
        _classify(path, same, diff, missing, new)

print(f"IDENTICAL to origin/main : {len(same)}")
print(f"DIFFERENT from origin    : {len(diff)}  {diff[:10]}")
print(f"NOT in origin/main (new) : {len(new)}  {new[:10]}")
print(f"MISSING locally          : {len(missing)}  {missing[:5]}")
sys.exit(0)
