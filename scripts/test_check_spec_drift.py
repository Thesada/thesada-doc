#!/usr/bin/env python3
"""Unit tests for check-spec-drift.py: count, sum, value, same, UTF-16 files and source links."""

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
        (self.src / "README.md").write_text("v0.1 came back from the fab.\nv0.2 is the revision to build.\n")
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

    def claim(self, raw, prose=None):
        fields = sd.parse_claim(raw, "t.md:1")
        sd.check_claim(fields, "t.md:1", self.sources, self.fetched, {}, prose)

    def commit_src(self, name, text):
        (self.src / name).write_text(text)
        git(["-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qam", "y"], self.src)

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

    def test_count_zero_holds_on_no_hits(self):
        self.claim(r'repo=hwx file=bom.csv match="^missing$" count=0')

    def test_count_zero_fails_on_hits(self):
        with self.assertRaises(sd.Fail):
            self.claim(r'repo=hwx file=bom.csv match="^\d+\t" count=0')

    def test_no_hits_without_count_fails(self):
        with self.assertRaises(sd.Fail):
            self.claim(r'repo=hwx file=bom.csv match="^missing$"')

    def test_count_not_a_number_is_broken(self):
        with self.assertRaises(sd.Broken):
            self.claim(r'repo=hwx file=bom.csv match="^\d+\t" count=three')


class Value(SourceRepo):
    FAB = r'repo=hwx file=README.md match="(v0\.\d) came back from the fab" value=v0.1'

    def test_value_holds(self):
        self.claim(self.FAB, prose="| v0.1 | Fabricated and assembled |")

    def test_page_value_differs_fails(self):
        with self.assertRaises(sd.Fail):
            self.claim(self.FAB.replace("v0.1", "v0.2"), prose="v0.2 came back from the fab")

    def test_source_changed_fails(self):
        self.commit_src("README.md", "v0.2 came back from the fab.\n")
        with self.assertRaises(sd.Fail):
            self.claim(self.FAB, prose="v0.1 came back from the fab")

    def test_prose_without_value_fails(self):
        with self.assertRaises(sd.Fail):
            self.claim(self.FAB, prose="The board came back from the fab")

    def test_prose_is_required(self):
        with self.assertRaises(sd.Broken):
            self.claim(self.FAB)

    def test_unmatched_group_fails_not_crashes(self):
        self.commit_src("README.md", "v0.2 came back\n")
        raw = r'repo=hwx file=README.md match="(v0\.1) came back|v0\.2 came back" value=v0.1'
        with self.assertRaises(sd.Fail):
            self.claim(raw, prose="v0.1 came back")

    def test_value_without_group_is_broken(self):
        with self.assertRaises(sd.Broken):
            self.claim('repo=hwx file=README.md match="came back" value=v0.1', prose="v0.1")

    def test_value_without_match_is_broken(self):
        with self.assertRaises(sd.Broken):
            self.claim("repo=hwx file=README.md value=v0.1", prose="v0.1")

    def test_prose_drops_comments(self):
        self.assertEqual(sd.prose("a <!-- claim: value=v0.1 --> b"), "a  b")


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

    def test_slash_ref_resolves(self):
        git(["checkout", "-q", "-b", "feature/carrier"], self.src)
        text = f"[r]({WEB}/blob/feature/carrier/docs/render.png)"
        failures, checked = self.links(text)
        self.assertEqual((failures, checked), ([], 1))

    def test_slash_ref_missing_path_fails(self):
        git(["checkout", "-q", "-b", "feature/carrier"], self.src)
        failures, checked = self.links(f"[r]({WEB}/blob/feature/carrier/docs/none.png)")
        self.assertEqual((len(failures), checked), (1, 1))

    def test_tag_and_branch_sharing_a_prefix(self):
        git(["update-ref", "refs/tags/feature", "HEAD"], self.src)
        git(["checkout", "-q", "-b", "feature/carrier"], self.src)
        failures, checked = self.links(f"[r]({WEB}/blob/feature/carrier/docs/render.png)")
        self.assertEqual((failures, checked), ([], 1))

    def test_unknown_ref_is_broken(self):
        with self.assertRaises(sd.Broken):
            self.links(f"[r]({WEB}/blob/nope/docs/render.png)")

    def test_other_repos_are_ignored(self):
        failures, checked = self.links("[x](https://github.com/Someone/else/blob/main/nope.md)")
        self.assertEqual((failures, checked), ([], 0))

    def test_repo_root_link_is_not_a_file_check(self):
        failures, checked = self.links(f"[repo]({WEB}) [readme]({WEB}#licence)")
        self.assertEqual((failures, checked), ([], 0))


if __name__ == "__main__":
    unittest.main()
