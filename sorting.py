"""직접 구현한 병합 정렬."""

from collections.abc import Callable
from typing import Any, TypeVar

T = TypeVar("T")


def merge_sort(items: list[T], key: Callable[[T], Any]) -> list[T]:
    """key 값이 작은 순서의 새 목록. 안정 정렬, 평균과 최악 모두 O(n log n)."""
    if len(items) <= 1:
        return list(items)
    # 반으로 나눠 각각 정렬한다. 재귀 깊이는 log n이라 얕다.
    middle = len(items) // 2
    left = merge_sort(items[:middle], key)
    right = merge_sort(items[middle:], key)
    # 정렬된 두 목록의 앞을 비교해 작은 것부터 담는다.
    merged: list[T] = []
    i = j = 0
    while i < len(left) and j < len(right):
        # 오른쪽이 '더 작을 때만' 먼저 담는다. 같으면 왼쪽이 먼저라 원래 순서가 남는다.
        if key(right[j]) < key(left[i]):
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    # 한쪽이 끝나면 남은 것을 그대로 붙인다.
    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged
