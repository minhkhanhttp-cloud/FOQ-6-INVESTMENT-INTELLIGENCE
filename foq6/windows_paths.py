"""Canonical filesystem path checks for Windows backup safety.

Path.resolve(strict=False) follows existing symlink/junction components while
allowing the final destination to be new. This is a guard, not a security
boundary against a concurrently replaced parent directory.
"""
from __future__ import annotations

import os
from pathlib import Path


def canonical_path(path: str | Path) -> Path:
    """Return an absolute, normalized path with existing links resolved."""
    expanded = Path(path).expanduser()
    return Path(os.path.realpath(os.path.abspath(expanded)))


def is_within(candidate: str | Path, directory: str | Path) -> bool:
    candidate_text = os.path.normcase(str(canonical_path(candidate)))
    directory_text = os.path.normcase(str(canonical_path(directory)))
    try:
        return os.path.commonpath((candidate_text, directory_text)) == directory_text
    except ValueError:
        # Different Windows drives cannot be nested.
        return False


def validate_backup_destination(
    backup: str | Path,
    *,
    repository: str | Path,
    data_directory: str | Path,
    database: str | Path,
) -> dict:
    """Reject a backup path that resolves into code or live-data storage."""
    backup_path = canonical_path(backup)
    repository_path = canonical_path(repository)
    data_path = canonical_path(data_directory)
    database_path = canonical_path(database)

    if os.path.normcase(str(backup_path)) == os.path.normcase(str(database_path)):
        raise ValueError("Backup destination must differ from the live database.")
    if is_within(backup_path, repository_path):
        raise ValueError(
            "Backup destination resolves inside the repository (including symlink/junction paths)."
        )
    if is_within(backup_path, data_path):
        raise ValueError(
            "Backup destination resolves inside the live data directory (including symlink/junction paths)."
        )
    return {
        "valid": True,
        "backup_path": str(backup_path),
        "repository_path": str(repository_path),
        "data_directory": str(data_path),
        "database_path": str(database_path),
        "path_resolution": "REALPATH_EXISTING_LINKS_RESOLVED",
    }
