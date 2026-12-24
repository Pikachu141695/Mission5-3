# Mission 5-3 · Mini Git REPL

커밋, 브랜치, 병합을 메모리 안의 그래프로 흉내 내는 Python 프로그램입니다. Git에서 커밋(작업을 저장한 기록)과 브랜치(갈라진 작업 줄기)가 어떻게 이어지는지 알 수 있도록, 커밋을 부모부터 나열하고 경로와 조상을 찾고 단어나 작성자로 검색합니다.

## 한눈에 보기

| 항목 | 내용 |
| --- | --- |
| 만든 것 | `mini-git>` 입력창(REPL)에서 쓰는 명령 10가지. 실제 Git 저장소나 파일 내용은 건드리지 않습니다. |
| 사용 기술 | Python 표준 라이브러리만 쓰므로 따로 설치할 것이 없습니다. 그래프 탐색, 정렬, 역색인은 코드로 구현했습니다. |
| 확인한 환경 | Ubuntu 24.04, Python 3.10, 3.11, 3.12, 3.13 (과제 조건은 3.10 이상) |
| 필수 요구사항 | 명령, 커밋 그래프, 역색인, 정렬, 제약 사항을 모두 충족 |
| 보너스 과제 | 3개 중 2개 완료(`DIFF`, `MERGE`). 정렬 알고리즘 성능 비교는 하지 않았습니다. |
| 자동 시험 | 21개 모두 통과 |
| 저장소 | <https://github.com/Pikachu141695/Mission5-3> |

## 둘러보는 순서

위에서부터 차례로 보면 커밋을 쌓고, 보여 주고, 찾는 순서로 이어집니다. 링크를 누르면 실제 실행 결과나 자세한 설명이 나옵니다.

| # | 볼 것 | 핵심 |
| --- | --- | --- |
| 1 | [커밋과 브랜치](#2-커밋과-브랜치) | 새 커밋은 지금 커밋을 부모로 삼습니다. 브랜치는 커밋 하나를 가리키는 이름이라 만들어도 복사되는 것이 없습니다. |
| 2 | [병합](#3-병합-merge)과 [DAG](#커밋-그래프가-dag인-이유) | 병합 커밋은 부모가 2개입니다. 갈라진 줄기가 다시 만나므로 기록이 트리가 아닌 DAG(순환 없는 방향 그래프)가 됩니다. |
| 3 | [부모 우선 LOG](#4-log-부모가-먼저) | 시간순이 아니라 부모 연결로 순서를 정합니다. 부모가 모두 나온 커밋만 내보내서 만든 순서와 다를 수 있습니다. |
| 4 | [LOG 정렬](#5-log-정렬) | `sorted()` 없이 병합 정렬로 줄을 세웁니다. 작성자 이름이 같으면 만든 순서가 남습니다. |
| 5 | [PATH](#6-path)와 [ANCESTORS](#7-ancestors) | `PATH`는 부모와 자식 양쪽으로 가장 짧은 길을 찾고, `ANCESTORS`는 부모 쪽으로만 따라갑니다. |
| 6 | [SEARCH](#8-search)와 [역색인](#역색인이-동작하는-방식) | 역색인은 단어와 작성자에서 커밋을 바로 찾는 표입니다. 커밋할 때 채워 두어 검색할 때 전체를 훑지 않습니다. |
| 7 | [커밋이 많아지면](#커밋이-많아지면) | 10만 개에서는 전체를 훑는 `LOG`와 `PATH`가 먼저 느려집니다. 드문 단어 검색은 거의 그대로입니다. |

### 짧은 시연

저장소를 새로 받은 폴더에서 명령 6개를 차례로 넣은 결과입니다. 첫 줄은 셸 명령이고, 나머지 5개는 `mini-git>` 뒤에 입력합니다.

```text
$ python main.py
mini-git> INIT "Kim Minji"
Initialized repository on branch main (author: Kim Minji)
mini-git> commit "Initial commit"
[main d42b07] Initial commit
mini-git> COMMIT "Add login feature"
[main b536f7] Add login feature
mini-git> LOG
d42b07 | Kim Minji | 2026-12-24 05:03:57 | Initial commit
b536f7 | Kim Minji | 2026-12-24 05:03:58 | Add login feature (main)
mini-git> SEARCH login
Found 1 commit:
- b536f7: Add login feature
```

`commit`처럼 소문자로 써도 됩니다. 해시는 시간 대신 입력 순서와 내용으로 만들기 때문에 `d42b07`과 `b536f7`은 똑같이 나오고 시간만 다릅니다. 끝낼 때는 `exit`나 `quit`를 입력합니다.

## 요구사항 달성표

과제에 적힌 요구사항을 순서대로 옮기고, 실제 출력과 확인할 곳을 붙였습니다. O는 충족, △는 일부 충족, X는 하지 않은 것입니다.

### 명령

| 요구사항 | 달성 | 실제 결과 | 확인할 곳 |
| --- | --- | --- | --- |
| `INIT <user_name>`: 저장소 초기화, `main` 브랜치, HEAD(지금 위치), 작성자 설정 | O | `Initialized repository on branch main (author: Kim Minji)` | [기록](#1-저장소-만들기와-repl-시작), [코드](repository.py#L61-L68) |
| `BRANCH <branch_name>`: 현재 커밋(HEAD)을 가리키는 새 브랜치 | O | `Created branch: feature` | [기록](#2-커밋과-브랜치), [코드](repository.py#L70-L74) |
| `SWITCH <branch_name>`: HEAD를 지정한 브랜치로 이동 | O | `Switched to branch: feature` | [기록](#2-커밋과-브랜치), [코드](repository.py#L76-L78) |
| `COMMIT <message>`: HEAD를 부모로 하는 커밋, 해시 출력, 역색인 갱신 | O | `[feature b536f7] Add login feature` | [기록](#2-커밋과-브랜치), [코드](repository.py#L89-L102) |
| `LOG`: 부모가 자식보다 먼저. 해시, 작성자, 시간, 메시지 표시 | O | `d42b07 \| Kim Minji \| 2026-12-24 05:06:13 \| Initial commit` | [기록](#4-log-부모가-먼저), [코드](graph.py#L13-L30) |
| `LOG --sort-by=date\|author`: 시간 또는 작성자 이름 기준 정렬 | O | `author`로 정렬하면 `Alex`의 커밋 2개가 먼저 나옴 | [기록](#5-log-정렬), [코드](repository.py#L121-L128) |
| `PATH <commit1> <commit2>`: 무방향 최단 경로, 여럿이면 사전순 첫째 | O | `Path: d42b07 -> 4b9232 -> 2b5820` | [기록](#6-path), [설명](#최단-경로-bfs와-동률-처리), [코드](graph.py#L45-L74) |
| `PATH`: 경로가 없으면 `No path` | O | `No path` | [기록](#9-뿌리가-둘일-때-no-path와-log-순서), [시험](tests/test_mini_git.py#L163-L168) |
| `ANCESTORS <commit_hash>`: 도달 가능한 모든 조상을 빠짐없이 출력 | O | `Ancestors (3):` | [기록](#7-ancestors), [코드](graph.py#L33-L42) |
| `SEARCH <keyword>`: 메시지에 키워드가 있는 커밋(역색인 기반) | O | `Found 1 commit:`, `- b536f7: Add login feature` | [기록](#8-search), [코드](index.py#L21-L28) |
| `SEARCH --author=<name>`: 특정 작성자의 커밋(역색인 기반) | O | `Found 2 commits:` | [기록](#8-search), [코드](index.py#L30-L31) |
| REPL: `mini-git>`에서 명령을 반복 입력, `exit`와 `quit`로 종료 | O | 두 명령 모두 종료. 종료 코드 `0` | [기록](#12-종료-exit-quit), [코드](main.py#L9-L24) |

### 입력 규칙

| 요구사항 | 달성 | 실제 결과 | 확인할 곳 |
| --- | --- | --- | --- |
| 명령어는 대소문자를 구분하지 않음 | O | `sWiTcH main`도 `Switched to branch: main` | [기록](#2-커밋과-브랜치), [코드](cli.py#L139-L154) |
| 공백이 든 문자열 인자는 따옴표로 감쌈 | O | `INIT "Kim Minji"`는 성공, `COMMIT two words`는 `Invalid args` | [기록](#1-저장소-만들기와-repl-시작), [오류](#11-잘못된-입력), [코드](cli.py#L11-L27) |
| 정해진 오류 문구: `Invalid args`, `Unknown branch`, `Unknown commit` | O | `Unknown branch: nope`, `Unknown commit: zzzzzz` | [기록](#11-잘못된-입력), [오류 표](#명령), [시험](tests/test_mini_git.py#L84-L105) |

### 커밋 그래프, 역색인, 정렬

| 요구사항 | 달성 | 실제 결과 | 확인할 곳 |
| --- | --- | --- | --- |
| 커밋 노드 필드: hash, message, author, timestamp, parents | O | 만든 뒤 바꿀 수 없는 dataclass에 필드 5개 | [코드](repository.py#L15-L23) |
| 부모 0개 이상, DAG(방향이 있고 순환이 없는 그래프) | O | 첫 커밋 0개, 보통 1개, 병합 커밋 2개 | [설명](#커밋-그래프가-dag인-이유), [기록](#3-병합-merge), [시험](tests/test_mini_git.py#L133-L138) |
| 커밋 해시로 빠르게 찾는 저장소(해시맵) | O | `self.commits` dict에서 평균 O(1) | [코드](repository.py#L47-L53) |
| 세션 안에서 해시 중복 금지 | O | 겹치면 다시 만듦. 일부러 겹치게 한 시험 통과 | [코드](repository.py#L80-L87), [시험](tests/test_mini_git.py#L184-L188) |
| 역색인 2종: keyword와 author에서 커밋 해시 목록 | O | `keywords`, `authors` 표 2개 | [코드](index.py#L9-L19), [설명](#역색인이-동작하는-방식) |
| 키워드는 메시지를 공백으로 split, 소문자(lower)로 정규화 | O | `SEARCH readme`가 `Fix README typo`를 찾음 | [기록](#8-search), [코드](index.py#L4-L6) |
| 검색할 때 모든 커밋을 순회하지 않고 후보를 가져옴 | O | 색인이 돌려준 해시의 커밋만 꺼냄 | [코드](repository.py#L146-L154) |
| `sorted()`, `list.sort()` 없이 구현, 비교 기준 변경 가능 | O | `merge_sort`에 비교 기준을 넘김. 금지 호출은 검색되지 않음 | [기록](#13-제약-사항-확인), [코드](sorting.py#L9-L31) |

### 제약 사항과 제출물

| 요구사항 | 달성 | 실제 결과 | 확인할 곳 |
| --- | --- | --- | --- |
| Python 3.10 이상 | O | 3.10, 3.11, 3.12, 3.13에서 `Ran 21 tests`, `OK` | [기록](#14-자동-시험) |
| 제출물은 `main.py`와 README, 실행은 `python main.py` | O | `python main.py`로 `mini-git>` 입력창이 나옴 | [기록](#1-저장소-만들기와-repl-시작), [코드](main.py#L27-L28) |
| 그래프 전용 라이브러리 사용 금지 | O | import 목록에 표준 라이브러리와 저장소의 파일만 있음 | [기록](#13-제약-사항-확인) |
| 탐색, 정렬, 인덱싱 로직을 독립된 함수나 클래스로 분리 | O | `graph.py`, `sorting.py`, `index.py` | [파일 구조](#파일-구조와-책임) |
| 주요 함수와 클래스에 주석 또는 docstring | O | 알고리즘 함수에 docstring, 파일마다 맨 위에 설명 | [코드](graph.py#L13-L18), [코드](sorting.py#L9-L10) |
| 파일 내용 추적, 네트워크, 파일 저장은 하지 않는 범위 | O | 메모리에만 저장. 파일은 `DIFF`만 읽고 네트워크 모듈이 없음 | [코드](main.py#L10-L11), [기록](#13-제약-사항-확인), [한계](#한계) |

### 보너스 과제

| 요구사항 | 달성 | 실제 결과 | 확인할 곳 |
| --- | --- | --- | --- |
| `diff <file1> <file2>`: 추가, 삭제, 공통 줄을 구분해 출력 | O | `+ date`, `- banana`, 공통 줄은 공백 2칸 | [기록](#10-diff), [설명](#diff의-lcs), [코드](diff.py#L14-L41) |
| `merge <branch_name>`: 부모가 2개인 merge commit 생성 | O | `[main 2b5820] Merge branch 'feature' into main` | [기록](#3-병합-merge), [코드](repository.py#L104-L117), [시험](tests/test_mini_git.py#L133-L138) |
| 정렬 알고리즘 2개 이상 구현, 입력 크기별 실행 시간 비교 | X | 정렬은 병합 정렬 1개이고 성능 비교는 없음 | [코드](sorting.py#L9-L31) |

## 과제 목표별 설명

| 과제 목표 | 한 문장 답 | 자세히 |
| --- | --- | --- |
| 커밋 그래프를 구현하고, 커밋 구조가 왜 DAG인지 설명한다 | 새 커밋은 이미 있는 커밋만 부모로 가리키고 나중에 바꿀 수 없어 순환이 없으며, 병합 커밋은 부모가 둘입니다. | [DAG](#커밋-그래프가-dag인-이유) |
| 부모가 먼저 출력되는 로그에 필요한 접근을 설명한다 | 아직 출력되지 않은 부모가 없는 커밋만 큐에 넣고 하나씩 꺼내는 위상 정렬(Kahn 알고리즘)을 씁니다. | [부모 우선 LOG](#부모-우선-log-kahn-알고리즘) |
| 최단 경로와 모든 조상을 찾는 방법을 설명한다 | 둘 다 가까운 것부터 넓혀 가는 BFS인데, 경로는 부모와 자식 양쪽으로, 조상은 부모 쪽으로만 갑니다. | [최단 경로](#최단-경로-bfs와-동률-처리), [조상](#조상-찾기) |
| 정렬을 직접 구현하고 평균, 최악 시간과 안정성을 설명한다 | 병합 정렬은 평균과 최악 모두 O(n log n)이고, 값이 같으면 원래 순서를 지키는 안정 정렬입니다. | [병합 정렬](#병합-정렬-복잡도와-안정성) |
| 역색인의 원리와 순회 검색보다 빠른 이유를 설명한다 | 단어마다 커밋 해시를 미리 적어 두어, 커밋 V개를 다 읽지 않고 그 단어의 후보 m개만 확인합니다. | [역색인](#역색인이-동작하는-방식) |

## 자주 묻는 질문

### 만든 순서대로 출력해도 부모가 먼저일 텐데 왜 위상 정렬을 하나요?

지금은 만든 순서로 출력해도 부모가 먼저입니다. 커밋은 항상 부모보다 나중에 만들어지기 때문입니다. 위상 정렬은 저장 순서나 시계에 기대지 않고 부모 연결만으로 부모 우선을 보장합니다. 컴퓨터 시계가 뒤로 가면 `--sort-by=date`는 자식이 먼저 나올 수 있지만 `LOG`는 그렇지 않습니다. ([코드](graph.py#L13-L30))

### 최단 경로를 왜 출발점이 아니라 도착점에서부터 찾나요?

길이가 같은 경로 중 사전순으로 가장 앞선 것을 골라야 하기 때문입니다. 도착점에서 먼저 각 커밋의 남은 칸 수를 재 두면, 출발점에서 걸으며 한 칸 가까워지는 이웃 중 해시가 가장 작은 곳만 고르면 됩니다. 그래서 `PATH d42b07 2b5820`은 `4b9232`와 `b536f7` 중 `4b9232`를 지납니다. ([코드](graph.py#L45-L74))

### 병합할 때 두 브랜치의 공통 조상은 어떻게 찾나요?

지금 코드는 공통 조상(merge base)을 찾지 않습니다. 파일 내용이 없어 맞춰 볼 것이 없으므로, 상대 커밋이 이미 내 조상인지만 `ancestors`로 확인하고 두 끝을 부모로 하는 커밋을 만듭니다. 찾아야 한다면 두 끝과 그 조상 중 양쪽에 다 있는 커밋을 모아, 다른 공통 조상의 조상이 아닌 것을 고르면 됩니다. `PATH`는 이것을 찾는 명령이 아니어서, `PATH b536f7 4b9232`는 자손인 `2b5820`을 지납니다. ([코드](repository.py#L104-L117))

### 정렬 기준이 같은 커밋이 여럿이면 어느 것이 먼저 나오나요?

규칙이 정해져 있어 같은 입력이면 순서가 같습니다. `--sort-by`는 안정 정렬이라 작성자나 시간이 같으면 만든 순서가 남습니다. 옵션 없는 `LOG`는 먼저 출력할 수 있게 된 커밋부터, 동시에 되면 만든 순서로 내보냅니다. `PATH`는 해시가 사전순으로 앞선 길을 고릅니다. ([정렬](#병합-정렬-복잡도와-안정성), [LOG](#부모-우선-log-kahn-알고리즘))

### 왜 `sorted()`를 안 쓰고, 정렬은 왜 병합 정렬인가요?

`sorted()`와 `list.sort()`는 과제에서 금지한 함수입니다. 병합 정렬은 어떤 입력도 항상 반으로 나눠 최악에도 O(n log n)이고, 값이 같은 항목의 순서를 지킵니다. 흔히 쓰는 제자리 퀵 정렬은 최악에 O(n²)이고 안정 정렬도 아닙니다. 대신 병합 정렬은 합칠 때 새 목록을 만들어 메모리를 O(n) 더 씁니다. ([코드](sorting.py#L9-L31))

### `SEARCH feature`는 왜 병합 커밋을 찾지 못하나요?

병합 메시지 `Merge branch 'feature' into main`을 공백으로 나누면 단어가 따옴표까지 붙은 `'feature'`가 됩니다. 검색은 단어가 정확히 같아야 하므로 `feature`와 다르고, `SEARCH "'feature'"`처럼 따옴표까지 넣어야 찾습니다. 같은 이유로 `login`으로는 `login!`이나 `logins`를 찾지 못합니다. ([기록](#8-search), [코드](index.py#L4-L6))

### 커밋이 10만 개가 되면 무엇이 먼저 느려지나요?

명령할 때마다 전체를 처리하는 `LOG`(정렬 포함)와 `PATH`입니다. 한 줄로 이은 10만 개에서 `LOG` 순서 계산이 156ms, 작성자 정렬이 599ms, 양 끝을 잇는 `PATH`가 285ms였고, 드문 단어 `SEARCH`는 0.1ms였습니다. 그다음 문제는 커밋과 색인이 모두 메모리에 있다는 점입니다. ([표](#커밋이-많아지면))

## 실행 방법

이 폴더에서 다음 명령을 실행하면 `mini-git> ` 입력창이 나옵니다. `exit`, `quit`, Ctrl-D(Windows는 Ctrl-Z와 Enter), Ctrl-C로 끝냅니다.

```bash
python main.py
```

시험은 `python -m unittest`로 실행합니다.

## 명령

명령 이름은 대소문자를 가리지 않습니다. 공백이 들어간 값은 따옴표로 묶습니다.

| 명령 | 하는 일 |
| --- | --- |
| `INIT <user_name>` | 저장소를 만들고 `main` 브랜치와 작성자를 정합니다. 다시 실행하면 커밋은 그대로 두고 작성자만 바꿉니다. |
| `BRANCH <name>` | 현재 커밋을 가리키는 새 브랜치를 만듭니다. |
| `SWITCH <name>` | 브랜치를 바꿉니다. |
| `COMMIT <message>` | HEAD를 부모로 하는 커밋을 만듭니다. |
| `MERGE <branch>` | 부모가 2개인 병합 커밋을 만듭니다. |
| `LOG` | 모든 브랜치의 커밋을 부모 우선 순서로 보여 줍니다. |
| `LOG --sort-by=date\|author` | 시간순(오래된 것부터) 또는 작성자 이름순으로 보여 줍니다. |
| `PATH <c1> <c2>` | 두 커밋 사이의 최단 경로를 보여 줍니다. |
| `ANCESTORS <hash>` | 모든 조상 커밋을 보여 줍니다. |
| `SEARCH <keyword>` | 메시지의 단어로 커밋을 찾습니다. |
| `SEARCH --author=<name>` | 작성자로 커밋을 찾습니다. 예: `--author="Kim Minji"` |
| `DIFF <file1> <file2>` | 두 파일을 줄 단위로 비교합니다. `INIT` 전에도 됩니다. |
| `exit`, `quit` | 끝냅니다. |

| 오류 문구 | 나오는 때 |
| --- | --- |
| `Invalid args` | 인자 수나 옵션이 틀렸거나, 값이 비었거나, 따옴표의 짝이 맞지 않을 때 |
| `Unknown command: <명령>` | 없는 명령일 때 |
| `Unknown branch: <name>` | 없는 브랜치일 때 |
| `Unknown commit: <hash>` | 없는 해시일 때 |
| `Branch already exists: <name>` | 같은 이름의 브랜치가 있을 때 |
| `Not initialized. Run INIT <user_name> first.` | `INIT` 전에 저장소 명령을 쓸 때 |
| `Cannot read file: <path>` | `DIFF`할 파일을 읽지 못할 때 |

`MERGE`는 상대 브랜치가 자기 자신이거나, 비어 있거나, 이미 내 조상이면 `Already up to date.`를 출력합니다. 현재 브랜치에 커밋이 하나도 없으면 병합 커밋 없이 상대 커밋을 가리키기만 합니다. 그 밖에는 상대가 내 커밋의 자손이어도 항상 병합 커밋을 만듭니다(Git의 `--no-ff`와 같습니다).

## 실행 기록

터미널에서 실제로 실행해 그대로 옮긴 결과입니다. 2026-12-24에 Ubuntu 24.04, Python 3.13.18에서 저장소를 새로 받아 실행했습니다. `$`로 시작하는 줄은 셸 명령, `mini-git>`로 시작하는 줄은 프로그램에 입력한 명령입니다. 1번부터 11번까지는 프로그램을 한 번 켠 채 이어서 입력한 것입니다.

해시는 입력 순서, 작성자, 메시지, 부모로 만들기 때문에 같은 순서로 입력하면 같은 값이 나옵니다. 시간은 실행할 때마다 다릅니다.

### 1. 저장소 만들기와 REPL 시작

`INIT` 전에는 저장소 명령을 받지 않습니다. 첫 커밋 전에 만든 `docs` 브랜치는 9번에서 `No path`를 보여 줄 때 씁니다.

```text
$ python --version
Python 3.13.18
$ python main.py
mini-git> LOG
Not initialized. Run INIT <user_name> first.
mini-git> INIT "Kim Minji"
Initialized repository on branch main (author: Kim Minji)
mini-git> BRANCH docs
Created branch: docs
```

### 2. 커밋과 브랜치

`commit`, `sWiTcH`처럼 대소문자를 섞어도 됩니다. `INIT`을 다시 하면 커밋은 그대로 두고 작성자만 `Alex`로 바뀝니다.

```text
mini-git> COMMIT "Initial commit"
[main d42b07] Initial commit
mini-git> BRANCH feature
Created branch: feature
mini-git> SWITCH feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature b536f7] Add login feature
mini-git> INIT Alex
Switched author: Alex
mini-git> sWiTcH main
Switched to branch: main
mini-git> COMMIT "Fix README typo"
[main 4b9232] Fix README typo
```

### 3. 병합 (MERGE)

`2b5820`은 `main`의 `4b9232`와 `feature`의 `b536f7`을 부모로 가집니다. 다시 병합하면 이미 들어와 있으므로 아무것도 만들지 않습니다.

```text
mini-git> MERGE feature
[main 2b5820] Merge branch 'feature' into main
mini-git> MERGE feature
Already up to date.
```

### 4. LOG: 부모가 먼저

부모가 모두 나온 커밋만 다음에 나오므로 병합 커밋 `2b5820`은 두 부모보다 뒤에 있습니다. 괄호 안은 그 커밋을 가리키는 브랜치입니다.

```text
mini-git> LOG
d42b07 | Kim Minji | 2026-12-24 05:06:13 | Initial commit
b536f7 | Kim Minji | 2026-12-24 05:06:13 | Add login feature (feature)
4b9232 | Alex | 2026-12-24 05:06:14 | Fix README typo
2b5820 | Alex | 2026-12-24 05:06:14 | Merge branch 'feature' into main (main)
```

### 5. LOG 정렬

`date`는 오래된 것부터, `author`는 작성자 이름순입니다. `LOG --sort-by=author`에서는 `Alex`가 `Kim Minji`보다 앞이므로 `Alex`의 커밋이 먼저 나옵니다.

```text
mini-git> LOG --sort-by=date
d42b07 | Kim Minji | 2026-12-24 05:06:13 | Initial commit
b536f7 | Kim Minji | 2026-12-24 05:06:13 | Add login feature (feature)
4b9232 | Alex | 2026-12-24 05:06:14 | Fix README typo
2b5820 | Alex | 2026-12-24 05:06:14 | Merge branch 'feature' into main (main)
mini-git> LOG --sort-by=author
4b9232 | Alex | 2026-12-24 05:06:14 | Fix README typo
2b5820 | Alex | 2026-12-24 05:06:14 | Merge branch 'feature' into main (main)
d42b07 | Kim Minji | 2026-12-24 05:06:13 | Initial commit
b536f7 | Kim Minji | 2026-12-24 05:06:13 | Add login feature (feature)
```

### 6. PATH

첫 명령은 가장 짧은 경로가 2개라 해시가 사전순으로 앞선 `4b9232` 쪽을 골랐습니다. 두 번째도 `2b5820`을 지나는 길과 `d42b07`을 지나는 길이 모두 2칸이라, 사전순으로 앞선 `2b5820` 쪽을 골랐습니다.

```text
mini-git> PATH d42b07 2b5820
Path: d42b07 -> 4b9232 -> 2b5820
mini-git> PATH b536f7 4b9232
Path: b536f7 -> 2b5820 -> 4b9232
```

### 7. ANCESTORS

부모를 따라 닿는 커밋 3개가 가까운 것부터 한 번씩 나옵니다. 첫 커밋은 조상이 없습니다.

```text
mini-git> ANCESTORS 2b5820
Ancestors (3):
- 4b9232: Fix README typo
- b536f7: Add login feature
- d42b07: Initial commit
mini-git> ANCESTORS d42b07
No ancestors
```

### 8. SEARCH

단어 검색은 대소문자를 가리지 않아 `readme`로 `README`를 찾습니다. 작성자 검색은 이름이 정확히 같아야 합니다. `SEARCH feature`에 병합 커밋이 없는 이유는 [자주 묻는 질문](#search-feature는-왜-병합-커밋을-찾지-못하나요)에 있습니다.

```text
mini-git> SEARCH login
Found 1 commit:
- b536f7: Add login feature
mini-git> SEARCH feature
Found 1 commit:
- b536f7: Add login feature
mini-git> SEARCH "feature login"
Found 1 commit:
- b536f7: Add login feature
mini-git> SEARCH readme
Found 1 commit:
- 4b9232: Fix README typo
mini-git> SEARCH --author="Kim Minji"
Found 2 commits:
- d42b07: Initial commit
- b536f7: Add login feature
```

### 9. 뿌리가 둘일 때: No path와 LOG 순서

1번에서 만든 `docs`에 커밋하면 부모가 없는 커밋 `85315f`가 하나 더 생깁니다. `d42b07`과 이어지는 길이 없어 `No path`입니다.

`feature`에 커밋을 하나 더한 뒤 `LOG`와 시간순을 비교했습니다. `LOG`는 부모가 먼저라는 조건만 지키므로, 다섯 번째로 만든 `85315f`가 둘째 줄에 오고 마지막에 만든 `07d06d`가 `2b5820`보다 앞에 옵니다.

```text
mini-git> SWITCH docs
Switched to branch: docs
mini-git> COMMIT "Write docs"
[docs 85315f] Write docs
mini-git> PATH d42b07 85315f
No path
mini-git> SWITCH feature
Switched to branch: feature
mini-git> COMMIT "Add logout button"
[feature 07d06d] Add logout button
mini-git> LOG
d42b07 | Kim Minji | 2026-12-24 05:06:13 | Initial commit
85315f | Alex | 2026-12-24 05:06:16 | Write docs (docs)
b536f7 | Kim Minji | 2026-12-24 05:06:13 | Add login feature
4b9232 | Alex | 2026-12-24 05:06:14 | Fix README typo
07d06d | Alex | 2026-12-24 05:06:16 | Add logout button (feature)
2b5820 | Alex | 2026-12-24 05:06:14 | Merge branch 'feature' into main (main)
mini-git> LOG --sort-by=date
d42b07 | Kim Minji | 2026-12-24 05:06:13 | Initial commit
b536f7 | Kim Minji | 2026-12-24 05:06:13 | Add login feature
4b9232 | Alex | 2026-12-24 05:06:14 | Fix README typo
2b5820 | Alex | 2026-12-24 05:06:14 | Merge branch 'feature' into main (main)
85315f | Alex | 2026-12-24 05:06:16 | Write docs (docs)
07d06d | Alex | 2026-12-24 05:06:16 | Add logout button (feature)
```

### 10. DIFF

공통 줄은 공백 2칸, 첫 파일에만 있는 줄은 `-`, 둘째 파일에만 있는 줄은 `+`로 표시합니다.

```text
mini-git> DIFF examples/old.txt examples/new.txt
  apple
- banana
  cherry
+ date
```

### 11. 잘못된 입력

없는 브랜치와 커밋, 이미 있는 브랜치, 틀린 인자, 없는 파일, 없는 명령입니다. 어느 경우든 프로그램은 꺼지지 않고 다음 입력을 받습니다.

```text
mini-git> SWITCH nope
Unknown branch: nope
mini-git> MERGE nope
Unknown branch: nope
mini-git> BRANCH feature
Branch already exists: feature
mini-git> ANCESTORS zzzzzz
Unknown commit: zzzzzz
mini-git> PATH d42b07 zzzzzz
Unknown commit: zzzzzz
mini-git> COMMIT "unclosed
Invalid args
mini-git> COMMIT two words
Invalid args
mini-git> LOG --sort-by=size
Invalid args
mini-git> SEARCH --author=
Invalid args
mini-git> DIFF examples/old.txt nope.txt
Cannot read file: nope.txt
mini-git> PUSH
Unknown command: PUSH
```

### 12. 종료 (exit, quit)

`exit`와 `quit` 모두 프로그램을 끝냅니다. 다시 켜서 같은 순서로 입력하면 첫 커밋의 해시가 다시 `d42b07`입니다.

```text
mini-git> exit
$ python main.py
mini-git> INIT "Kim Minji"
Initialized repository on branch main (author: Kim Minji)
mini-git> COMMIT "Initial commit"
[main d42b07] Initial commit
mini-git> quit
$ echo $?
0
```

### 13. 제약 사항 확인

첫 명령은 `sorted()`와 `.sort()` 호출을 찾습니다. 아무 줄도 없이 종료 코드 `1`이 나오면 찾은 것이 없다는 뜻입니다. 마지막 명령은 프로그램이 가져다 쓰는 모듈 목록이며, 표준 라이브러리와 이 저장소의 파일뿐입니다.

```text
$ grep -rnE 'sorted\(|\.sort\(' --include='*.py' .
$ echo $?
1
$ grep -hE '^(from|import) ' *.py
import shlex
from collections.abc import Callable
from diff import diff_files
from errors import GitError
from repository import Commit, Repository
from errors import GitError
from __future__ import annotations
from collections import deque
from collections.abc import Mapping
from typing import TYPE_CHECKING
from cli import execute
from repository import Repository
import hashlib
from dataclasses import dataclass
from datetime import datetime
import graph
from errors import GitError
from index import InvertedIndex
from sorting import merge_sort
from collections.abc import Callable
from typing import Any, TypeVar
```

### 14. 자동 시험

시험 21개를 3.13에서는 이름까지 출력했고, 3.10, 3.11, 3.12에서도 실행했습니다. 해시가 겹치는 경우, 커밋 5,000개, 파일 비교, 금지 함수 검사도 들어 있습니다.

```text
$ python -m unittest -v
test_commit_branch_switch (tests.test_mini_git.CommandTest.test_commit_branch_switch) ... ok
test_errors (tests.test_mini_git.CommandTest.test_errors) ... ok
test_exit_and_blank (tests.test_mini_git.CommandTest.test_exit_and_blank) ... ok
test_log_sort_is_stable (tests.test_mini_git.CommandTest.test_log_sort_is_stable) ... ok
test_log_without_commits (tests.test_mini_git.CommandTest.test_log_without_commits) ... ok
test_reinit_switches_author_and_keeps_commits (tests.test_mini_git.CommandTest.test_reinit_switches_author_and_keeps_commits) ... ok
test_search (tests.test_mini_git.CommandTest.test_search) ... ok
test_ancestors_once_each (tests.test_mini_git.GraphTest.test_ancestors_once_each) ... ok
test_deep_history (tests.test_mini_git.GraphTest.test_deep_history) ... ok
test_hash_collision_is_retried (tests.test_mini_git.GraphTest.test_hash_collision_is_retried) ... ok
test_log_labels (tests.test_mini_git.GraphTest.test_log_labels) ... ok
test_log_prints_parents_first (tests.test_mini_git.GraphTest.test_log_prints_parents_first) ... ok
test_merge (tests.test_mini_git.GraphTest.test_merge) ... ok
test_merge_with_empty_branches (tests.test_mini_git.GraphTest.test_merge_with_empty_branches) ... ok
test_no_path_between_separate_roots (tests.test_mini_git.GraphTest.test_no_path_between_separate_roots) ... ok
test_path_between_siblings_and_to_itself (tests.test_mini_git.GraphTest.test_path_between_siblings_and_to_itself) ... ok
test_path_tie_break_on_diamond (tests.test_mini_git.GraphTest.test_path_tie_break_on_diamond) ... ok
test_diff (tests.test_mini_git.OtherTest.test_diff) ... ok
test_merge_sort (tests.test_mini_git.OtherTest.test_merge_sort) ... ok
test_no_standard_sorting_or_graph_library (tests.test_mini_git.OtherTest.test_no_standard_sorting_or_graph_library) ... ok
test_repl_ends_cleanly_on_eof (tests.test_mini_git.OtherTest.test_repl_ends_cleanly_on_eof) ... ok

----------------------------------------------------------------------
Ran 21 tests in 0.120s

OK
$ python3.10 --version; python3.11 --version; python3.12 --version
Python 3.10.20
Python 3.11.18
Python 3.12.3
$ python3.10 -m unittest
.....................
----------------------------------------------------------------------
Ran 21 tests in 0.160s

OK
$ python3.11 -m unittest
.....................
----------------------------------------------------------------------
Ran 21 tests in 0.130s

OK
$ python3.12 -m unittest
.....................
----------------------------------------------------------------------
Ran 21 tests in 0.130s

OK
```

## 파일 구조와 책임

| 파일 | 책임 |
| --- | --- |
| `main.py` | 입력, 실행, 출력을 반복하는 REPL |
| `cli.py` | 입력 한 줄 해석, 인자 검사, 출력 문구 만들기 |
| `repository.py` | 커밋, 브랜치, HEAD 상태와 규칙, 해시 생성 |
| `graph.py` | 위상 정렬, 조상 찾기, 최단 경로 |
| `sorting.py` | 병합 정렬 |
| `index.py` | 역색인 |
| `diff.py` | LCS를 이용한 파일 비교 |
| `errors.py` | 화면에 보여 줄 오류 |
| `tests/test_mini_git.py` | 시험 |
| `examples/` | `DIFF`를 해 볼 예제 파일 |

아래 설명에서 V는 커밋 수, E는 부모 연결 수입니다.

## 커밋 그래프가 DAG인 이유

DAG는 방향이 있고 순환이 없는 그래프입니다. 커밋 하나가 노드이고, 자식에서 부모를 가리키는 연결이 방향 있는 간선입니다(`repository.py`의 `Commit.parents`).

- 새 커밋의 부모는 **이미 있는 커밋**에서만 고릅니다(`commit`은 HEAD, `merge`는 두 브랜치의 끝).
- `Commit`은 `@dataclass(frozen=True)`이고 `parents`는 튜플이어서, 만든 뒤에는 부모를 바꿀 수 없습니다.

간선이 항상 새 커밋에서 더 오래된 커밋으로만 향하므로, 부모를 아무리 따라가도 자기 자신으로 돌아올 수 없습니다. 병합하면 부모가 2개가 되어 갈라진 줄기가 다시 만나므로, 트리가 아니라 DAG입니다. 커밋은 `self.commits`라는 dict에 해시를 키로 저장해 평균 O(1)에 찾습니다. 해시는 `_new_hash`가 번호를 올려 가며 만들고, 이미 있는 값이면 다시 만들어 중복을 막습니다.

## 부모 우선 LOG: Kahn 알고리즘

`graph.py`의 `topological_order`는 반복문으로 동작합니다.

1. 커밋마다 아직 출력되지 않은 부모 수 `waiting`을 셉니다.
2. 부모 수가 0인 커밋을 큐에 넣습니다.
3. 큐에서 하나를 꺼내 출력하고, 그 자식들의 `waiting`을 1 줄입니다.
4. 0이 된 자식을 큐에 넣고, 큐가 빌 때까지 반복합니다.

**출력할 수 있는 커밋이 여러 개일 때의 규칙(tie-break)**: 큐는 먼저 들어온 것이 먼저 나가는 FIFO입니다. 처음에는 부모 없는 커밋이 만든 순서대로 들어갑니다. 그 뒤에는 마지막 부모가 먼저 출력된 커밋이 먼저 들어가고, 같은 부모의 자식끼리는 만든 순서를 따릅니다(`children` 목록의 순서). 그래서 같은 입력이면 `LOG` 순서도 항상 같습니다. [실행 기록 4번](#4-log-부모가-먼저)의 커밋 4개는 다음처럼 진행됩니다.

| 단계 | 출력 | `waiting`이 0이 되어 들어온 커밋 | 큐 |
| --- | --- | --- | --- |
| 시작 | | `d42b07` (부모 없음) | `d42b07` |
| 1 | `d42b07` | `b536f7`, `4b9232` (만든 순서) | `b536f7`, `4b9232` |
| 2 | `b536f7` | 없음. `2b5820`은 아직 부모 1개를 기다림 | `4b9232` |
| 3 | `4b9232` | `2b5820` | `2b5820` |
| 4 | `2b5820` | 없음 | 비어 있음 |

시간이나 작성자를 우선하고 싶으면 FIFO 큐를 그 값을 기준으로 한 우선순위 큐로 바꾸면 됩니다. 부모 우선은 그대로 지켜지고 시간은 O(E + V log V)가 됩니다.

커밋은 `waiting`이 0일 때, 즉 모든 부모가 출력된 뒤에만 큐에 들어갑니다. 그래서 병합 커밋도 두 부모보다 뒤에 나옵니다. 각 커밋과 간선을 한 번씩 처리하므로 O(V + E)입니다.

## 최단 경로: BFS와 동률 처리

`graph.py`의 `shortest_path`는 부모와 자식 연결을 양방향 간선으로 봅니다. 모든 간선의 길이가 1이므로 BFS로 최단 거리를 구할 수 있습니다.

1. **도착점에서** BFS를 해서 각 커밋이 도착점까지 몇 칸인지 `distance`에 적습니다.
2. 출발점이 `distance`에 없으면 `No path`입니다.
3. 출발점에서 시작해, 도착점에 한 칸 가까워지는(`distance`가 1 작은) 이웃 중 **해시가 사전순으로 가장 작은 것**을 고르며 걸어갑니다.

해시의 길이가 모두 6글자로 같으므로, `h1->h2->...` 문자열을 비교한 결과는 앞에서부터 해시를 하나씩 비교한 결과와 같습니다. 그래서 매 단계에서 가장 작은 해시를 고르면 전체 문자열이 가장 작은 경로가 됩니다. 후보 이웃이 모두 최단 경로 위에 있으므로 막다른 길도 없습니다. [실행 기록 6번](#6-path)의 `PATH d42b07 2b5820`은 길이가 같은 경로 2개 중 `4b9232 < b536f7`이어서 `4b9232` 쪽을 골랐습니다. 시간은 O(V + E)입니다.

`No path`는 첫 커밋 전에 `BRANCH`로 만든 브랜치에 따로 커밋해, 뿌리가 2개가 되었을 때 나옵니다([실행 기록 9번](#9-뿌리가-둘일-때-no-path와-log-순서)).

### 부모 방향으로만 찾는다면

지금은 부모와 자식 양쪽으로 움직입니다. 부모 쪽으로만 움직이도록 바꾸면 `PATH`는 "첫 커밋에서 과거로 거슬러 올라가 둘째 커밋에 닿는가"를 묻는 명령이 됩니다. 위 실행 기록의 커밋으로 비교하면 다음과 같습니다.

| 명령 | 양방향 (지금) | 부모 방향만 |
| --- | --- | --- |
| `PATH 2b5820 d42b07` (자손에서 조상) | `2b5820 -> 4b9232 -> d42b07` | 같음 |
| `PATH d42b07 2b5820` (조상에서 자손) | `d42b07 -> 4b9232 -> 2b5820` | `No path` |
| `PATH b536f7 4b9232` (갈라진 두 줄기) | `b536f7 -> 2b5820 -> 4b9232` | `No path` |

부모 방향만 쓰면 두 인자의 순서를 바꿨을 때 결과가 달라지고, 형제 관계인 커밋은 이어지지 않습니다. 대신 살펴볼 간선이 줄고, 결과가 있으면 둘째 커밋이 조상이라는 뜻이 됩니다. 과제가 커밋과 부모의 연결을 방향 없는 간선으로 보라고 정했으므로 양방향을 썼습니다.

## 조상 찾기

`graph.py`의 `ancestors`는 시작 커밋에서 **부모 방향으로만** BFS를 합니다. 큐를 쓰는 반복문이라 커밋이 5,000개 이어져도 재귀 한도 오류가 나지 않습니다. 찾은 커밋은 `found` dict에 넣고, 이미 있으면 다시 큐에 넣지 않으므로 병합으로 두 길이 만나도 한 번만 나옵니다. 가까운 조상부터 출력하며 시간은 O(V + E)입니다.

## 병합 정렬: 복잡도와 안정성

`sorted()`나 `list.sort()`를 쓰지 않고 `sorting.py`의 `merge_sort`를 직접 구현했습니다. 목록을 반으로 나눠 각각 정렬한 뒤, 두 목록의 앞을 비교하며 합칩니다.

| 항목 | 값 | 이유 |
| --- | --- | --- |
| 평균 시간 | O(n log n) | 반으로 나누는 단계가 log n개이고, 단계마다 합치는 일이 n번입니다. |
| 최악 시간 | O(n log n) | 입력 순서와 상관없이 항상 절반으로 나눕니다. |
| 추가 공간 | O(n) | 합칠 때 새 목록을 만듭니다. |
| 안정성 | 안정 정렬 | `key(right[j]) < key(left[i])`일 때만 오른쪽을 먼저 담습니다. |

안정 정렬은 값이 같은 항목의 원래 순서를 지키는 정렬입니다. `log`는 커밋을 만든 순서대로 넘기므로, 작성자나 시간이 같으면 만든 순서가 유지됩니다. `--sort-by`를 쓴 결과는 지정한 값의 순서이며, 부모 우선 순서를 따로 보장하지 않습니다.

### 작성자순으로 정렬하면서 부모를 먼저 보여 주려면

[실행 기록 5번](#5-log-정렬)의 `LOG --sort-by=author`에서는 자식인 `4b9232`(Alex)가 부모인 `d42b07`(Kim Minji)보다 먼저 나옵니다. 작성자 순서와 부모 우선 순서는 이렇게 충돌할 수 있어 둘 다 완전히 지킬 수는 없습니다. 방법은 세 가지입니다.

| 방법 | 작성자 순서 | 부모 우선 | 특징 |
| --- | --- | --- | --- |
| 작성자로만 정렬 (지금) | 완전히 지킴 | 깨질 수 있음 | 한 사람의 커밋이 모여 보입니다. |
| 위상 정렬의 큐를 우선순위 큐로 바꾸기 | 가능한 만큼만 | 항상 지킴 | 부모가 모두 나온 커밋 중 작성자가 앞선 것을 먼저 꺼냅니다. O(E + V log V)입니다. |
| 작성자로 정렬하고 줄마다 부모 해시 적기 | 완전히 지킴 | 순서 대신 글자로 보여 줌 | 출력이 길어집니다. |

둘째 방법이면 위 기록은 `d42b07`, `4b9232`(Alex), `b536f7`(Kim Minji), `2b5820` 순서가 됩니다. 옵션 이름이 정렬이므로 지금은 정렬 순서를 지키는 쪽을 골랐고, 계보가 필요하면 옵션 없는 `LOG`를 쓰면 됩니다.

## 역색인이 동작하는 방식

`index.py`의 `InvertedIndex`는 표 2개를 가집니다.

- `keywords`: 단어 → 그 단어가 든 커밋 해시들. 메시지를 공백으로 나누고 소문자로 바꿉니다.
- `authors`: 작성자 → 그 작성자의 커밋 해시들. 작성자 이름은 대소문자까지 정확히 같아야 합니다.

커밋할 때마다 `_add_commit`이 `index.add`를 불러 표를 갱신합니다. `SEARCH "feature login"`처럼 여러 단어를 찾으면, 첫 단어의 해시 중에서 나머지 단어에도 있는 것만 남깁니다(교집합). 안쪽 자료를 dict로 두어 "들어 있는지" 확인은 평균 O(1)이고, 만든 순서도 유지됩니다.

| 방법 | 검색 한 번의 시간 |
| --- | --- |
| 모든 커밋을 훑기 | O(V × L). L은 메시지 길이이며, 결과가 없어도 전부 읽습니다. |
| 역색인 (단어) | O(k × m). k는 검색어 단어 수, m은 첫 단어에 해당하는 커밋 수입니다. |
| 역색인 (작성자) | O(m). m은 그 작성자의 커밋 수입니다. |

대신 커밋할 때 메시지 길이만큼 색인을 더 쓰고, 색인을 저장할 메모리가 필요합니다.

## 해시를 만드는 방식과 재현성

`_new_hash`는 `번호|작성자|메시지|부모`를 sha1에 넣습니다. 번호(카운터)는 커밋할 때마다 1씩 커집니다. 시간은 넣지 않습니다. 방식을 바꾸면 다음이 달라집니다.

| 방식 | 같은 입력을 다시 실행하면 | 중복 | 시험에 주는 영향 |
| --- | --- | --- | --- |
| 카운터 포함 (지금) | 항상 같은 해시 | 메시지와 부모가 같아도 번호가 달라 구분됩니다. | 결과를 그대로 비교할 수 있고, 실패도 다시 만들 수 있습니다. 대신 앞에 커밋을 하나 끼워 넣으면 뒤의 해시가 모두 바뀝니다. |
| 난수 포함 | 매번 다른 해시 | 거의 없음 | 해시를 미리 적어 둘 수 없습니다. 난수 시드를 고정하거나, 해시를 변수에 받아 관계만 확인해야 합니다. |
| 시간 포함 | 매번 다른 해시 | 거의 없음 | 가짜 시계를 넣어야 결과가 고정됩니다. |
| 내용만 사용 | 항상 같은 해시 | 작성자, 메시지, 부모가 같으면 해시도 같아 서로 다른 커밋으로 남길 수 없습니다. | 비교는 쉽지만 같은 커밋을 두 번 만드는 시험이 깨집니다. |

`PATH`는 길이가 같은 경로 중 해시가 사전순으로 앞선 것을 고르므로, 난수나 시간을 쓰면 같은 입력에도 **출력 경로까지** 달라질 수 있습니다. 재현되는 쪽이 공부와 시험에 유리해서 카운터를 골랐습니다.

## DIFF의 LCS

`diff.py`는 두 파일에 순서를 지키며 공통으로 있는 가장 긴 줄 묶음(LCS)을 동적 계획법 표로 구합니다. 표를 따라가며 공통 줄은 공백 2개, 첫 파일에만 있는 줄은 `-`, 둘째 파일에만 있는 줄은 `+`를 붙입니다. 시간과 메모리는 줄 수 n, m에 대해 O(n × m)입니다.

## 커밋이 많아지면

커밋 10만 개를 한 줄로 이어 만든 뒤 한 번씩 잰 시간입니다. 컴퓨터와 실행할 때마다 다르므로 크기만 비교합니다. 잰 코드와 출력은 [표 아래](#시간을-잰-코드와-출력)에 있습니다.

| 동작 | 시간 | 커밋이 늘 때 | 개선 방법 |
| --- | --- | --- | --- |
| `LOG` 순서 계산 | 156ms | 매번 전체를 처리해 O(V + E)로 늘어납니다. 화면 출력은 더 오래 걸립니다. | 최근 N개만 보여 주기, 커밋할 때 순서를 이어 붙여 두기(커밋은 부모보다 늦게 만들어지므로 만든 순서도 부모 우선입니다) |
| `LOG --sort-by=author` | 599ms | O(n log n)과 새 목록의 메모리 | 작성자별 목록을 미리 유지하기 |
| `PATH` 양끝을 이을 때 | 285ms | 도착점에서 닿는 커밋을 모두 방문합니다. | 양쪽 끝에서 동시에 넓혀 가는 BFS로 방문 수 줄이기(갈래가 많을 때 효과가 있고, 한 줄로 이은 기록에서는 같음) |
| `ANCESTORS` 마지막 커밋 | 145ms | 조상 수만큼 늘어납니다. | 병합 검사처럼 조상인지만 알면 될 때는 찾는 즉시 멈추기, 세대 번호로 볼 필요 없는 커밋 건너뛰기 |
| `SEARCH` 드문 단어 | 0.1ms | 결과 수에만 비례합니다. | 그대로 충분합니다. |
| `SEARCH` 모든 커밋에 있는 단어 | 53ms | 결과가 많으면 역색인도 느립니다. | 여러 단어면 커밋이 가장 적은 단어부터 교집합 구하기, 결과를 나눠 보여 주기 |

가장 먼저 부담이 되는 것은 매번 전체를 훑는 `LOG`와 `PATH`이고, 그다음은 메모리입니다. 커밋, 자식 목록, 역색인이 모두 메모리에 있으므로 더 커지면 SQLite 같은 디스크 저장소로 옮기고 필요한 부분만 읽어야 합니다.

### 시간을 잰 코드와 출력

저장소 폴더에서 실행합니다. Windows에서는 Git Bash를 씁니다.

```bash
python - <<'EOF'
import time
from repository import Repository

repo = Repository()
for i in range(100_000):                     # 커밋 10만 개를 한 줄로 잇기
    repo.init(f"user{i % 10}")               # 작성자 10명이 번갈아 커밋
    message = "common rareword" if i == 50_000 else "common"
    last = repo.commit(message).hash
first = next(iter(repo.commits))

def measure(name, action):
    start = time.perf_counter()
    action()
    print(f"{name}: {(time.perf_counter() - start) * 1000:.1f}ms")

measure("LOG 순서 계산", repo.log)
measure("LOG --sort-by=author", lambda: repo.log("author"))
measure("PATH 양끝", lambda: repo.path(first, last))
measure("ANCESTORS 마지막 커밋", lambda: repo.ancestors(last))
measure("SEARCH 드문 단어", lambda: repo.search_keyword("rareword"))
measure("SEARCH 모든 커밋에 있는 단어", lambda: repo.search_keyword("common"))
EOF
```

```text
2026-12-24 10:26 KST
PRETTY_NAME="Ubuntu 24.04.5 LTS"
Python 3.13.18
LOG 순서 계산: 155.9ms
LOG --sort-by=author: 599.2ms
PATH 양끝: 285.1ms
ANCESTORS 마지막 커밋: 144.6ms
SEARCH 드문 단어: 0.1ms
SEARCH 모든 커밋에 있는 단어: 52.8ms
```

## 한계

- 저장 기능이 없어 프로그램을 끄면 모든 커밋이 사라집니다.
- 커밋은 메시지만 기록하고 파일 내용은 추적하지 않습니다. 따라서 병합 충돌도 없습니다.
- 검색은 공백으로 나눈 단어가 정확히 같아야 합니다. `login`으로는 `login!`이나 `logins`를 찾지 못하고, 띄어 쓰지 않은 한국어 조사도 단어의 일부가 됩니다. 실행 기록에서 `SEARCH feature`가 병합 커밋을 찾지 않는 것도, 병합 메시지의 단어가 따옴표까지 포함한 `'feature'`이기 때문입니다.
- `--`로 시작하는 단어는 옵션으로 읽으므로 검색할 수 없습니다. `SEARCH --force`는 `Invalid args`입니다.
- 따옴표 안에 같은 종류의 따옴표를 넣을 수 없습니다. `COMMIT Don't`는 `Invalid args`이고, `COMMIT "Don't"`처럼 써야 합니다.
- 해시는 sha1의 앞 6글자(약 1,677만 가지)입니다. 한 번 실행하는 동안의 중복은 막지만, 전체 해시를 입력해야 하며 앞부분만으로는 찾지 못합니다.
- `DIFF`는 UTF-8 텍스트 파일만 읽고, 큰 파일은 메모리를 많이 씁니다. 줄 끝의 줄바꿈 차이는 비교하지 않습니다.
- `LOG`는 매번 모든 커밋을 출력합니다.
