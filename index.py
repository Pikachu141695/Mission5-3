"""역색인: '단어 → 커밋 해시', '작성자 → 커밋 해시'를 미리 적어 둔 표."""


def words(text: str) -> list[str]:
    """공백으로 나누고 소문자로 바꾼다."""
    return text.lower().split()


class InvertedIndex:
    def __init__(self) -> None:
        # 안쪽 dict는 값 없이 키만 쓰는 '순서 있는 집합'이다.
        self.keywords: dict[str, dict[str, None]] = {}
        self.authors: dict[str, dict[str, None]] = {}

    def add(self, commit_hash: str, message: str, author: str) -> None:
        """커밋할 때마다 색인을 갱신한다."""
        for word in words(message):
            self.keywords.setdefault(word, {})[commit_hash] = None
        self.authors.setdefault(author, {})[commit_hash] = None

    def by_keyword(self, query: str) -> list[str]:
        """query의 모든 단어가 들어 있는 커밋 해시(교집합), 만든 순서."""
        postings = [self.keywords.get(word, {}) for word in words(query)]
        if not postings:
            return []
        # 첫 단어의 결과 중 나머지 단어에도 있는 것만 남긴다.
        first, rest = postings[0], postings[1:]
        return [h for h in first if all(h in other for other in rest)]

    def by_author(self, author: str) -> list[str]:
        return list(self.authors.get(author, {}))
