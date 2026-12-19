"""Read-only audit of abandoned FOQ-6 recovery temporary files.

Candidates are reported for operator review only. This module never deletes,
renames, opens, or modifies candidate files.
"""
from __future__ import annotations

import re
import time
from pathlib import Path

_TEMP_NAME = re.compile(r"^\..+\.[A-Za-z0-9_-]+\.(tmp|restore)$")


def find_recovery_temp_candidates(
    directory: str | Path,
    *,
    now: float | None = None,
    minimum_age_seconds: int = 3600,
) -> list[dict]:
    """List old files matching FOQ-6's private backup/restore temp naming.

    A candidate is not proof of abandonment: callers must ensure no FOQ-6
    process is active before any manual cleanup. No cleanup is performed here.
    """
    if minimum_age_seconds < 0:
        raise ValueError("minimum_age_seconds must be non-negative")
    root = Path(directory).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        return []
    current_time = time.time() if now is None else float(now)
    results = []
    for path in root.iterdir():
        if not _TEMP_NAME.fullmatch(path.name):
            continue
        try:
            if path.is_symlink() or not path.is_file():
                continue
            stat = path.stat()
        except OSError:
            continue
        age = max(0.0, current_time - stat.st_mtime)
        if age < minimum_age_seconds:
            continue
        suffix = path.suffix
        results.append({
            "path": str(path),
            "kind": "backup_temp" if suffix == ".tmp" else "restore_temp",
            "size_bytes": stat.st_size,
            "age_seconds": int(age),
            "state": "REVIEW_ONLY",
            "automatic_cleanup": False,
        })
    return sorted(results, key=lambda item: item["path"].casefold())
