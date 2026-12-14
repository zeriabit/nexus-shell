import os
import shlex
import subprocess
import sys
import readline
import atexit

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
        return

    try:
        subprocess.run(argv)
    except FileNotFoundError:
        print(f"nexus: command not found: {argv[0]}", file=sys.stderr)

def completer(text, state):
    options = []

    if " " not in readline.get_line_buffer():
        for directory in os.environ.get("PATH", "").split(os.pathsep):
            directory = directory or "."

            try:
                for file in os.listdir(directory):
                    path = os.path.join(directory, file)

                    if (
                        file.startswith(text)
                        and os.path.isfile(path)
                        and os.access(path, os.X_OK)
                    ):
                        options.append(file)

            except (PermissionError, FileNotFoundError, NotADirectoryError):
                continue

    else:
        directory, partial = os.path.split(text)
        search_directory = directory or "."

        try:
            options = [
                os.path.join(directory, file) if directory else file
                for file in os.listdir(search_directory)
                if file.startswith(partial)
            ]
        except (PermissionError, FileNotFoundError, NotADirectoryError):
            pass

    options = sorted(set(options))

    return options[state] if state < len(options) else None

def setup_readline() -> None:
    history_path = os.path.expanduser("~/.nexus_history")

    readline.set_history_length(1000)

    try:
        readline.read_history_file(history_path)

    except FileNotFoundError:
        pass

    readline.set_completer(completer)
    readline.parse_and_bind("tab: complete")
    readline.parse_and_bind("set show-all-if-ambiguous on")

    atexit.register(readline.write_history_file, history_path)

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
        setup_readline()
        repl()

if __name__ == "__main__":
    main()