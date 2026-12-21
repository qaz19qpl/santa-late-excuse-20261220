"""Write Santa's excuse for a late Christmas delivery to /output/entry.txt."""

import contextlib
import os
import tempfile
from pathlib import Path


EXCUSE = (
    "Sorry I'm late, love \u2014 a raccoon claimed squatter's rights "
    "in your chimney and demanded a present before he'd let me past."
)

OUTPUT_DIR = Path("/output")
OUTPUT_PATH = OUTPUT_DIR / "entry.txt"


def _ensure_output_dir() -> None:
    """Create /output if needed, tolerating a concurrent creator."""
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    except FileExistsError:
        # Another process created it between our check and mkdir.
        if not OUTPUT_DIR.is_dir():
            raise
    if not OUTPUT_DIR.is_dir():
        raise NotADirectoryError(f"{OUTPUT_DIR} exists but is not a directory")
    # Best effort: make the directory traversable/readable.  If we do not
    # own it, chmod may fail even though writing inside still works, so
    # only that failure is swallowed.
    with contextlib.suppress(PermissionError):
        os.chmod(OUTPUT_DIR, 0o755)


def _fsync_dir(path: Path) -> None:
    """Flush directory metadata so the rename survives a crash."""
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        with contextlib.suppress(OSError):
            os.fsync(fd)
    finally:
        os.close(fd)


def main() -> None:
    _ensure_output_dir()

    # Write to a temp file in the same directory, then atomically replace
    # the target, so a reader never sees a half-written entry and a crash
    # mid-write leaves any previous entry intact.
    fd, tmp_name = tempfile.mkstemp(
        dir=OUTPUT_DIR, prefix=".entry-", suffix=".tmp"
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(EXCUSE + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        # Set permissions before the rename so the visible file is never
        # briefly private (mkstemp creates it 0o600).
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, OUTPUT_PATH)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            tmp_path.unlink()
        raise

    # Re-assert permissions in case a restrictive umask or filesystem
    # altered them, then persist the rename itself.
    with contextlib.suppress(PermissionError):
        os.chmod(OUTPUT_PATH, 0o644)
    _fsync_dir(OUTPUT_DIR)


if __name__ == "__main__":
    main()
