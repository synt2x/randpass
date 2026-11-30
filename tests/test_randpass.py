"""Tests for the randpass command line utility."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "randpass.py"

sys.path.insert(0, str(ROOT))

import randpass  # noqa: E402


def run_cli(*args: str, stdin: str | None = None) -> subprocess.CompletedProcess[str]:
    """Run randpass.py in a subprocess."""
    kwargs: dict[str, object] = {
        "capture_output": True,
        "text": True,
        "check": False,
        "timeout": 10,
    }
    if stdin is None:
        kwargs["stdin"] = subprocess.DEVNULL
    else:
        kwargs["input"] = stdin

    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        **kwargs,
    )


def test_default_password_has_length_and_all_classes() -> None:
    result = run_cli()

    assert result.returncode == 0
    password = result.stdout.strip()
    assert len(password) == 20
    assert any(char in randpass.LOWERCASE for char in password)
    assert any(char in randpass.UPPERCASE for char in password)
    assert any(char in randpass.DIGITS for char in password)
    assert any(char in randpass.SYMBOLS for char in password)


def test_no_symbols_returns_alphanumeric_password() -> None:
    result = run_cli("32", "--no-symbols")

    assert result.returncode == 0
    password = result.stdout.strip()
    assert len(password) == 32
    assert password.isalnum()
    assert any(char in randpass.LOWERCASE for char in password)
    assert any(char in randpass.UPPERCASE for char in password)
    assert any(char in randpass.DIGITS for char in password)


def test_pin_is_numeric_without_leading_zero() -> None:
    for _ in range(25):
        result = run_cli("--pin", "6")

        assert result.returncode == 0
        pin = result.stdout.strip()
        assert len(pin) == 6
        assert pin.isdigit()
        assert pin[0] != "0"


def test_default_pin_length_is_four() -> None:
    result = run_cli("--pin")

    assert result.returncode == 0
    pin = result.stdout.strip()
    assert len(pin) == 4
    assert pin.isdigit()
    assert pin[0] != "0"


def test_words_produces_requested_words() -> None:
    result = run_cli("--words", "4")

    assert result.returncode == 0
    words = result.stdout.strip().split("-")
    assert len(words) == 4
    assert all(word in randpass.WORDS for word in words)


def test_count_prints_multiple_passwords() -> None:
    result = run_cli("8", "--count", "5")

    assert result.returncode == 0
    lines = result.stdout.splitlines()
    assert len(lines) == 5
    assert all(len(line) == 8 for line in lines)
    assert len(set(lines)) == 5


def test_stdin_can_supply_lengths() -> None:
    result = run_cli(stdin="8\n12\n")

    assert result.returncode == 0
    lines = result.stdout.splitlines()
    assert [len(line) for line in lines] == [8, 12]


def test_stdin_rejects_non_numeric_input() -> None:
    result = run_cli(stdin="eight\n")

    assert result.returncode == 2
    assert "not a valid length" in result.stderr
    assert result.stdout == ""


def test_length_below_four_exits_two() -> None:
    result = run_cli("3")

    assert result.returncode == 2
    assert "at least 4" in result.stderr
    assert result.stdout == ""


def test_pin_length_below_four_exits_two() -> None:
    result = run_cli("--pin", "3")

    assert result.returncode == 2
    assert "at least 4" in result.stderr


def test_zero_count_exits_two() -> None:
    result = run_cli("--count", "0")

    assert result.returncode == 2
    assert "--count" in result.stderr


def test_zero_words_exits_two() -> None:
    result = run_cli("--words", "0")

    assert result.returncode == 2
    assert "--words" in result.stderr


def test_pin_and_words_conflict() -> None:
    result = run_cli("--pin", "--words", "3")

    assert result.returncode == 2
    assert "cannot be combined" in result.stderr


def test_length_and_words_conflict() -> None:
    result = run_cli("20", "--words", "3")

    assert result.returncode == 2
    assert "cannot be combined" in result.stderr


def test_word_list_is_256_unique_lowercase_words() -> None:
    assert len(randpass.WORDS) == 256
    assert len(set(randpass.WORDS)) == 256
    assert all(word.isalpha() and word.islower() for word in randpass.WORDS)


def test_password_classes_are_guaranteed_for_minimal_length() -> None:
    for _ in range(25):
        password = randpass.generate_password(4)

        assert len(password) == 4
        assert any(char in randpass.LOWERCASE for char in password)
        assert any(char in randpass.UPPERCASE for char in password)
        assert any(char in randpass.DIGITS for char in password)
        assert any(char in randpass.SYMBOLS for char in password)


def test_version_prints_version() -> None:
    result = run_cli("--version")

    assert result.returncode == 0
    assert result.stdout.strip() == f"randpass {randpass.__version__}"


def test_help_lists_main_options() -> None:
    result = run_cli("--help")

    assert result.returncode == 0
    assert "usage: randpass" in result.stdout
    assert "--no-symbols" in result.stdout
    assert "--pin" in result.stdout
    assert "--words" in result.stdout
    assert "--count" in result.stdout
