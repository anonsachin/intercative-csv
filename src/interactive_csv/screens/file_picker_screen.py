"""File picker screen for selecting CSV files."""

from pathlib import Path
from textual_fspicker import FileOpen, Filters


# FileOpen is already a modal screen that returns Path | None
# We just need to create an instance with the right filters
def create_file_picker() -> FileOpen:
    """Create and return a FileOpen picker configured for CSV files."""
    return FileOpen(
        path=Path.home(),
        filters=Filters(
            ("CSV files", lambda p: p.suffix.lower() == ".csv"),
            ("All files", lambda _: True),
        ),
    )
