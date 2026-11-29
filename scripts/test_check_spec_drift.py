#!/usr/bin/env python3
"""Unit tests for check-spec-drift.py: count, sum, same, UTF-16 files and source links."""

import importlib.util
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("spec_drift", HERE / "check-spec-drift.py")
sd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sd)

WEB = "https://github.com/Example/hwx"


def git(args, cwd):
    subprocess.run(["git"] + args, cwd=cwd, check=True, capture_output=True)


class SourceRepo(unittest.TestCase):
    """A local git repo named hwx stands in for a source repo."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name)
        self.src = base / "src" / "hwx"
        self.src.mkdir(parents=True)
        (self.src / "bom.csv").write_text("No.\tQuantity\n1\t8\tC1\n2\t3\tR1\n3\t1\tU1\n")
        (self.src / "bom16.csv").write_bytes("No.\tQuantity\n1\t4\tJ1\n".encode("utf-16"))
        (self.src / "docs").mkdir()
        (self.src / "docs" / "render.png").write_bytes(b"\x89PNG render")
        git(["init", "-q", "-b", "main"], self.src)
        git(["add", "."], self.src)
        git(["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-q", "-m", "x"], self.src)

        self.root = base / "doc"
        (self.root / "assets").mkdir(parents=True)
        (self.root / "assets" / "render.png").write_bytes(b"\x89PNG render")
        (self.root / "assets" / "old.png").write_bytes(b"\x89PNG older")
        self.old_root, sd.ROOT = sd.ROOT, self.root
        self.old_env = os.environ.get("SPEC_SRC_DIR")
        os.environ["SPEC_SRC_DIR"] = str(base / "src")
        self.sources = {"hwx": {"url": str(self.src), "ref": "main", "web": WEB}}
        self.fetched = {}

    def tearDown(self):
        sd.ROOT = self.old_root
        if self.old_env is None:
            os.environ.pop("SPEC_SRC_DIR", None)
        else:
            os.environ["SPEC_SRC_DIR"] = self.old_env
        self.tmp.cleanup()

    def claim(self, raw):
        fields = sd.parse_claim(raw, "t.md:1")
        sd.check_claim(fields, "t.md:1", self.sources, self.fetched, {})

    def links(self, text):
        return sd.check_links(text, "t.md", self.sources, self.fetched)


class CountSum(SourceRepo):
    def test_count_holds(self):
        self.claim(r'repo=hwx file=bom.csv match="^\d+\t" count=3')

    def test_count_drift_fails(self):
        with self.assertRaises(sd.Fail):
            self.claim(r'repo=hwx file=bom.csv match="^\d+\t" count=4')

    def test_sum_holds(self):
        self.claim(r'repo=hwx file=bom.csv match="^\d+\t(\d+)\t" sum=12')

    def test_sum_drift_fails(self):
        with self.assertRaises(sd.Fail):
            self.claim(r'repo=hwx file=bom.csv match="^\d+\t(\d+)\t" sum=13')

    def test_utf16_file_is_read(self):
        self.claim(r'repo=hwx file=bom16.csv match="^\d+\t(\d+)\t" sum=4')

    def test_count_without_match_is_broken(self):
        with self.assertRaises(sd.Broken):
            self.claim("repo=hwx file=bom.csv count=3")

    def test_sum_without_group_is_broken(self):
        with self.assertRaises(sd.Broken):
            self.claim(r'repo=hwx file=bom.csv match="^\d+\t" sum=3')

    def test_count_not_a_number_is_broken(self):
        with self.assertRaises(sd.Broken):
            self.claim(r'repo=hwx file=bom.csv match="^\d+\t" count=three')


class Same(SourceRepo):
    def test_same_holds(self):
        self.claim("repo=hwx file=docs/render.png same=assets/render.png")

    def test_stale_copy_fails(self):
        with self.assertRaises(sd.Fail):
            self.claim("repo=hwx file=docs/render.png same=assets/old.png")

    def test_missing_copy_fails(self):
        with self.assertRaises(sd.Fail):
            self.claim("repo=hwx file=docs/render.png same=assets/none.png")


class Links(SourceRepo):
    def test_existing_file_and_tree_resolve(self):
        text = (f"[bom]({WEB}/blob/main/bom.csv) [docs]({WEB}/tree/main/docs) "
                f"![r](https://raw.githubusercontent.com/Example/hwx/main/docs/render.png)")
        failures, checked = self.links(text)
        self.assertEqual(failures, [])
        self.assertEqual(checked, 3)

    def test_missing_file_fails(self):
        failures, checked = self.links(f"[gone]({WEB}/blob/main/base-carrier-v0.3/BOM.csv)")
        self.assertEqual(checked, 1)
        self.assertEqual(len(failures), 1)
        self.assertIn("base-carrier-v0.3/BOM.csv", failures[0][1])

    def test_other_repos_are_ignored(self):
        failures, checked = self.links("[x](https://github.com/Someone/else/blob/main/nope.md)")
        self.assertEqual((failures, checked), ([], 0))

    def test_repo_root_link_is_not_a_file_check(self):
        failures, checked = self.links(f"[repo]({WEB}) [readme]({WEB}#licence)")
        self.assertEqual((failures, checked), ([], 0))


if __name__ == "__main__":
    unittest.main()
