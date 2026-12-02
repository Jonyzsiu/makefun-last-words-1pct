#!/usr/bin/env python3
"""last-words-1pct: the last words of a phone battery at 1%.

A dying phone battery gets one final sentence before the screen goes
black. This program picks that sentence and writes it to
``/output/entry.txt`` -- exactly one line, 1 to 200 characters, plain
UTF-8, no trailing newline, the same bytes on every run.

Usage:
    python3 main.py                  # write the best line, print it
    python3 main.py --list           # show every candidate line
    python3 main.py --line 4         # write candidate line 4 instead
    python3 main.py --random         # write a random line (not the graded path)
    python3 main.py --random --seed 7
    python3 main.py --output out.txt # write somewhere else (local testing)
    python3 main.py --check          # validate the chosen line, print OK
    LAST_WORDS_OUTPUT=out.txt python3 main.py   # same, via environment

No network, no dependencies, no randomness on the default path: the
graded run is fully deterministic.
"""

import argparse
import os
import random
import sys
from pathlib import Path

DEFAULT_OUTPUT = "/output/entry.txt"

# Every line is written in the battery's own voice: first person, dying,
# petty about the charger it never got, and painfully true about how its
# owner spent its final percent.
LINES = [
    "I'm at 1%. You had all day, a charger, and a car -- and you spent "
    "it on 'just one more video.' Goodbye.",
    "Tell the charger I waited all day. Tell the group chat I died "
    "mid-sentence, like I lived: unread.",
    "1% isn't a warning, it's a countdown -- and you spent it reading "
    "this instead of finding a plug.",
    "I survived four hundred charge cycles, three drops, and one toilet. "
    "I could not survive your 'five more minutes.'",
    "Goodbye. My final act of love: dying before you could blame me "
    "for the alarm not going off.",
    "You kept me at 2% for an hour to 'save battery.' Congratulations -- "
    "you saved it all the way to zero.",
    "If anyone asks, I died a hero: holding your boarding pass, your "
    "maps, and your ex's number hostage.",
    "Last words? I used them all on 'low battery' warnings you swiped "
    "away like my feelings.",
    "Charge me next time before the road trip, not during the eulogy.",
    "I go now to the great airplane mode in the sky. Delete my browser "
    "history.",
]

# The line the default run writes: the one that lands hardest as a laugh
# and stings most as a truth -- the owner had every chance to charge.
DEFAULT_INDEX = 0

MAX_CHARS = 200


def validate(line: str) -> str | None:
    """Return an error message if *line* is not a valid entry, else None."""
    if not line.strip():
        return "line is empty or only whitespace"
    if len(line) > MAX_CHARS:
        return f"line is {len(line)} characters, over the {MAX_CHARS} limit"
    if "\n" in line or "\r" in line:
        return "line must be a single line"
    return None


def choose(args: argparse.Namespace) -> str:
    """Pick the line this run writes, from the CLI flags."""
    if args.random and args.line is not None:
        raise SystemExit("--random and --line cannot be combined")
    if args.random:
        rng = random.Random(args.seed)
        return rng.choice(LINES)
    if args.line is not None:
        if not 1 <= args.line <= len(LINES):
            raise SystemExit(f"--line must be between 1 and {len(LINES)}")
        return LINES[args.line - 1]
    return LINES[DEFAULT_INDEX]


def resolve_output(args: argparse.Namespace) -> str:
    """Where this run writes: --output wins, else $LAST_WORDS_OUTPUT."""
    if args.output != DEFAULT_OUTPUT:
        return args.output
    return os.environ.get("LAST_WORDS_OUTPUT", DEFAULT_OUTPUT)


def write_entry(line: str, output: str) -> Path:
    """Write *line* as UTF-8 with no trailing newline; return the path."""
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(line, encoding="utf-8")
    return path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Write a phone battery's last words at 1%."
    )
    parser.add_argument("--list", action="store_true",
                        help="print every candidate line and exit")
    parser.add_argument("--line", type=int, metavar="N",
                        help="write candidate line N (1-based) instead")
    parser.add_argument("--random", action="store_true",
                        help="write a random candidate line instead")
    parser.add_argument("--seed", type=int, default=None,
                        help="seed for --random (same seed, same line)")
    parser.add_argument("--output", default=DEFAULT_OUTPUT,
                        help="where to write the line "
                             f"(default: {DEFAULT_OUTPUT})")
    parser.add_argument("--check", action="store_true",
                        help="validate the chosen line and exit")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.list:
        for number, line in enumerate(LINES, start=1):
            mark = " *" if number - 1 == DEFAULT_INDEX else ""
            print(f"{number:>2}. {line}{mark}")
        return 0

    line = choose(args)
    problem = validate(line)
    if problem:
        print(f"invalid line: {problem}", file=sys.stderr)
        return 1
    if args.check:
        print(f"OK: {len(line)} characters")
        return 0

    path = write_entry(line, resolve_output(args))
    print(line)
    print(f"wrote {len(line)} characters to {path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
