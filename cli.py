"""입력 한 줄을 해석해 저장소 기능을 부르고, 출력할 글자를 만든다."""

import shlex
from collections.abc import Callable

from diff import diff_files
from errors import GitError
from repository import Commit, Repository


def tokenize(line: str) -> list[str]:
    """공백으로 나누되 따옴표로 묶은 부분은 하나로 둔다."""
    lexer = shlex.shlex(line, posix=True)
    lexer.whitespace_split = True
    lexer.commenters = ""  # '#'도 보통 글자로 본다.
    lexer.escape = ""  # 윈도우 경로의 역슬래시를 지우지 않는다.
    try:
        return list(lexer)
    except ValueError:  # 따옴표의 짝이 맞지 않음
        raise GitError("Invalid args") from None


def one_arg(args: list[str]) -> str:
    """인자가 정확히 하나이고 비어 있지 않은지 확인한다."""
    if len(args) != 1 or not args[0].strip():
        raise GitError("Invalid args")
    return args[0]


def short_line(commit: Commit) -> str:
    return f"- {commit.hash}: {commit.message}"


# 명령마다 함수 하나. 모두 (저장소, 인자 목록)을 받고 출력할 글자를 돌려준다.


def run_init(repo: Repository, args: list[str]) -> str:
    name = one_arg(args)
    if repo.init(name):
        return f"Initialized repository on branch main (author: {name})"
    return f"Switched author: {name}"


def run_branch(repo: Repository, args: list[str]) -> str:
    name = one_arg(args)
    repo.create_branch(name)
    return f"Created branch: {name}"


def run_switch(repo: Repository, args: list[str]) -> str:
    name = one_arg(args)
    repo.switch(name)
    return f"Switched to branch: {name}"


def run_commit(repo: Repository, args: list[str]) -> str:
    commit = repo.commit(one_arg(args))
    return f"[{repo.current} {commit.hash}] {commit.message}"


def run_merge(repo: Repository, args: list[str]) -> str:
    name = one_arg(args)
    before = repo.head()
    commit = repo.merge(name)
    if commit is None:
        return "Already up to date."
    if before is None:  # 내 브랜치에 커밋이 없으면 가리키는 곳만 옮긴다.
        return f"Fast-forward: {repo.current} -> {commit.hash}"
    return f"[{repo.current} {commit.hash}] {commit.message}"


def run_log(repo: Repository, args: list[str]) -> str:
    # 옵션이 없으면 부모 우선 순서, 있으면 직접 만든 정렬을 쓴다.
    sort_by = None
    if args:
        option, _, value = one_arg(args).lower().partition("=")
        if option != "--sort-by" or value not in ("date", "author"):
            raise GitError("Invalid args")
        sort_by = value
    commits = repo.log(sort_by)
    labels = repo.branch_labels()
    lines = []
    for commit in commits:
        label = f" ({', '.join(labels[commit.hash])})" if commit.hash in labels else ""
        when = commit.timestamp.strftime("%Y-%m-%d %H:%M:%S")
        lines.append(f"{commit.hash} | {commit.author} | {when} | {commit.message}{label}")
    return "\n".join(lines) or "No commits"


def run_path(repo: Repository, args: list[str]) -> str:
    if len(args) != 2:
        raise GitError("Invalid args")
    path = repo.path(args[0], args[1])
    return "No path" if path is None else "Path: " + " -> ".join(path)


def run_ancestors(repo: Repository, args: list[str]) -> str:
    commits = repo.ancestors(one_arg(args))
    if not commits:
        return "No ancestors"
    return "\n".join([f"Ancestors ({len(commits)}):"] + [short_line(c) for c in commits])


def run_search(repo: Repository, args: list[str]) -> str:
    query = one_arg(args)
    # --author=이름 이면 작성자 색인, 그 밖에는 단어 색인을 쓴다.
    if query.startswith("--"):
        option, _, author = query.partition("=")
        if option.lower() != "--author" or not author.strip():
            raise GitError("Invalid args")
        commits = repo.search_author(author)
    else:
        commits = repo.search_keyword(query)
    title = f"Found {len(commits)} commit{'' if len(commits) == 1 else 's'}:"
    return "\n".join([title] + [short_line(c) for c in commits])


def run_diff(repo: Repository, args: list[str]) -> str:
    # 파일 비교는 저장소와 상관없어 INIT 전에도 된다.
    if len(args) != 2:
        raise GitError("Invalid args")
    return "\n".join(diff_files(args[0], args[1])) or "Both files are empty"


COMMANDS: dict[str, Callable[[Repository, list[str]], str]] = {
    "init": run_init,
    "branch": run_branch,
    "switch": run_switch,
    "commit": run_commit,
    "merge": run_merge,
    "log": run_log,
    "path": run_path,
    "ancestors": run_ancestors,
    "search": run_search,
    "diff": run_diff,
}


def execute(repo: Repository, line: str) -> str | None:
    """한 줄을 실행한다. 종료 명령이면 None, 아니면 출력할 글자를 돌려준다."""
    try:
        tokens = tokenize(line)
        if not tokens:
            return ""
        name, args = tokens[0].lower(), tokens[1:]  # 명령 이름은 대소문자 무시
        if name in ("exit", "quit"):
            if args:
                raise GitError("Invalid args")
            return None
        if name not in COMMANDS:
            raise GitError(f"Unknown command: {tokens[0]}")
        return COMMANDS[name](repo, args)
    except GitError as error:
        return str(error)
