#!/usr/bin/env python3
"""parlioSDR pin planner.

    python3 pinplanner.py                    start the GUI
    python3 pinplanner.py --check NAME       check a project
    python3 pinplanner.py --generate NAME    write board.h and sdkconfig.defaults of a project
"""
import argparse
import sys
from pathlib import Path

from model import Repo


def main():
    ap = argparse.ArgumentParser(description="parlioSDR pin planner")
    ap.add_argument("--root", default=Path(__file__).resolve().parents[2], help="parlioSDR directory")
    ap.add_argument("--check", metavar="NAME")
    ap.add_argument("--generate", metavar="NAME")
    args = ap.parse_args()
    repo = Repo(args.root)
    name = args.check or args.generate
    if not name:
        try:
            from gui import run
        except ImportError as e:
            sys.exit(f"{e}\nInstall Qt for Python with:  pip install PySide6")
        return run(repo)
    try:
        prj = repo.load_project(name)
        issues = repo.validate(prj)
        for level, _, text in issues:
            print(f"{level}: {text}")
        if args.generate:
            d = repo.generate(prj)
            print(f"written: {d}\nbuild:   {repo.build_command(prj)}")
        return 1 if any(i[0] == "error" for i in issues) else 0
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
