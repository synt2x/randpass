#!/usr/bin/env python3
"""randpass: generate secure random passwords and passphrases."""

from __future__ import annotations

import argparse
import secrets
import string
import sys
from collections.abc import Sequence

__version__ = "0.1.0"

LOWERCASE = string.ascii_lowercase
UPPERCASE = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?/"

MIN_LENGTH = 4
DEFAULT_LENGTH = 20
DEFAULT_PIN_LENGTH = 4

# Exactly 256 short English words: 8 bits of entropy per word.
WORDS: tuple[str, ...] = (
    "able", "acorn", "actor", "adapt", "adult", "after", "agent", "agree",
    "alarm", "album", "alert", "alien", "alive", "allow", "alone", "amber",
    "amount", "anchor", "angel", "angle", "ankle", "apple", "april", "arch",
    "arena", "argue", "armor", "arrow", "asset", "atlas", "audio", "august",
    "author", "autumn", "avoid", "awake", "award", "bacon", "badge", "bagel",
    "baker", "bamboo", "banjo", "barn", "basil", "basin", "batch", "beach",
    "beam", "bean", "bear", "beard", "beast", "beaver", "begin", "bell",
    "belt", "bench", "berry", "bike", "bird", "birth", "bison", "blade",
    "blank", "blaze", "blend", "bless", "block", "bloom", "blue", "board",
    "boat", "bonus", "book", "boost", "booth", "border", "bottle", "brain",
    "branch", "brave", "bread", "breeze", "brick", "bridge", "brief", "bring",
    "brisk", "broad", "bronze", "brook", "brown", "brush", "bubble", "bucket",
    "budget", "buffalo", "build", "bulb", "bunny", "butter", "button", "cabin",
    "cable", "cactus", "camel", "camera", "camp", "canal", "candle", "candy",
    "canoe", "canvas", "canyon", "cape", "cargo", "carpet", "carrot", "castle",
    "cave", "cedar", "chain", "chair", "chalk", "change", "charm", "chart",
    "chase", "cheese", "chef", "cherry", "chess", "chest", "chicken", "chief",
    "child", "chime", "chip", "choir", "chord", "circle", "circus", "city",
    "clam", "clamp", "clay", "clean", "clear", "clerk", "click", "cliff",
    "climb", "clock", "close", "cloth", "cloud", "clover", "clown", "club",
    "coach", "coast", "coat", "cocoa", "coffee", "coin", "cold", "collar",
    "colony", "color", "comet", "comic", "compass", "cone", "cook", "copper",
    "coral", "cork", "corn", "corner", "cotton", "couch", "count", "country",
    "couple", "course", "cousin", "cover", "coyote", "crab", "craft", "crane",
    "crash", "crate", "crawl", "crayon", "cream", "creek", "cricket", "crimson",
    "crop", "cross", "crowd", "crown", "cube", "cup", "curb", "cure",
    "curl", "current", "curve", "cushion", "cycle", "daisy", "dance", "danger",
    "dart", "dash", "dawn", "deal", "deer", "delay", "denim", "dentist",
    "desert", "design", "desk", "detail", "device", "diamond", "diary", "dice",
    "digit", "dime", "dinner", "direct", "dirt", "dish", "dive", "dock",
    "doctor", "dolphin", "dome", "donkey", "donut", "door", "double", "dove",
    "draft", "dragon", "drain", "drama", "dream", "dress", "drift", "drill",
)


class UsageError(Exception):
    """A user-facing command line error."""


def shuffle(items: list[str]) -> None:
    """Shuffle a list in place with Fisher-Yates and secrets.randbelow."""
    for index in range(len(items) - 1, 0, -1):
        other = secrets.randbelow(index + 1)
        items[index], items[other] = items[other], items[index]


def generate_password(length: int, include_symbols: bool = True) -> str:
    """Return a random password with one character from each class if possible."""
    if length < 1:
        raise ValueError("length must be positive")

    classes = [LOWERCASE, UPPERCASE, DIGITS]
    if include_symbols:
        classes.append(SYMBOLS)

    required = classes[: min(length, len(classes))]
    characters = [secrets.choice(alphabet) for alphabet in required]

    pool = "".join(classes)
    remaining = length - len(characters)
    characters.extend(secrets.choice(pool) for _ in range(remaining))

    shuffle(characters)
    return "".join(characters)


def generate_pin(length: int) -> str:
    """Return a numeric PIN that never starts with zero."""
    if length < 1:
        raise ValueError("length must be positive")

    first = secrets.choice("123456789")
    rest = [secrets.choice(DIGITS) for _ in range(length - 1)]
    return first + "".join(rest)


def generate_passphrase(word_count: int) -> str:
    """Return word_count random dictionary words joined by hyphens."""
    if word_count < 1:
        raise ValueError("word_count must be positive")

    return "-".join(secrets.choice(WORDS) for _ in range(word_count))


def build_parser() -> argparse.ArgumentParser:
    """Create the command line parser."""
    parser = argparse.ArgumentParser(
        prog="randpass",
        description="Generate secure random passwords and passphrases.",
        epilog=(
            "examples:\n"
            "  randpass                  # 20-character password\n"
            "  randpass 32 --no-symbols  # letters and digits only\n"
            "  randpass --pin 6          # 6-digit PIN\n"
            "  randpass --pin            # 4-digit PIN\n"
            "  randpass --words 4        # 4-word passphrase\n"
            "  randpass --words 3 --count 5\n"
            "\n"
            "If N is omitted and stdin is piped, lengths are read from stdin."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "n",
        nargs="?",
        type=int,
        default=None,
        metavar="N",
        help="password length (default: 20; 4 with --pin)",
    )
    parser.add_argument(
        "--no-symbols",
        action="store_true",
        help="use letters and digits only",
    )
    parser.add_argument(
        "--pin",
        action="store_true",
        help="generate a numeric PIN without a leading zero",
    )
    parser.add_argument(
        "--words",
        type=int,
        default=None,
        metavar="K",
        help="generate a passphrase of K built-in words",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=1,
        metavar="M",
        help="print M passwords (default: 1)",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def read_stdin_lengths() -> list[int]:
    """Read whitespace-separated lengths from piped stdin."""
    if sys.stdin is None or sys.stdin.isatty():
        return []

    try:
        raw = sys.stdin.read()
    except (OSError, ValueError):
        return []

    lengths: list[int] = []
    for token in raw.split():
        try:
            lengths.append(int(token))
        except ValueError as exc:
            raise UsageError(f"stdin: {token!r} is not a valid length") from exc
    return lengths


def resolve_lengths(args: argparse.Namespace) -> list[int]:
    """Return one or more password lengths and validate them."""
    if args.n is None:
        lengths = read_stdin_lengths()
        if not lengths:
            default = DEFAULT_PIN_LENGTH if args.pin else DEFAULT_LENGTH
            lengths = [default]
    else:
        lengths = [args.n]

    for length in lengths:
        if length < MIN_LENGTH:
            raise UsageError(
                f"length must be at least {MIN_LENGTH} (got {length})"
            )
    return lengths


def generate_output(args: argparse.Namespace) -> list[str]:
    """Validate options and generate all requested passwords."""
    if args.count < 1:
        raise UsageError("--count must be at least 1")

    if args.words is not None:
        if args.n is not None:
            raise UsageError("N cannot be combined with --words")
        if args.pin:
            raise UsageError("--pin cannot be combined with --words")
        if args.words < 1:
            raise UsageError("--words must be at least 1")
        return [generate_passphrase(args.words) for _ in range(args.count)]

    lengths = resolve_lengths(args)
    passwords: list[str] = []
    for length in lengths:
        for _ in range(args.count):
            if args.pin:
                passwords.append(generate_pin(length))
            else:
                include_symbols = not args.no_symbols
                passwords.append(generate_password(length, include_symbols))
    return passwords


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line interface and return an exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        passwords = generate_output(args)
    except UsageError as exc:
        print(f"randpass: error: {exc}", file=sys.stderr)
        return 2

    for password in passwords:
        print(password)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
