"""커밋 그래프 탐색. 모두 반복문이라 역사가 길어도 재귀 한도에 걸리지 않는다."""

from __future__ import annotations

from collections import deque
from collections.abc import Mapping
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # 타입 힌트에만 필요하다. 실행 중에는 import하지 않는다(순환 방지).
    from repository import Commit


def topological_order(commits: Mapping[str, Commit], children: Mapping[str, list[str]]) -> list[str]:
    """Kahn 알고리즘: 모든 부모가 나온 커밋만 다음에 내보낸다. O(V + E).

    내보낼 수 있는 커밋이 여러 개면 먼저 준비된 것부터(FIFO), 함께 준비되면 만든 순서로 고른다.
    """
    # 각 커밋이 아직 기다리는 부모 수
    waiting = {h: len(c.parents) for h, c in commits.items()}
    queue = deque(h for h, count in waiting.items() if count == 0)
    order: list[str] = []
    while queue:
        current = queue.popleft()
        order.append(current)
        # 부모 하나가 출력됐으니 자식들의 대기 수를 줄인다.
        for child in children[current]:
            waiting[child] -= 1
            if waiting[child] == 0:
                queue.append(child)
    return order


def ancestors(commits: Mapping[str, Commit], start: str) -> dict[str, None]:
    """부모를 따라 닿는 모든 커밋. 가까운 것부터, 한 번씩. (dict를 순서 있는 집합으로 쓴다)"""
    found: dict[str, None] = {}
    queue = deque([start])
    while queue:
        for parent in commits[queue.popleft()].parents:
            if parent not in found:
                found[parent] = None
                queue.append(parent)
    return found


def shortest_path(
    commits: Mapping[str, Commit], children: Mapping[str, list[str]], start: str, end: str
) -> list[str] | None:
    """부모-자식 연결을 양방향으로 본 최단 경로. 여러 개면 사전순으로 가장 앞선 것."""

    def neighbors(h: str) -> list[str]:
        return [*commits[h].parents, *children[h]]

    # 1) 도착점에서 BFS를 해서 각 커밋이 도착점까지 몇 칸인지 구한다.
    distance = {end: 0}
    queue = deque([end])
    while queue:
        current = queue.popleft()
        for near in neighbors(current):
            if near not in distance:
                distance[near] = distance[current] + 1
                queue.append(near)
    if start not in distance:
        return None

    # 2) 출발점에서, 한 칸 가까워지는 이웃 중 해시가 가장 작은 곳으로 간다.
    path = [start]
    while path[-1] != end:
        here = path[-1]
        best = ""
        for near in neighbors(here):
            if distance[near] == distance[here] - 1 and (not best or near < best):
                best = near
        path.append(best)
    return path
