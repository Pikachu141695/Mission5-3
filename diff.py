"""두 파일을 줄 단위로 비교한다. LCS(최장 공통 부분 수열)를 직접 구한다."""

from errors import GitError


def read_lines(path: str) -> list[str]:
    try:
        with open(path, encoding="utf-8-sig") as file:
            return file.read().splitlines()
    except (OSError, UnicodeError, ValueError):
        raise GitError(f"Cannot read file: {path}") from None


def diff_lines(old: list[str], new: list[str]) -> list[str]:
    """'  '는 공통, '- '는 첫 파일에만, '+ '는 둘째 파일에만 있는 줄. O(n*m)."""
    # length[i][j] = old[i:]와 new[j:]의 LCS 길이. 뒤에서부터 채운다.
    length = [[0] * (len(new) + 1) for _ in range(len(old) + 1)]
    for i in range(len(old) - 1, -1, -1):
        for j in range(len(new) - 1, -1, -1):
            if old[i] == new[j]:
                length[i][j] = length[i + 1][j + 1] + 1
            else:
                down, right = length[i + 1][j], length[i][j + 1]
                length[i][j] = down if down >= right else right
    # 앞에서부터 표를 따라가며 표시를 붙인다.
    result: list[str] = []
    i = j = 0
    while i < len(old) and j < len(new):
        if old[i] == new[j]:
            result.append(f"  {old[i]}")
            i, j = i + 1, j + 1
        elif length[i + 1][j] >= length[i][j + 1]:
            result.append(f"- {old[i]}")
            i += 1
        else:
            result.append(f"+ {new[j]}")
            j += 1
    # 한쪽에만 남은 줄
    result += [f"- {line}" for line in old[i:]]
    result += [f"+ {line}" for line in new[j:]]
    return result


def diff_files(first: str, second: str) -> list[str]:
    return diff_lines(read_lines(first), read_lines(second))
