import os
import shlex
import subprocess
import sys

def run_line(line: str) -> None:
    argv = shlex.split(line, posix=True)
    if not argv:
        return

    if argv[0] == "exit":
        raise SystemExit(0)

    if argv[0] == "cd":
        os.chdir(argv[1] if len(argv) > 1 else os.path.expanduser("~"))
        return

    if argv[0] == "pwd":
        print(os.getcwd())
        return
    if argv[0] == "echo":
        print(" ".join(argv[1:]))
        return

    try:
        subprocess.run(argv)
    except FileNotFoundError:
        print(f"nexus: command not found: {argv[0]}", file=sys.stderr)

def repl(source=None) -> None:
    while True:
        try:
            line = input("nexus $ ")
        except EOFError:
            print()
            break
        try:
            run_line(line)
        except SystemExit:
            break

def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            repl(f)
    else:
        repl()

if __name__ == "__main__":
    main()