"""저장소의 상태(커밋, 브랜치, HEAD, 작성자)와 그 상태를 바꾸는 규칙."""

import hashlib
from dataclasses import dataclass
from datetime import datetime

import graph
from errors import GitError
from index import InvertedIndex
from sorting import merge_sort

HASH_LENGTH = 6


@dataclass(frozen=True)
class Commit:
    """커밋 노드 하나. 만든 뒤에는 바꿀 수 없다(frozen)."""

    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple[str, ...]  # 0개(처음), 1개(보통), 2개(병합)


class Repository:
    def __init__(self) -> None:
        self.commits: dict[str, Commit] = {}  # 해시 → 커밋. 만든 순서가 유지된다.
        self.children: dict[str, list[str]] = {}  # 해시 → 자식 해시들
        self.branches: dict[str, str | None] = {}  # 브랜치 → 마지막 커밋 해시
        self.current = ""  # HEAD가 가리키는 브랜치
        self.author = ""
        self.index = InvertedIndex()
        self._counter = 0  # 해시 재료로 쓰는 번호

    # 상태 확인

    def _require_init(self) -> None:
        if not self.branches:
            raise GitError("Not initialized. Run INIT <user_name> first.")

    def _require_branch(self, name: str) -> None:
        self._require_init()
        if name not in self.branches:
            raise GitError(f"Unknown branch: {name}")

    def find(self, commit_hash: str) -> Commit:
        """해시로 커밋을 찾는다. dict라서 평균 O(1)이다."""
        self._require_init()
        commit = self.commits.get(commit_hash.lower())
        if commit is None:
            raise GitError(f"Unknown commit: {commit_hash}")
        return commit

    def head(self) -> str | None:
        self._require_init()
        return self.branches[self.current]

    # 상태 변경

    def init(self, user_name: str) -> bool:
        """처음이면 main 브랜치를 만든다. 다시 부르면 작성자만 바꾼다."""
        first = not self.branches
        if first:
            self.branches["main"] = None
            self.current = "main"
        self.author = user_name
        return first

    def create_branch(self, name: str) -> None:
        head = self.head()
        if name in self.branches:
            raise GitError(f"Branch already exists: {name}")
        self.branches[name] = head

    def switch(self, name: str) -> None:
        self._require_branch(name)
        self.current = name

    def _new_hash(self, message: str, parents: tuple[str, ...]) -> str:
        """번호를 올려 가며 해시를 만들고, 이미 있으면 다시 만든다."""
        while True:
            self._counter += 1
            source = f"{self._counter}|{self.author}|{message}|{parents}"
            digest = hashlib.sha1(source.encode("utf-8", "replace")).hexdigest()[:HASH_LENGTH]
            if digest not in self.commits:
                return digest

    def _add_commit(self, message: str, parents: tuple[str, ...]) -> Commit:
        commit = Commit(self._new_hash(message, parents), message, self.author, datetime.now(), parents)
        # 커밋 목록, 자식 목록, 색인, 브랜치 위치를 함께 갱신한다.
        self.commits[commit.hash] = commit
        self.children[commit.hash] = []
        for parent in parents:
            self.children[parent].append(commit.hash)
        self.index.add(commit.hash, message, commit.author)
        self.branches[self.current] = commit.hash
        return commit

    def commit(self, message: str) -> Commit:
        head = self.head()
        return self._add_commit(message, () if head is None else (head,))

    def merge(self, name: str) -> Commit | None:
        """name 브랜치를 현재 브랜치에 합친다. 합칠 것이 없으면 None."""
        self._require_branch(name)
        mine, theirs = self.head(), self.branches[name]
        # 상대가 비었거나, 이미 내 역사 안에 있으면 할 일이 없다.
        if theirs is None:
            return None
        if mine is None:
            self.branches[self.current] = theirs
            return self.commits[theirs]
        if theirs == mine or theirs in graph.ancestors(self.commits, mine):
            return None
        # 부모가 2개인 병합 커밋. 첫 번째 부모는 현재 브랜치 쪽이다.
        return self._add_commit(f"Merge branch '{name}' into {self.current}", (mine, theirs))

    # 조회

    def log(self, sort_by: str | None = None) -> list[Commit]:
        self._require_init()
        if sort_by is None:
            return [self.commits[h] for h in graph.topological_order(self.commits, self.children)]
        # values()는 만든 순서이고 병합 정렬은 안정 정렬이라, 값이 같으면 만든 순서가 남는다.
        if sort_by == "date":
            return merge_sort(list(self.commits.values()), key=lambda c: c.timestamp)
        return merge_sort(list(self.commits.values()), key=lambda c: c.author)

    def branch_labels(self) -> dict[str, list[str]]:
        """커밋 해시 → 그 커밋을 가리키는 브랜치 이름들."""
        labels: dict[str, list[str]] = {}
        for name, commit_hash in self.branches.items():
            if commit_hash is not None:
                labels.setdefault(commit_hash, []).append(name)
        return labels

    def path(self, first: str, second: str) -> list[str] | None:
        start, end = self.find(first).hash, self.find(second).hash
        return graph.shortest_path(self.commits, self.children, start, end)

    def ancestors(self, commit_hash: str) -> list[Commit]:
        start = self.find(commit_hash).hash
        return [self.commits[h] for h in graph.ancestors(self.commits, start)]

    # 검색은 전체 커밋을 훑지 않고 색인에서 해시를 받아 온다.

    def search_keyword(self, keyword: str) -> list[Commit]:
        self._require_init()
        return [self.commits[h] for h in self.index.by_keyword(keyword)]

    def search_author(self, author: str) -> list[Commit]:
        self._require_init()
        return [self.commits[h] for h in self.index.by_author(author)]
