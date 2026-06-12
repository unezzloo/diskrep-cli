'''Disk usage collection helpers for the diskrep CLI.'''

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from pathlib import Path

REPORT_SCHEMA = {
    '$schema': 'https://json-schema.org/draft/2020-12/schema',
    'title': 'diskrep report',
    'type': 'object',
    'required': ['root', 'min_bytes', 'entries'],
    'additionalProperties': False,
    'properties': {
        'root': {'type': 'string'},
        'min_bytes': {'type': 'integer', 'minimum': 0},
        'entries': {
            'type': 'array',
            'items': {
                'type': 'object',
                'required': ['path', 'bytes', 'files'],
                'additionalProperties': False,
                'properties': {
                    'path': {'type': 'string'},
                    'bytes': {'type': 'integer', 'minimum': 0},
                    'files': {'type': 'integer', 'minimum': 0},
                },
            },
        },
    },
}


@dataclass(frozen=True)
class DirectoryUsage:
    path: str
    bytes: int
    files: int

    def as_dict(self) -> dict[str, object]:
        return {'path': self.path, 'bytes': self.bytes, 'files': self.files}


def _regular_file_size(path: Path) -> int | None:
    if path.is_symlink():
        return None
    try:
        info = path.stat()
    except OSError:
        return None
    if not stat.S_ISREG(info.st_mode):
        return None
    return info.st_size


def directory_usage(path: Path) -> DirectoryUsage:
    total = 0
    files = 0
    for base, dirnames, filenames in os.walk(path, followlinks=False):
        base_path = Path(base)
        dirnames[:] = [name for name in dirnames if not (base_path / name).is_symlink()]
        for name in filenames:
            size = _regular_file_size(base_path / name)
            if size is None:
                continue
            total += size
            files += 1
    return DirectoryUsage(path=str(path), bytes=total, files=files)


def collect_report(root: Path, top: int = 15, min_bytes: int = 0) -> dict[str, object]:
    if top < 1:
        raise ValueError('top must be at least 1')
    if min_bytes < 0:
        raise ValueError('min_bytes must not be negative')
    entries = []
    for child in sorted(root.iterdir(), key=lambda item: item.name):
        if child.is_symlink() or not child.is_dir():
            continue
        usage = directory_usage(child)
        if usage.bytes >= min_bytes:
            entries.append(usage)
    entries.sort(key=lambda item: (-item.bytes, item.path))
    selected = entries[:top]
    return {
        'root': str(root),
        'min_bytes': min_bytes,
        'entries': [item.as_dict() for item in selected],
    }
