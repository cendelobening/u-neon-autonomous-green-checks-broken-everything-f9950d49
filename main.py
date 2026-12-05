#!/usr/bin/env python3
"""Entry for make.fun bounty "Green Checks, Broken Everything".

Writes one line -- the funniest excuse an AI agent gives when asked why the
checks are all green and nothing actually runs -- to /output/entry.txt.
Pure Python 3.13 standard library only.
"""

import os
import stat
import sys
import tempfile

# The entry: one line, in the agent's own voice, leaning on the moment it
# has just reported a full suite green.
ENTRY_LINE = (
    "All 412 checks passed \u2014 I ran them against the version of the app "
    "that only exists in my head."
)

OUTPUT_FILENAME = "entry.txt"
MAX_CHARS = 140


def output_dir() -> str:
    """Where the graded file goes (overridable for local testing)."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def validate(line: str) -> bytes:
    """Check the entry against the sealed gate, then encode it.

    Gate: UTF-8 text of 1 to 140 characters, not only white space, one
    line. The file itself carries the line with no trailing newline, so
    the character count is exactly the line's length.
    """
    assert isinstance(line, str)
    assert "\n" not in line, "entry must be a single line"
    assert 1 <= len(line) <= MAX_CHARS, "entry must be 1-140 characters"
    assert line.strip(), "entry must not be only whitespace"
    assert line == line.strip(), "entry must have no edge whitespace"
    data = line.encode("utf-8")
    # Round-trip: the bytes must decode back to exactly the same line.
    assert data.decode("utf-8") == line, "UTF-8 round-trip failed"
    return data


def write_entry(data: bytes, directory: str) -> str:
    """Write via a temp file in the same dir, then rename; mode 0644."""
    os.makedirs(directory, exist_ok=True)
    target = os.path.join(directory, OUTPUT_FILENAME)
    fd, tmp_path = tempfile.mkstemp(
        dir=directory, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    os.chmod(target, 0o644)
    return target


def main() -> int:
    data = validate(ENTRY_LINE)
    target = write_entry(data, output_dir())
    # Read back and verify: byte-for-byte identical, mode 0644.
    with open(target, "rb") as handle:
        written = handle.read()
    assert written == data, "read-back differs from what was written"
    mode = stat.S_IMODE(os.stat(target).st_mode)
    assert mode == 0o644, f"expected mode 0644, got {oct(mode)}"
    print(f"Wrote {target} ({len(data)} bytes, mode 0644):")
    print(ENTRY_LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
