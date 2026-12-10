"""Offline integration tests using only synthetic temporary Git repositories."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from keep_rate import measure, git

SCRIPT = Path(__file__).with_name("keep_rate.py")


class KeepRateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        git(self.repo, "init", "-q")
        self.base = self.snapshot({"fixture.txt": b"original\n"})

    def snapshot(self, files, parent=None):
        for path in self.repo.iterdir():
            if path.name != ".git":
                path.unlink()
        for name, data in files.items():
            (self.repo / name).write_bytes(data)
        git(self.repo, "add", "-A")
        tree = git(self.repo, "write-tree").strip().decode()
        args = ["git", "-C", str(self.repo), "commit-tree", tree]
        if parent:
            args += ["-p", parent]
        env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
                   GIT_CONFIG_NOSYSTEM="1", GIT_AUTHOR_NAME="Fixture",
                   GIT_AUTHOR_EMAIL="fixture@example.invalid",
                   GIT_COMMITTER_NAME="Fixture",
                   GIT_COMMITTER_EMAIL="fixture@example.invalid",
                   GIT_AUTHOR_DATE="2026-01-01T12:00:00Z",
                   GIT_COMMITTER_DATE="2026-01-01T12:00:00Z")
        return subprocess.check_output(args, input=b"snapshot\n", env=env).strip().decode()

    def check(self, first, at, added, kept, base=None):
        expected = {"added": added, "kept": kept,
                    "ratio": kept / added if added else None}
        self.assertEqual(measure(self.repo, base or self.base, first, at), expected)

    def cli(self, first, at, *extra):
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--repo", str(self.repo),
             "--base", self.base, "--first-done", first, "--at", at, *extra],
            capture_output=True, text=True,
        )

    def test_ten_added_four_rewritten(self):
        lines = [f"line-{i}\n".encode() for i in range(10)]
        first = self.snapshot({"fixture.txt": b"original\n" + b"".join(lines)}, self.base)
        at = self.snapshot({"fixture.txt": b"original\n" + b"".join(lines[:6])
                            + b"replacement-A\nreplacement-B\nreplacement-C\nreplacement-D\n"}, first)
        self.check(first, at, 10, 6)
        run = self.cli(first, at, "--json")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertEqual(json.loads(run.stdout), {"added": 10, "kept": 6, "ratio": 0.6})
        self.assertIn("Kept 6 of 10", self.cli(first, at).stdout)

    def test_original_counterexample_and_squash(self):
        middle = self.snapshot({"fixture.txt": b"temporary\n"}, self.base)
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, middle)
        at = self.snapshot({"fixture.txt": b"original\nnew\nmaintenance\n"}, first)
        # Reproduce the withdrawn estimator on the same history.
        attributed = git(self.repo, "blame", "--line-porcelain", at, "--", "fixture.txt")
        headers = [line for line in attributed.split(b"\n")
                   if line.startswith(first.encode() + b" ")]
        self.assertEqual(len(headers), 2)
        self.check(first, at, 1, 1)
        squashed = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        retained = self.snapshot({"fixture.txt": b"original\nnew\nmaintenance\n"}, squashed)
        self.check(squashed, retained, 1, 1)
        rewritten = self.snapshot({"fixture.txt": b"original\nreplacement\nmaintenance\n"}, at)
        self.check(first, rewritten, 1, 0)

    def test_deleted_file(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        at = self.snapshot({}, first)
        self.check(first, at, 1, 0)

    def test_rename_after_first_done(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        at = self.snapshot({"renamed.txt": b"original\nnew\n"}, first)
        self.check(first, at, 1, 1)

    def test_rename_during_first_version_counts_destination(self):
        first = self.snapshot({"renamed.txt": b"original\nnew\n"}, self.base)
        at = self.snapshot({"renamed.txt": b"original\nnew\n"}, first)
        self.check(first, at, 2, 2)

    def test_whitespace_is_change(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        at = self.snapshot({"fixture.txt": b"original\n  new\n"}, first)
        self.check(first, at, 1, 0)

    def test_binary_skipped(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n",
                               "binary.dat": b"a\0b\n"}, self.base)
        at = self.snapshot({"fixture.txt": b"original\nnew\n",
                            "binary.dat": b"a\0c\n"}, first)
        self.check(first, at, 1, 1)

    def test_zero_cohort(self):
        first = self.snapshot({"fixture.txt": b"original\n"}, self.base)
        at = self.snapshot({"fixture.txt": b"original\nmaintenance\n"}, first)
        self.check(first, at, 0, 0)
        self.assertIsNone(json.loads(self.cli(first, at, "--json").stdout)["ratio"])
        self.assertIn("ratio undefined", self.cli(first, at).stdout)

    def test_literal_path_and_no_final_newline(self):
        name = "odd [name] - data.txt"
        first = self.snapshot({"fixture.txt": b"original\n", name: b"one\ntwo"}, self.base)
        at = self.snapshot({"fixture.txt": b"original\n", name: b"one\nchanged"}, first)
        self.check(first, at, 2, 1)

    def test_same_commit(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        self.check(first, first, 1, 1)

    def test_invalid_history(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        other = self.snapshot({"fixture.txt": b"unrelated\n"}, self.base)
        run = self.cli(first, other, "--json")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, "")
        self.assertIn("ancestry", run.stderr)

    def test_deleted_then_recreated(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        deleted = self.snapshot({}, first)
        at = self.snapshot({"fixture.txt": b"original\nnew\n"}, deleted)
        self.check(first, at, 1, 0)

    def test_checkout_attributes_do_not_change_cohort(self):
        base = self.snapshot({"fixture.txt": b"original\n", ".gitattributes": b""})
        first = self.snapshot({"fixture.txt": b"original\nnew\n",
                               ".gitattributes": b""}, base)
        at = self.snapshot({"fixture.txt": b"original\nnew\n",
                            ".gitattributes": b""}, first)
        (self.repo / ".gitattributes").write_bytes(b"fixture.txt -diff\n")
        self.check(first, at, 1, 1, base=base)

    def test_multiple_hunks_and_files(self):
        base = self.snapshot({"fixture.txt": b"a\nb\nc\nd\ne\n"})
        first = self.snapshot({"fixture.txt": b"a\nnew1\nb\nc\nd\nnew2\ne\n",
                               "second.txt": b"new3\n"}, base)
        at = self.snapshot({"fixture.txt": b"a\nnew1\nb\nc\nd\nchanged\ne\n",
                            "second.txt": b"new3\n"}, first)
        self.check(first, at, 3, 2, base=base)

    def test_copy_does_not_double_count(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        at = self.snapshot({"fixture.txt": b"original\nnew\n",
                            "copy.txt": b"original\nnew\n"}, first)
        self.check(first, at, 1, 1)

    def test_line_positions_survive_insertions_and_deletions(self):
        first = self.snapshot({"fixture.txt": b"original\nnew-A\nnew-B\n"}, self.base)
        at = self.snapshot({"fixture.txt": b"preface-1\npreface-2\nnew-A\nnew-B\n"}, first)
        self.check(first, at, 2, 2)

    def test_shallow_repository_rejected(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        git(self.repo, "update-ref", "refs/heads/shallow-fixture", first)
        with tempfile.TemporaryDirectory() as tmp:
            shallow = Path(tmp) / "shallow"
            # A file URI forces a real shallow clone even from a local fixture.
            git(self.repo, "clone", "--quiet", "--depth", "1", "--branch",
                "shallow-fixture", self.repo.as_uri(), str(shallow))
            self.assertEqual(git(shallow, "rev-parse", "--is-shallow-repository").strip(),
                             b"true")
            self.assertEqual(git(shallow, "rev-parse", "HEAD").strip(), first.encode())
            # All refs resolve even in the shallow clone: only the guard should reject it.
            run = subprocess.run(
                [sys.executable, str(SCRIPT), "--repo", str(shallow),
                 "--base", "HEAD", "--first-done", "HEAD", "--at", "HEAD", "--json"],
                capture_output=True, text=True,
            )
            self.assertEqual(run.returncode, 1, run.stderr)
            self.assertEqual(run.stdout, "")
            self.assertIn("complete (non-shallow) repository is required", run.stderr)

    def test_invalid_ref(self):
        run = self.cli("not-a-real-ref", self.base, "--json")
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(run.stdout, "")

    def test_subdirectory_repo_path(self):
        first = self.snapshot({"fixture.txt": b"original\nnew\n"}, self.base)
        at = self.snapshot({"fixture.txt": b"original\nnew\n"}, first)
        subdir = self.repo / "subdir"
        subdir.mkdir()
        self.assertEqual(measure(subdir, self.base, first, at),
                         {"added": 1, "kept": 1, "ratio": 1.0})


if __name__ == "__main__":
    unittest.main()
