#!/usr/bin/env python3
"""skilldiff - compare two agent/skill plugin directories, suppressing churn.

Suppresses "updated" differences (model names, reasoning-effort levels, dates,
versions, absolute paths, runtime/toolkit names) and reports essential
differences: files missing on either side and paragraph-level content changes.

Usage:
  python3 -I skilldiff.py <dirA> <dirB> [--include PATTERN ...] [--exclude PATTERN ...] [--max N] [--json]

  dirA, dirB   directories with .md files (flat agents/ or nested skills/<name>/SKILL.md);
               files are matched by relative path; nested dirs are walked recursively
  --include    compare only matching relative paths; repeat for several (default: all)
  --exclude    omit matching relative paths; repeat for several
  --max N      max differing paragraphs shown per file (default 3)
  --json       machine-readable output

Exit codes: 0 = no essential differences, 1 = differences found, 2 = usage error.
Run with an isolated interpreter: python3 -I.
"""

import argparse
import difflib
import fnmatch
import json
import re
import sys
from pathlib import Path

# --- normalization: churn we do NOT want to see as a difference ---

NORMALIZATIONS = [
    # model identifiers (any provider tier naming)
    (re.compile(r"gpt-\d+(?:\.\d+)?[-\w]*", re.I), "<MODEL>"),
    (re.compile(r"glm-\d+(?:\.\d+)?[-\w]*", re.I), "<MODEL>"),
    (re.compile(r"claude-[-\w.\d]+", re.I), "<MODEL>"),
    (re.compile(r"o\d(?:[-.\d\w]*)?(?=\s|$|,|\))"), "<MODEL>"),
    # reasoning effort / posture tiers
    (re.compile(r"\bmodel_reasoning_effort\s*=\s*\"?\w+\"?"), "<EFFORT>"),
    (re.compile(r"\breasoningEffort:\s*'?\w+'?"), "<EFFORT>"),
    (re.compile(r"\bmodel:\s*(thorough|low|medium|high|xhigh|max)\b"), "model: <EFFORT>"),
    (re.compile(r"\b(frontier|standard|fast)-?lane\b", re.I), "<LANE>"),
    # versions and dates
    (re.compile(r"\bv?\d+\.\d+\.\d+\b"), "<VERSION>"),
    (re.compile(r"\b20\d{2}[-/.]\d{2}[-/.]\d{2}\b"), "<DATE>"),
    # absolute paths and home paths
    (re.compile(r"/Users/[\w.\-/@]+"), "<PATH>"),
    (re.compile(r"~/?[\w.\-]*(?:/[\w.\-]+)+"), "<PATH>"),
    # runtime/toolkit names that legitimately differ between ports
    (re.compile(r"\bomx\b", re.I), "<RUNTIME>"),
    (re.compile(r"\bcodex\b", re.I), "<RUNTIME>"),
    (re.compile(r"\bzcode\b", re.I), "<RUNTIME>"),
    (re.compile(r"\.omx(?:/|\\)?[\w/\-]*"), "<ARTIFACTS>"),
    (re.compile(r"\.zcode(?:/|\\)?[\w/\-]*"), "<ARTIFACTS>"),
    (re.compile(r"\.codex(?:/|\\)?[\w/\-]*"), "<ARTIFACTS>"),
    (re.compile(r"\bsparkshell\b", re.I), "<TOOL>"),
    (re.compile(r"\blsp_diagnostics\b"), "<TOOL>"),
]


def normalize(text: str) -> str:
    for pattern, repl in NORMALIZATIONS:
        text = pattern.sub(repl, text)
    return text


def paragraphs(text: str):
    """Split into non-empty normalized paragraphs for comparison."""
    norm = normalize(text)
    return [p.strip() for p in re.split(r"\n\s*\n", norm) if p.strip()]


def collect_md_files(root: Path):
    return sorted(p for p in root.rglob("*.md") if p.is_file())


def rel_key(path: Path, root: Path) -> str:
    rel = path.relative_to(root).as_posix()
    # skills/<name>/SKILL.md -> skills/<name> so both sides match by skill name
    parts = rel.split("/")
    if len(parts) == 3 and parts[2].lower() == "skill.md":
        return f"{parts[0]}/{parts[1]}"
    if rel.lower() == "skill.md":  # flat skills dir
        return f"skills/{path.parent.name}"
    return rel


def compare(a_file: Path, b_file: Path, max_shown: int):
    a_paras = paragraphs(a_file.read_text(encoding="utf-8", errors="replace"))
    b_paras = paragraphs(b_file.read_text(encoding="utf-8", errors="replace"))
    sm = difflib.SequenceMatcher(a=a_paras, b=b_paras, autojunk=False)
    diffs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        a_side = a_paras[i1:i2]
        b_side = b_paras[j1:j2]
        diffs.append({"op": tag, "a": a_side, "b": b_side})
    return diffs, len(a_paras), len(b_paras)


def matches_path(pattern: str, key: str, a_file, a_root: Path, b_file, b_root: Path) -> bool:
    candidates = {key}
    if a_file is not None:
        candidates.add(a_file.relative_to(a_root).as_posix())
    if b_file is not None:
        candidates.add(b_file.relative_to(b_root).as_posix())
    return any(fnmatch.fnmatchcase(candidate, pattern) for candidate in candidates)


def main() -> int:
    ap = argparse.ArgumentParser(description="Compare two md plugin dirs, suppress churn")
    ap.add_argument("dir_a")
    ap.add_argument("dir_b")
    ap.add_argument("--include", action="append", default=[], metavar="PATTERN")
    ap.add_argument("--exclude", action="append", default=[], metavar="PATTERN")
    ap.add_argument("--max", type=int, default=3, dest="max_shown")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    a_root, b_root = Path(args.dir_a), Path(args.dir_b)
    if not a_root.is_dir() or not b_root.is_dir():
        print(f"usage error: both arguments must be directories ({a_root}, {b_root})", file=sys.stderr)
        return 2

    a_files = {rel_key(p, a_root): p for p in collect_md_files(a_root)}
    b_files = {rel_key(p, b_root): p for p in collect_md_files(b_root)}

    all_keys = sorted(set(a_files) | set(b_files))
    selected = set(all_keys)
    if args.include:
        selected = set()
        for pattern in args.include:
            matches = {
                key for key in all_keys
                if matches_path(pattern, key, a_files.get(key), a_root, b_files.get(key), b_root)
            }
            if not matches:
                print(f"usage error: --include pattern did not match any Markdown path: {pattern}", file=sys.stderr)
                return 2
            selected.update(matches)
    for pattern in args.exclude:
        selected = {
            key for key in selected
            if not matches_path(pattern, key, a_files.get(key), a_root, b_files.get(key), b_root)
        }
    if not selected and all_keys and (args.include or args.exclude):
        print("usage error: path filters selected no Markdown files", file=sys.stderr)
        return 2

    report = {"selected": sorted(selected), "matched": [], "only_a": [], "only_b": [], "essential_diffs": {}}
    essential_count = 0

    for key in sorted(selected):
        if key not in b_files:
            report["only_a"].append(key)
            essential_count += 1
        elif key not in a_files:
            report["only_b"].append(key)
            essential_count += 1
        else:
            diffs, na, nb = compare(a_files[key], b_files[key], args.max_shown)
            report["matched"].append(key)
            if diffs:
                essential_count += 1
                shown = []
                for d in diffs[: args.max_shown]:
                    entry = {"op": d["op"]}
                    if d["a"]:
                        entry["a_excerpt"] = [p[:300] for p in d["a"][:2]]
                    if d["b"]:
                        entry["b_excerpt"] = [p[:300] for p in d["b"][:2]]
                    shown.append(entry)
                report["essential_diffs"][key] = {
                    "paragraphs_a": na,
                    "paragraphs_b": nb,
                    "diff_blocks": len(diffs),
                    "shown": shown,
                }

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"A = {a_root}\nB = {b_root}")
        print(f"selected files: {len(report['selected'])}")
        print(f"matched files: {len(report['matched'])}")
        if report["only_a"]:
            print(f"only in A ({len(report['only_a'])}): {', '.join(report['only_a'])}")
        if report["only_b"]:
            print(f"only in B ({len(report['only_b'])}): {', '.join(report['only_b'])}")
        if report["essential_diffs"]:
            print(f"\nessential differences ({len(report['essential_diffs'])} files):")
            for key, info in report["essential_diffs"].items():
                print(f"\n--- {key}  (paragraphs {info['paragraphs_a']} vs {info['paragraphs_b']}, "
                      f"{info['diff_blocks']} diff blocks)")
                for d in info["shown"]:
                    side = "A" if d.get("a_excerpt") else "B"
                    excerpt = d.get("a_excerpt") or d.get("b_excerpt") or []
                    for p in excerpt:
                        p_short = p.replace("\n", " ")[:220]
                        print(f"  [{d['op']}|{side}] {p_short}")
        else:
            print("\nno essential differences (after churn normalization)")
        print(f"\nessential-difference files total: {essential_count}")

    return 1 if essential_count else 0


if __name__ == "__main__":
    sys.exit(main())
