"""Entry screen for selecting CSV file."""

from pathlib import Path
from textual.screen import Screen
from textual.widgets import Input, Label, Footer
from textual.containers import Center, Middle, Vertical
from textual.binding import Binding
from textual.suggester import SuggestFromList


class EntryScreen(Screen):
    """Entry screen with file selection."""

    BINDINGS = [
        Binding("i", "focus_input", "Enter File Path"),
        Binding("escape", "exit_or_blur", "Exit"),
    ]

    def __init__(self):
        """Initialize entry screen."""
        super().__init__()
        self.input_focused = False

        # Common file locations to suggest
        self.suggestions = [
            str(Path.home()),
            str(Path.home() / "Desktop"),
            str(Path.home() / "Documents"),
            str(Path.home() / "Downloads"),
            str(Path.cwd()),
            "~/",
            "~/Desktop/",
            "~/Documents/",
            "~/Downloads/",
        ]

    def compose(self):
        """Create child widgets."""
        with Center():
            with Middle():
                with Vertical():
                    yield Label("Interactive CSV Analysis Tool", id="title")
                    yield Input(
                        placeholder="Select file...",
                        id="file-input",
                        suggester=SuggestFromList(self.suggestions, case_sensitive=False)
                    )
        yield Footer()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle file path submission."""
        file_path_str = event.value.strip()
        if not file_path_str:
            return

        file_path = Path(file_path_str).expanduser()

        if not file_path.exists():
            self.notify(f"File not found: {file_path}", severity="error")
            return

        if not file_path.is_file():
            self.notify(f"Not a file: {file_path}", severity="error")
            return

        if file_path.suffix.lower() != ".csv":
            self.notify("Please select a CSV file", severity="warning")
            return

        # Load the file and transition to SQL screen
        self.app._load_file_from_entry(file_path)

    def action_focus_input(self) -> None:
        """Focus the input field."""
        if not self.input_focused:
            input_widget = self.query_one(Input)
            input_widget.focus()
            self.input_focused = True

    def action_exit_or_blur(self) -> None:
        """Exit input mode or exit application."""
        if self.input_focused:
            # If input is focused, blur it
            self.focus_next()
            self.input_focused = False
        else:
            # If not typing, exit the application
            self.app.exit()

    def on_input_changed(self, event: Input.Changed) -> None:
        """Track when input gets focus."""
        self.input_focused = event.input.has_focus
