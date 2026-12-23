"""명령, 오류, 그래프 탐색, 정렬, 색인을 확인한다."""

import ast
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from cli import execute
from repository import Repository
from sorting import merge_sort

ROOT = Path(__file__).resolve().parent.parent


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = Repository()
        self.run_cmd("INIT Kim")

    def run_cmd(self, line: str) -> str:
        output = execute(self.repo, line)
        assert output is not None
        return output

    def commit(self, message: str) -> str:
        """커밋하고 새 해시를 돌려준다."""
        self.run_cmd(f'COMMIT "{message}"')
        head = self.repo.head()
        assert head is not None
        return head

    def diamond(self) -> tuple[str, str, str, str]:
        """root에서 갈라졌다가 병합하는 마름모 모양."""
        root = self.commit("root")
        self.run_cmd("BRANCH feature")
        left = self.commit("left")
        self.run_cmd("SWITCH feature")
        right = self.commit("right")
        self.run_cmd("SWITCH main")
        self.run_cmd("MERGE feature")
        merged = self.repo.head()
        assert merged is not None
        return root, left, right, merged


class CommandTest(Base):
    def test_commit_branch_switch(self) -> None:
        self.assertRegex(self.run_cmd('commit "Add login feature"'), r"^\[main [0-9a-f]{6}\] Add login feature$")
        first = self.repo.head()
        self.assertEqual(self.run_cmd("Branch dev"), "Created branch: dev")
        self.assertEqual(self.run_cmd("sWiTcH dev"), "Switched to branch: dev")
        second = self.commit("next")
        self.assertEqual(self.repo.commits[second].parents, (first,))
        self.assertEqual(self.repo.branches["main"], first)

    def test_reinit_switches_author_and_keeps_commits(self) -> None:
        self.commit("one")
        self.assertEqual(self.run_cmd('INIT "Lee Min"'), "Switched author: Lee Min")
        two = self.commit("two")
        self.assertEqual(len(self.repo.commits), 2)
        self.assertEqual(self.run_cmd('SEARCH --author="Lee Min"'), f"Found 1 commit:\n- {two}: two")

    def test_search(self) -> None:
        first = self.commit("Add login feature")
        second = self.commit("Fix LOGIN bug")
        self.assertEqual(self.run_cmd("SEARCH login"), f"Found 2 commits:\n- {first}: Add login feature\n- {second}: Fix LOGIN bug")
        self.assertEqual(self.run_cmd('SEARCH "bug login"'), f"Found 1 commit:\n- {second}: Fix LOGIN bug")
        self.assertEqual(self.run_cmd("SEARCH nothing"), "Found 0 commits:")
        self.assertEqual(self.run_cmd('SEARCH "login nothing"'), "Found 0 commits:")
        self.assertIn("Found 2 commits", self.run_cmd("search --AUTHOR=Kim"))

    def test_log_sort_is_stable(self) -> None:
        for author, message in [("b", "m1"), ("a", "m2"), ("b", "m3"), ("a", "m4")]:
            self.run_cmd(f"INIT {author}")
            self.commit(message)
        by_author = [line.split(" | ")[3].split(" (")[0] for line in self.run_cmd("LOG --sort-by=author").splitlines()]
        self.assertEqual(by_author, ["m2", "m4", "m1", "m3"])
        self.assertEqual([c.message for c in self.repo.log("date")], ["m1", "m2", "m3", "m4"])

    def test_errors(self) -> None:
        self.assertEqual(execute(Repository(), "LOG"), "Not initialized. Run INIT <user_name> first.")
        self.assertEqual(execute(Repository(), "COMMIT x"), "Not initialized. Run INIT <user_name> first.")
        self.commit("one")
        self.run_cmd("BRANCH dev")
        cases = {
            "SWITCH nope": "Unknown branch: nope",
            "MERGE nope": "Unknown branch: nope",
            "BRANCH dev": "Branch already exists: dev",
            "ANCESTORS zzzzzz": "Unknown commit: zzzzzz",
            "PATH zzzzzz yyyyyy": "Unknown commit: zzzzzz",
            "PUSH": "Unknown command: PUSH",
        }
        for line, expected in cases.items():
            self.assertEqual(self.run_cmd(line), expected, line)
        invalid = [
            "INIT", 'INIT ""', "INIT a b", "BRANCH", "SWITCH a b", "COMMIT", "COMMIT two words", 'COMMIT "  "',
            'COMMIT "open', "COMMIT Don't", "PATH a", "ANCESTORS", "SEARCH", "SEARCH a b", "SEARCH --author=",
            "SEARCH --who=Kim", "LOG --sort-by=size", "LOG date", "MERGE", "DIFF one", "exit now",
        ]
        for line in invalid:
            self.assertEqual(self.run_cmd(line), "Invalid args", line)

    def test_exit_and_blank(self) -> None:
        self.assertIsNone(execute(self.repo, "EXIT"))
        self.assertIsNone(execute(self.repo, "quit"))
        self.assertEqual(self.run_cmd("   "), "")

    def test_log_without_commits(self) -> None:
        self.assertEqual(self.run_cmd("LOG"), "No commits")


class GraphTest(Base):
    def test_log_prints_parents_first(self) -> None:
        self.diamond()
        self.run_cmd("SWITCH feature")
        self.commit("more")
        self.run_cmd("MERGE main")
        printed = [line.split(" ")[0] for line in self.run_cmd("LOG").splitlines()]
        self.assertEqual(len(printed), len(self.repo.commits))
        for position, commit_hash in enumerate(printed):
            for parent in self.repo.commits[commit_hash].parents:
                self.assertIn(parent, printed[:position])

    def test_log_labels(self) -> None:
        self.commit("one")
        self.run_cmd("BRANCH dev")
        self.assertTrue(self.run_cmd("LOG").endswith("one (main, dev)"))

    def test_merge(self) -> None:
        root, left, right, merged = self.diamond()
        self.assertEqual(self.repo.commits[merged].parents, (left, right))
        self.assertEqual(self.run_cmd("MERGE feature"), "Already up to date.")
        self.assertEqual(self.run_cmd("MERGE main"), "Already up to date.")
        self.assertIn(merged, self.run_cmd("SEARCH merge"))

    def test_merge_with_empty_branches(self) -> None:
        self.run_cmd("BRANCH empty")
        one = self.commit("one")
        self.assertEqual(self.run_cmd("MERGE empty"), "Already up to date.")
        self.run_cmd("SWITCH empty")
        self.assertEqual(self.run_cmd("MERGE main"), f"Fast-forward: empty -> {one}")

    def test_path_tie_break_on_diamond(self) -> None:
        # 여러 번 만들어 왼쪽과 오른쪽 해시의 크고 작음이 다양하게 나오게 한다.
        for number in range(20):
            self.repo = Repository()
            self.run_cmd(f"INIT user{number}")
            root, left, right, merged = self.diamond()
            middle = left if left < right else right
            self.assertEqual(self.run_cmd(f"PATH {root} {merged}"), f"Path: {root} -> {middle} -> {merged}")
            self.assertEqual(self.run_cmd(f"PATH {merged} {root}"), f"Path: {merged} -> {middle} -> {root}")

    def test_path_between_siblings_and_to_itself(self) -> None:
        root, left, right, merged = self.diamond()
        via = root if root < merged else merged
        self.assertEqual(self.run_cmd(f"PATH {left} {right}"), f"Path: {left} -> {via} -> {right}")
        self.assertEqual(self.run_cmd(f"PATH {left.upper()} {left}"), f"Path: {left}")

    def test_no_path_between_separate_roots(self) -> None:
        self.run_cmd("BRANCH other")
        one = self.commit("one")
        self.run_cmd("SWITCH other")
        two = self.commit("two")
        self.assertEqual(self.run_cmd(f"PATH {one} {two}"), "No path")

    def test_ancestors_once_each(self) -> None:
        root, left, right, merged = self.diamond()
        found = [c.hash for c in self.repo.ancestors(merged)]
        self.assertEqual(found, [left, right, root])
        self.assertEqual(self.run_cmd(f"ANCESTORS {root}"), "No ancestors")

    def test_deep_history(self) -> None:
        hashes = [self.commit(f"c{i}") for i in range(5000)]
        self.assertEqual(len(set(hashes)), 5000)
        self.assertEqual([c.hash for c in self.repo.log()], hashes)
        self.assertEqual(len(self.repo.ancestors(hashes[-1])), 4999)
        self.assertEqual(self.repo.path(hashes[0], hashes[-1]), hashes)
        self.assertEqual(len(self.repo.log("author")), 5000)

    def test_hash_collision_is_retried(self) -> None:
        digests = iter(["aaaaaa", "aaaaaa", "bbbbbb"])
        with mock.patch("repository.hashlib.sha1") as sha1:
            sha1.return_value.hexdigest.side_effect = lambda: next(digests)
            self.assertEqual([self.commit("x"), self.commit("x")], ["aaaaaa", "bbbbbb"])


class OtherTest(Base):
    def test_merge_sort(self) -> None:
        pairs = [(3, "a"), (1, "b"), (3, "c"), (2, "d"), (1, "e")]
        result = merge_sort(pairs, key=lambda p: p[0])
        self.assertEqual(result, [(1, "b"), (1, "e"), (2, "d"), (3, "a"), (3, "c")])
        self.assertEqual(pairs[0], (3, "a"))  # 원본은 그대로
        self.assertEqual(merge_sort([], key=lambda x: x), [])

    def test_diff(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            old, new = Path(folder, "old file.txt"), Path(folder, "new.txt")
            old.write_text("a\nb\nc\n", encoding="utf-8")
            new.write_text("a\nc\nd\n", encoding="utf-8")
            self.assertEqual(self.run_cmd(f'DIFF "{old}" {new}'), "  a\n- b\n  c\n+ d")
            missing = Path(folder, "none")
            self.assertEqual(self.run_cmd(f"DIFF {missing} {new}"), f"Cannot read file: {missing}")

    def test_no_standard_sorting_or_graph_library(self) -> None:
        for path in ROOT.rglob("*.py"):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Name):
                    self.assertNotIn(node.id, ("sorted", "min", "max"), path)
                if isinstance(node, ast.Attribute):
                    self.assertNotEqual(node.attr, "sort", path)
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    names = [a.name for a in node.names] + [getattr(node, "module", None)]
                    for banned in ("heapq", "bisect", "graphlib", "networkx"):
                        self.assertNotIn(banned, names, path)

    def test_repl_ends_cleanly_on_eof(self) -> None:
        done = subprocess.run([sys.executable, "main.py"], cwd=ROOT, input="INIT a\n", capture_output=True, text=True)
        self.assertEqual(done.returncode, 0)
        self.assertEqual(done.stderr, "")
        self.assertTrue(re.search(r"Initialized.*\nmini-git> \n$", done.stdout))


if __name__ == "__main__":
    unittest.main()
