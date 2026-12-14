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
        path = argv[1] if len(argv) > 1 else "~"
        path = os.path.expanduser(path)

        try:
            os.chdir(path)

        except FileNotFoundError:
            print(f"nexus: cd: {path}: No such file or directory")
        except NotADirectoryError:
            print(f"nexus: cd: {path}: Not a directory")
        except PermissionError:
            print(f"nexus: cd: {path}: Permission denied")
            
        return

    if argv[0] == "pwd":
        print(os.getcwd())
        return
    if argv[0] == "echo":
        print(" ".join(argv[1:]))
        return

    if argv[0] == "help":
        print("""
Nexus Shell - Built in commands

cd [directory]  Change the current directory
pwd             Print the current directory
echo [text]     Display text
help            Shows this help message
exit            Exit Nexus Shell
        """)

    try:
        subprocess.run(argv)
    except FileNotFoundError:
        print(f"nexus: command not found: {argv[0]}", file=sys.stderr)

def repl(source=None) -> None:
    while True:
        try:
            if source:
                line = source.readline()
                if not line:
                    break
                print(f"nexus $ {line.rstrip()}")
            else:
                line = input("nexus $ ")

        except EOFError:
            print()
            break

        try:
            run_line(line)
        except SystemExit:
            break
        except OSError as e:
            print(f"nexus: {e}", file=sys.stderr)

def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    if len(sys.argv) > 1:
        with open(sys.argv[1], encoding="utf-8") as f:
            repl(f)
    else:
        repl()

if __name__ == "__main__":
    main()