"""Entry screen for selecting CSV file."""

from textual.screen import Screen
from textual.widgets import Button, Label
from textual.containers import Center, Middle


class EntryScreen(Screen):
    """Entry screen with file selection."""

    def compose(self):
        """Create child widgets."""
        with Center():
            with Middle():
                yield Label("Interactive CSV Analysis Tool", id="title")
                yield Button("Select file...", id="select-file", variant="primary")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press."""
        if event.button.id == "select-file":
            self.app.push_screen("file_picker")
