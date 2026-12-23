"""python main.py 로 실행하는 Mini Git REPL의 시작점."""

from cli import execute
from repository import Repository

PROMPT = "mini-git> "


def main() -> None:
    # 저장소는 메모리에만 있다. 프로그램을 끄면 사라진다.
    repo = Repository()
    # 한 줄 읽기 → 실행 → 출력을 끝낼 때까지 반복한다.
    while True:
        try:
            output = execute(repo, input(PROMPT))
            if output is None:  # exit 또는 quit
                break
            if output:
                print(output)
        except (EOFError, KeyboardInterrupt):  # Ctrl-D, Ctrl-C
            print()
            break
        except UnicodeError:  # 터미널 인코딩과 맞지 않는 글자
            print("Invalid args")


if __name__ == "__main__":
    main()
