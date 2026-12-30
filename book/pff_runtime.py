"""Resolve the book's local data without an implicit network fallback."""

from pathlib import Path


def book_root(start: str | Path | None = None) -> Path:
    location = Path.cwd() if start is None else Path(start)
    location = location.resolve()
    if location.is_file():
        location = location.parent
    for candidate in (location, *location.parents):
        if (candidate / 'pff_runtime.py').is_file() and (candidate / 'data').is_dir():
            return candidate
    raise FileNotFoundError('Open the notebook from book/ or one of its subfolders.')


def data_path(name: str, start: str | Path | None = None) -> Path:
    if Path(name).name != name or name in ('', '.', '..'):
        raise ValueError('A dataset name must be a single filename.')
    result = book_root(start) / 'data' / name
    if not result.is_file():
        raise FileNotFoundError(f'The local book dataset is missing: {result}')
    return result

