"""Measure the survival of the exact BASE..FIRST_DONE added-line cohort.

Use a zero-context snapshot diff (Myers, no indent heuristic or renames), then reverse
blame from FIRST_DONE to AT. No -w, -M or -C blame options: whitespace edits
count as changes and copies are not credited as surviving lines. Git's normal
whole-file rename tracking applies during reverse blame (a pure rename was
verified on Git 2.43). A rename in BASE..FIRST_DONE counts the destination
as added because the cohort diff disables renames. Deleted lines are lost,
even if subsequently recreated. Binary diffs (per Git) and non-regular files
are excluded. A zero denominator has no ratio (JSON null).

Supply commits from the same history; the tool measures the supplied interval,
not elapsed time. Use a complete local repository, Git with --attr-source
(tested on 2.43), and no local attribute overrides. Attributes are read from
FIRST_DONE rather than the checkout. Use comparable Git versions and linear
retention histories: blame is Git's heuristic, not a byte-identity proof.
This is a measurement helper for metric 2, not a benchmark result.
"""

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys


def git(repo, *args, attr_source=None):
    # Avoid environment-specific repository, revision and config overrides.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
               GIT_CONFIG_NOSYSTEM="1", GIT_NO_REPLACE_OBJECTS="1",
               GIT_NO_LAZY_FETCH="1", GIT_ATTR_NOSYSTEM="1", LC_ALL="C")
    options = ["--attr-source=" + attr_source] if attr_source else []
    return subprocess.check_output(
        ["git", "--literal-pathspecs", *options, "-C", str(repo),
         "-c", "blame.ignoreRevsFile=", "-c", "core.quotePath=true",
         "-c", "core.attributesFile=" + os.devnull, "-c", "diff.relative=false",
         *args],
        env=env, stderr=subprocess.PIPE,
    )


def resolve(repo, ref):
    return git(repo, "rev-parse", "--verify", "--end-of-options",
               ref + "^{commit}").strip().decode("ascii")


DIFF = ("diff", "--no-renames", "--no-ext-diff", "--no-textconv",
        "--no-color", "--diff-algorithm=myers", "--no-indent-heuristic")
HUNK = re.compile(rb"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")
BLAME = re.compile(rb"^([0-9a-f]{40}|[0-9a-f]{64}) \d+ (\d+)(?: \d+)?$")


def added_cohort(repo, base, first):
    """Yield (literal path, first-done line numbers) for regular text files."""
    stats = git(repo, *DIFF, "--numstat", "-z", base, first, "--",
                attr_source=first)
    for record in stats.split(b"\0"):
        if not record:
            continue
        additions, _, raw_path = record.split(b"\t", 2)
        if additions == b"-" or int(additions) == 0:
            continue
        path = os.fsdecode(raw_path)
        entry = git(repo, "ls-tree", "-z", first, "--", path)
        if not entry.startswith((b"100644 blob ", b"100755 blob ")):
            continue
        patch = git(repo, *DIFF, "--unified=0", "--inter-hunk-context=0",
                    base, first, "--", path, attr_source=first)
        lines = set()
        for line in patch.split(b"\n"):
            match = HUNK.match(line)
            if match:
                start = int(match[1])
                count = int(match[2]) if match[2] is not None else 1
                lines.update(range(start, start + count))
        if len(lines) != int(additions):
            raise ValueError(f"diff cohort does not match numstat for {path!r}")
        yield path, lines


def surviving_lines(repo, first, at, path, cohort):
    """Count cohort positions whose reverse-blame endpoint is AT."""
    if first == at:
        return len(cohort)
    output = git(repo, "blame", "--reverse", "--line-porcelain", "--no-textconv",
                 first + ".." + at, "--", path, attr_source=first)
    endpoints = {}
    for line in output.split(b"\n"):
        match = BLAME.fullmatch(line)
        if match:
            position = int(match[2])
            if position in endpoints:
                raise ValueError(f"duplicate blame position for {path!r}")
            endpoints[position] = match[1].decode("ascii")
    if not cohort <= endpoints.keys():
        raise ValueError(f"missing blame positions for {path!r}")
    return sum(endpoints[pos] == at for pos in cohort)


def measure(repo, base, first_done, at):
    """Return counts and ratio for an explicitly selected commit interval."""
    if git(repo, "rev-parse", "--is-shallow-repository").strip() == b"true":
        raise ValueError("a complete (non-shallow) repository is required")
    # Normalize a working-tree subdirectory so all paths are root-relative.
    if git(repo, "rev-parse", "--is-bare-repository").strip() == b"false":
        repo = Path(os.fsdecode(git(repo, "rev-parse", "--show-toplevel").rstrip(b"\n")))
    base, first, at = (resolve(repo, ref) for ref in (base, first_done, at))
    for earlier, later in ((base, first), (first, at)):
        try:
            git(repo, "merge-base", "--is-ancestor", earlier, later)
        except subprocess.CalledProcessError as exc:
            if exc.returncode == 1:
                raise ValueError("require BASE <= FIRST_DONE <= AT by ancestry") from exc
            raise
    added = kept = 0
    for path, cohort in added_cohort(repo, base, first):
        added += len(cohort)
        kept += surviving_lines(repo, first, at, path, cohort)
    return {"added": added, "kept": kept,
            "ratio": kept / added if added else None}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--first-done", required=True)
    parser.add_argument("--at", required=True)
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)
    try:
        result = measure(args.repo, args.base, args.first_done, args.at)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        detail = getattr(exc, "stderr", None)
        parser.exit(1, f"keep_rate: {exc}\n" +
                    (detail.decode("utf-8", errors="replace") if detail else ""))
    if args.json:
        print(json.dumps(result, sort_keys=True))
    elif result["ratio"] is None:
        print("No added cohort lines: kept 0 of 0; ratio undefined.")
    else:
        print(f"Kept {result['kept']} of {result['added']} added lines "
              f"(ratio {result['ratio']:.12g}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
