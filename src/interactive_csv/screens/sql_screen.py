"""SQL screen for manual SQL queries."""

from textual.screen import Screen
from textual.widgets import Input, DataTable, Label, Footer
from textual.containers import Container, Vertical
from textual.binding import Binding
from interactive_csv.services.data_service import DataQueryService
from interactive_csv.services.llm_service import LLMServiceInterface

class SQLScreen(Screen):
    """SQL query screen."""

    BINDINGS = [
        Binding("tab", "switch_to_agent", "Switch to Agent Mode"),
        Binding("i", "focus_input", "Enter Query"),
        Binding("escape", "blur_input", "Exit Input"),
        Binding("r", "reset_query", "Reset to Original Data"),
    ]

    def __init__(self, data_service: DataQueryService, llm_service: LLMServiceInterface):
        """Initialize SQL screen."""
        super().__init__()
        self.data_service = data_service
        self.llm_service = llm_service
        self.input_focused = False

    def compose(self):
        """Create child widgets."""
        yield Label("SQL MODE", id="mode-label")
        yield Input(placeholder="SQL query...", id="sql-input")
        yield DataTable(id="data-table")
        yield Footer()

    def on_mount(self) -> None:
        """Set up the table when mounted."""
        table = self.query_one(DataTable)
        table.cursor_type = "row"

        if self.data_service :
            self._display_data(self.data_service.get_preview())

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle SQL query submission."""
        query = event.value
        if query and self.data_service:
            try:
                result = self.data_service.query(query)
                self._display_data(result)
                event.input.value = ""
            except Exception as e:
                self.notify(f"Query error: {str(e)}", severity="error")

    def _display_data(self, df) -> None:
        """Display dataframe in the table."""
        table = self.query_one(DataTable)
        table.clear(columns=True)

        if df is None or df.height == 0:
            return

        # Add columns
        columns = df.columns
        for col in columns:
            table.add_column(col, key=col)

        # Add rows
        for row in df.iter_rows():
            table.add_row(*[str(val) for val in row])

    def action_switch_to_agent(self) -> None:
        """Switch to agent mode."""
        if not self.input_focused:
            from interactive_csv.screens.agent_screen import AgentScreen
            self.app.push_screen(AgentScreen(self.data_service, self.llm_service))

    def action_focus_input(self) -> None:
        """Focus the input field."""
        if not self.input_focused:
            input_widget = self.query_one(Input)
            input_widget.focus()
            self.input_focused = True

    def action_blur_input(self) -> None:
        """Blur the input field."""
        if self.input_focused:
            self.focus_next()
            self.input_focused = False

    def on_input_changed(self, event: Input.Changed) -> None:
        """Track when input gets focus."""
        self.input_focused = event.input.has_focus

    def action_reset_query(self) -> None:
        """Reset query and display original dataframe."""
        if not self.input_focused and self.data_service:
            # Clear the input field
            input_widget = self.query_one(Input)
            input_widget.value = ""

            # Display the original data preview
            self._display_data(self.data_service.reset().get_preview())
            self.notify("Reset to original data", severity="information")
