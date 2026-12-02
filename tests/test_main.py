"""Tests for main.py: validity, determinism, and the CLI flags.

Run with pytest or plain python:

    python3 -m pytest tests/test_main.py -q
    python3 tests/test_main.py
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import main  # noqa: E402

REPO = Path(__file__).resolve().parent.parent


def run_cli(*args, tmp_path=None):
    cmd = [sys.executable, str(REPO / "main.py"), *args]
    return subprocess.run(cmd, capture_output=True, text=True, cwd=tmp_path)


def test_all_lines_are_valid_entries():
    assert main.LINES, "no candidate lines"
    for line in main.LINES:
        assert main.validate(line) is None, f"invalid line: {line!r}"
        assert 1 <= len(line) <= 200
        assert line == line.strip(), "line has leading/trailing whitespace"


def test_default_line_is_the_strongest_pick():
    line = main.LINES[main.DEFAULT_INDEX]
    assert "1%" in line
    assert "charger" in line.lower()
    assert main.validate(line) is None


def test_default_run_is_deterministic(tmp_path):
    out_a = tmp_path / "a" / "entry.txt"
    out_b = tmp_path / "b" / "entry.txt"
    first = run_cli("--output", str(out_a))
    second = run_cli("--output", str(out_b))
    assert first.returncode == 0 and second.returncode == 0
    assert first.stdout == second.stdout
    assert out_a.read_bytes() == out_b.read_bytes()
    assert out_a.read_text(encoding="utf-8") == main.LINES[main.DEFAULT_INDEX]
    assert not out_a.read_bytes().endswith(b"\n"), "no trailing newline"


def test_list_shows_every_line():
    result = run_cli("--list")
    assert result.returncode == 0
    for line in main.LINES:
        assert line in result.stdout


def test_line_flag_picks_that_line(tmp_path):
    out = tmp_path / "entry.txt"
    result = run_cli("--line", "4", "--output", str(out))
    assert result.returncode == 0
    assert out.read_text(encoding="utf-8") == main.LINES[3]


def test_random_with_seed_is_reproducible(tmp_path):
    out_a = tmp_path / "a.txt"
    out_b = tmp_path / "b.txt"
    run_cli("--random", "--seed", "7", "--output", str(out_a))
    run_cli("--random", "--seed", "7", "--output", str(out_b))
    assert out_a.read_bytes() == out_b.read_bytes()
    assert out_a.read_text(encoding="utf-8") in main.LINES


def test_check_flag_reports_ok():
    result = run_cli("--check")
    assert result.returncode == 0
    assert result.stdout.startswith("OK:")


def test_bad_line_number_fails():
    result = run_cli("--line", "99")
    assert result.returncode != 0


if __name__ == "__main__":
    import tempfile

    failures = []
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        for name, fn in sorted(dict(globals()).items()):
            if not name.startswith("test_"):
                continue
            try:
                if "tmp_path" in fn.__code__.co_varnames:
                    fn(tmp / name)
                else:
                    fn()
            except Exception as exc:  # noqa: BLE001
                failures.append((name, exc))
    if failures:
        for name, exc in failures:
            print(f"FAIL {name}: {exc!r}")
        raise SystemExit(1)
    print("all tests passed")
