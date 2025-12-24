"""Main entry point for the Interactive CSV Analysis Tool."""

from pathlib import Path
from textual.app import App
from textual.binding import Binding


from interactive_csv.screens.file_picker_screen import create_file_picker
from interactive_csv.screens.sql_screen import SQLScreen
from interactive_csv.screens.agent_screen import AgentScreen
from interactive_csv.services.data_service import DataQueryService, DuckDBService
from interactive_csv.services.llm_service import LLMServiceInterface, OllamaService


class InteractiveCSVApp(App):
    """Main application class for Interactive CSV Analysis Tool."""

    BINDINGS = [
        Binding("q", "quit_app", "Quit"),
        Binding("f", "open_file_picker", "File Picker"),
    ]

    CSS = """
    #title {
        margin: 2;
        text-style: bold;
        text-align: center;
    }

    #file-input {
        margin: 1;
        width: 60;
    }

    #select-file {
        margin: 1;
    }

    #mode-label {
        margin: 1;
        text-style: bold;
        text-align: center;
    }

    #sql-input {
        margin: 1;
    }

    #agent-input {
        margin: 1;
    }

    #sql-label {
        margin-top: 1;
        margin-left: 1;
        text-align: left;
    }

    #agent-sql-input {
        margin: 1;
    }

    #data-table {
        margin: 1;
        height: 1fr;
    }

    #picker-title {
        margin: 1;
        text-style: bold;
        text-align: center;
    }

    Label {
        text-align: center;
    }
    """

    def __init__(self, data_service: DataQueryService, llm_service: LLMServiceInterface):
        """Initialize the application."""
        super().__init__()
        self.data_service = data_service

        # Load Gemma model
        self.llm_service = llm_service
        if not self.llm_service.is_available():
            raise Exception("Gemma LLM service is not available")

    def compose(self):
        """Create child widgets for the app."""
        yield from []

    def on_mount(self) -> None:
        """Called when app starts."""
        self.push_screen(create_file_picker(), callback=self._on_file_picked)

    def _on_file_picked(self, result: Path | None) -> None:
        """Handle file picker result."""
        if result:
            self._load_file_from_entry(result)

    def _load_file_from_entry(self, file_path: Path) -> None:
        """Load CSV file from entry screen (called from entry screen)."""
        try:
            self.data_service.load_csv(str(file_path.absolute()))
            # rows, cols = self.data_service.get_shape() 
            self.notify(f"Loaded {file_path.name}: ", severity="information")
            # According to architecture, go to Agent screen first
            self.push_screen(AgentScreen(self.data_service, self.llm_service))
        except Exception as e:
            self.notify(f"Error loading file: {str(e)}", severity="error")

    def action_open_file_picker(self) -> None:
        """Open file picker dialog."""
        self.push_screen(create_file_picker(), callback=self._on_file_picked)

    def action_quit_app(self) -> None:
        """Quit the application."""
        self.exit()


def main():
    """Run the application."""
    data_service = DuckDBService()
    try:
        llm_service = OllamaService()
        app = InteractiveCSVApp(data_service=data_service, llm_service=llm_service)
        app.run()
    except Exception as e:
        print(f"Error: {str(e)}")
        data_service.close()


if __name__ == "__main__":
    main()
