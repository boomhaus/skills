#!/usr/bin/env python3
"""Pack the Markdown files under one or more docs folders into reading batches.

Usage:
    batch_docs.py [ROOT ...] [--budget TOKENS]

    ROOT      docs folder(s), relative to the current directory (default: docs)
    --budget  estimated tokens of docs per batch (default: 40000)

Prints one JSON object to stdout:
    {"roots", "budget_tokens", "total_files", "total_tokens_est",
     "batches": [{"id", "tokens_est", "oversized", "files": [...]}],
     "skipped": [{"path", "reason"}]}

Exit codes: 0 ok (also when no files are found), 2 a ROOT is not a directory.

Token counts are estimates (bytes / 3.5), not tokenizer output. They run high
for prose and about right for tables and code, which is the safe direction.

Packing rules:
  - Files in the same folder stay in the same batch when the folder fits.
  - A folder larger than the budget is split in filename order.
  - A single file larger than the budget gets a batch of its own, marked
    "oversized": true.
"""

import argparse
import json
import math
import os
import sys

BYTES_PER_TOKEN = 3.5
SKIP_DIRS = {"node_modules", "vendor", "dist", "build", "out"}


def estimate_tokens(size_bytes):
    return math.ceil(size_bytes / BYTES_PER_TOKEN)


def collect(root):
    """Return ({folder: [(path, tokens)]}, skipped) for one root. Symlinks are not followed."""
    folders, skipped = {}, []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith(".") and d not in SKIP_DIRS)
        for name in sorted(filenames):
            if not name.lower().endswith(".md"):
                continue
            path = os.path.normpath(os.path.join(dirpath, name))
            if os.path.islink(path):
                skipped.append({"path": path, "reason": "symlink"})
                continue
            try:
                size = os.path.getsize(path)
            except OSError as exc:
                skipped.append({"path": path, "reason": f"unreadable: {exc.strerror}"})
                continue
            if size == 0:
                skipped.append({"path": path, "reason": "empty"})
                continue
            folders.setdefault(os.path.normpath(dirpath), []).append((path, estimate_tokens(size)))
    return folders, skipped


def pack(folders, budget):
    """First-fit packing of whole folders; see the module docstring for the rules."""
    batches = []  # each: {"tokens": int, "files": [str], "oversized": bool}

    def place(files, tokens):
        for batch in batches:
            if not batch["oversized"] and batch["tokens"] + tokens <= budget:
                batch["files"].extend(files)
                batch["tokens"] += tokens
                return
        batches.append({"tokens": tokens, "files": list(files), "oversized": False})

    for folder in sorted(folders):
        normal = []
        for path, tokens in folders[folder]:
            if tokens > budget:
                batches.append({"tokens": tokens, "files": [path], "oversized": True})
            else:
                normal.append((path, tokens))
        if not normal:
            continue
        total = sum(t for _, t in normal)
        if total <= budget:
            place([p for p, _ in normal], total)
            continue
        # Folder too big for one batch: cut it into consecutive chunks.
        chunk, chunk_tokens = [], 0
        for path, tokens in normal:
            if chunk and chunk_tokens + tokens > budget:
                place(chunk, chunk_tokens)
                chunk, chunk_tokens = [], 0
            chunk.append(path)
            chunk_tokens += tokens
        place(chunk, chunk_tokens)
    return batches


def main():
    parser = argparse.ArgumentParser(description="Pack Markdown docs into reading batches.")
    parser.add_argument("roots", nargs="*", default=["docs"], help="docs folder(s) (default: docs)")
    parser.add_argument("--budget", type=int, default=40000, help="estimated tokens per batch (default: 40000)")
    args = parser.parse_args()
    if args.budget <= 0:
        parser.error("--budget must be positive")

    folders, skipped = {}, []
    for root in args.roots:
        if not os.path.isdir(root):
            print(f"error: not a directory: {root}", file=sys.stderr)
            return 2
        found, skip = collect(root)
        for folder, files in found.items():
            known = {p for p, _ in folders.get(folder, [])}
            folders.setdefault(folder, []).extend(f for f in files if f[0] not in known)
        skipped.extend(s for s in skip if s not in skipped)

    batches = pack(folders, args.budget)
    result = {
        "roots": args.roots,
        "budget_tokens": args.budget,
        "total_files": sum(len(b["files"]) for b in batches),
        "total_tokens_est": sum(b["tokens"] for b in batches),
        "batches": [
            {"id": i, "tokens_est": b["tokens"], "oversized": b["oversized"], "files": b["files"]}
            for i, b in enumerate(batches, start=1)
        ],
        "skipped": skipped,
    }
    json.dump(result, sys.stdout, indent=1)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
