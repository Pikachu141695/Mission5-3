# Mission 5-3 · Mini Git REPL

커밋, 브랜치, 병합을 메모리 안의 그래프로 흉내 내는 Python 프로그램입니다. 표준 라이브러리만 쓰므로 따로 설치할 것이 없습니다. 실제 Git 저장소나 파일 내용은 건드리지 않습니다.

- 저장소: <https://github.com/Pikachu141695/Mission5-3>
- 필요한 버전: Python 3.10 이상
- 확인한 버전: Python 3.11, 3.13

## 실행 방법

이 폴더에서 다음 명령을 실행하면 `mini-git> ` 입력창이 나옵니다. `exit`, `quit`, Ctrl-D, Ctrl-C로 끝냅니다.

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

터미널에서 실제로 실행해 그대로 옮긴 결과입니다. 해시는 입력 순서, 작성자, 메시지, 부모로 만들기 때문에 같은 순서로 입력하면 같은 값이 나옵니다. 시간은 실행할 때마다 다릅니다.

```text
mini-git> INIT "Kim Minji"
Initialized repository on branch main (author: Kim Minji)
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
mini-git> SWITCH main
Switched to branch: main
mini-git> COMMIT "Fix README typo"
[main 4b9232] Fix README typo
mini-git> MERGE feature
[main 2b5820] Merge branch 'feature' into main
mini-git> LOG
d42b07 | Kim Minji | 2026-12-23 06:36:42 | Initial commit
b536f7 | Kim Minji | 2026-12-23 06:36:42 | Add login feature (feature)
4b9232 | Alex | 2026-12-23 06:36:42 | Fix README typo
2b5820 | Alex | 2026-12-23 06:36:42 | Merge branch 'feature' into main (main)
mini-git> LOG --sort-by=date
d42b07 | Kim Minji | 2026-12-23 06:36:42 | Initial commit
b536f7 | Kim Minji | 2026-12-23 06:36:42 | Add login feature (feature)
4b9232 | Alex | 2026-12-23 06:36:42 | Fix README typo
2b5820 | Alex | 2026-12-23 06:36:42 | Merge branch 'feature' into main (main)
mini-git> LOG --sort-by=author
4b9232 | Alex | 2026-12-23 06:36:42 | Fix README typo
2b5820 | Alex | 2026-12-23 06:36:42 | Merge branch 'feature' into main (main)
d42b07 | Kim Minji | 2026-12-23 06:36:42 | Initial commit
b536f7 | Kim Minji | 2026-12-23 06:36:42 | Add login feature (feature)
mini-git> PATH d42b07 2b5820
Path: d42b07 -> 4b9232 -> 2b5820
mini-git> PATH b536f7 4b9232
Path: b536f7 -> 2b5820 -> 4b9232
mini-git> ANCESTORS 2b5820
Ancestors (3):
- 4b9232: Fix README typo
- b536f7: Add login feature
- d42b07: Initial commit
mini-git> SEARCH login
Found 1 commit:
- b536f7: Add login feature
mini-git> SEARCH feature
Found 1 commit:
- b536f7: Add login feature
mini-git> SEARCH "feature login"
Found 1 commit:
- b536f7: Add login feature
mini-git> SEARCH --author="Kim Minji"
Found 2 commits:
- d42b07: Initial commit
- b536f7: Add login feature
mini-git> DIFF examples/old.txt examples/new.txt
  apple
- banana
  cherry
+ date
mini-git> SWITCH nope
Unknown branch: nope
mini-git> ANCESTORS zzzzzz
Unknown commit: zzzzzz
mini-git> COMMIT "unclosed
Invalid args
mini-git> PUSH
Unknown command: PUSH
mini-git> exit
```

`LOG --sort-by=author`에서는 `Alex`가 `Kim Minji`보다 앞이므로 `Alex`의 커밋이 먼저 나옵니다.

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

**출력할 수 있는 커밋이 여러 개일 때의 규칙(tie-break)**: 큐는 먼저 들어온 것이 먼저 나가는 FIFO입니다. 처음에는 부모 없는 커밋이 만든 순서대로 들어갑니다. 그 뒤에는 부모가 먼저 출력된 커밋이 먼저 들어가고, 같은 부모의 자식끼리는 만든 순서를 따릅니다(`children` 목록의 순서). 그래서 같은 입력이면 `LOG` 순서도 항상 같습니다. 위 실행 기록은 다음처럼 진행됩니다.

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

해시의 길이가 모두 6글자로 같으므로, `h1->h2->...` 문자열을 비교한 결과는 앞에서부터 해시를 하나씩 비교한 결과와 같습니다. 그래서 매 단계에서 가장 작은 해시를 고르면 전체 문자열이 가장 작은 경로가 됩니다. 후보 이웃이 모두 최단 경로 위에 있으므로 막다른 길도 없습니다. 위 실행 기록의 `PATH d42b07 2b5820`은 길이가 같은 경로 2개 중 `4b9232 < b536f7`이어서 `4b9232` 쪽을 골랐습니다. 시간은 O(V + E)입니다.

`No path`는 첫 커밋 전에 `BRANCH`로 만든 브랜치에 따로 커밋해, 뿌리가 2개가 되었을 때 나옵니다.

### 부모 방향으로만 찾는다면

지금은 부모와 자식 양쪽으로 움직입니다. 부모 쪽으로만 움직이도록 바꾸면 `PATH`는 "첫 커밋에서 과거로 거슬러 올라가 둘째 커밋에 닿는가"를 묻는 명령이 됩니다. 위 실행 기록의 커밋으로 비교하면 다음과 같습니다.

| 명령 | 양방향 (지금) | 부모 방향만 |
| --- | --- | --- |
| `PATH 2b5820 d42b07` (자손에서 조상) | `2b5820 -> 4b9232 -> d42b07` | 같음 |
| `PATH d42b07 2b5820` (조상에서 자손) | `d42b07 -> 4b9232 -> 2b5820` | `No path` |
| `PATH b536f7 4b9232` (갈라진 두 줄기) | `b536f7 -> 2b5820 -> 4b9232` | `No path` |

부모 방향만 쓰면 두 인자의 순서를 바꿨을 때 결과가 달라지고, 형제 관계인 커밋은 이어지지 않습니다. 대신 살펴볼 간선이 줄고, 결과가 있으면 둘째 커밋이 조상이라는 뜻이 됩니다. 미션은 두 커밋이 어떻게 이어지는지를 묻기 때문에 양방향을 썼습니다.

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

위 실행 기록의 `LOG --sort-by=author`에서는 자식인 `4b9232`(Alex)가 부모인 `d42b07`(Kim Minji)보다 먼저 나옵니다. 작성자 순서와 부모 우선 순서는 이렇게 충돌할 수 있어 둘 다 완전히 지킬 수는 없습니다. 방법은 세 가지입니다.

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

커밋 10만 개를 한 줄로 이어 만든 뒤 한 번씩 잰 시간입니다. 컴퓨터에 따라 다릅니다.

| 동작 | 시간 | 커밋이 늘 때 | 개선 방법 |
| --- | --- | --- | --- |
| `LOG` 순서 계산 | 71ms | 매번 전체를 처리해 O(V + E)로 늘어납니다. 화면 출력은 더 오래 걸립니다. | 최근 N개만 보여 주기, 커밋할 때 순서를 이어 붙여 두기(커밋은 부모보다 늦게 만들어지므로 만든 순서도 부모 우선입니다) |
| `LOG --sort-by=author` | 169ms | O(n log n)과 새 목록의 메모리 | 작성자별 목록을 미리 유지하기 |
| `PATH` 양끝을 이을 때 | 131ms | 도착점에서 닿는 커밋을 모두 방문합니다. | 양쪽 끝에서 동시에 넓혀 가는 BFS로 방문 수 줄이기 |
| `ANCESTORS` 마지막 커밋 | 47ms | 조상 수만큼 늘어납니다. | 병합 검사처럼 조상인지만 알면 될 때는 찾는 즉시 멈추기, 세대 번호로 볼 필요 없는 커밋 건너뛰기 |
| `SEARCH` 드문 단어 | 0.1ms 미만 | 결과 수에만 비례합니다. | 그대로 충분합니다. |
| `SEARCH` 모든 커밋에 있는 단어 | 24ms | 결과가 많으면 역색인도 느립니다. | 여러 단어면 커밋이 가장 적은 단어부터 교집합 구하기, 결과를 나눠 보여 주기 |

가장 먼저 부담이 되는 것은 매번 전체를 훑는 `LOG`와 `PATH`이고, 그다음은 메모리입니다. 커밋, 자식 목록, 역색인이 모두 메모리에 있으므로 더 커지면 SQLite 같은 디스크 저장소로 옮기고 필요한 부분만 읽어야 합니다.

## 한계

- 저장 기능이 없어 프로그램을 끄면 모든 커밋이 사라집니다.
- 커밋은 메시지만 기록하고 파일 내용은 추적하지 않습니다. 따라서 병합 충돌도 없습니다.
- 검색은 공백으로 나눈 단어가 정확히 같아야 합니다. `login`으로는 `login!`이나 `logins`를 찾지 못하고, 띄어 쓰지 않은 한국어 조사도 단어의 일부가 됩니다. 실행 기록에서 `SEARCH feature`가 병합 커밋을 찾지 않는 것도, 병합 메시지의 단어가 따옴표까지 포함한 `'feature'`이기 때문입니다.
- 따옴표 안에 같은 종류의 따옴표를 넣을 수 없습니다. `COMMIT Don't`는 `Invalid args`이고, `COMMIT "Don't"`처럼 써야 합니다.
- 해시는 sha1의 앞 6글자(약 1,677만 가지)입니다. 한 번 실행하는 동안의 중복은 막지만, 전체 해시를 입력해야 하며 앞부분만으로는 찾지 못합니다.
- `DIFF`는 UTF-8 텍스트 파일만 읽고, 큰 파일은 메모리를 많이 씁니다. 줄 끝의 줄바꿈 차이는 비교하지 않습니다.
- `LOG`는 매번 모든 커밋을 출력합니다.
