"""Agent screen for AI-powered natural language queries."""

from textual.screen import Screen
from textual.widgets import Input, DataTable, Label, Footer
from textual.containers import Container, Vertical
from textual.binding import Binding


class AgentScreen(Screen):
    """Agent mode screen with AI query support."""

    BINDINGS = [
        Binding("tab", "switch_to_sql", "Switch to SQL Mode"),
        Binding("i", "focus_input", "Enter Query"),
        Binding("escape", "blur_input", "Exit Input"),
        Binding("r", "reset_query", "Reset to Original Data"),
    ]

    def __init__(self, data_service=None, llm_service=None):
        """Initialize agent screen."""
        super().__init__()
        self.data_service = data_service
        self.llm_service = llm_service
        self.input_focused = False

    def compose(self):
        """Create child widgets."""
        yield Label("AGENT MODE", id="mode-label")
        yield Input(placeholder="Text query...", id="agent-input")
        yield DataTable(id="data-table")
        yield Footer()

    def on_mount(self) -> None:
        """Set up the table when mounted."""
        table = self.query_one(DataTable)
        table.cursor_type = "row"

        if self.data_service and self.data_service.has_data():
            self._display_data(self.data_service.get_preview())

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle natural language query submission."""
        query = event.value
        if query and self.data_service:
            if self.llm_service:
                # Convert text to SQL using LLM
                try:
                    sql_query = self.llm_service.text_to_sql(query, self.data_service.get_columns())
                    self.notify(f"Generated SQL: {sql_query}", severity="information")

                    # Execute the generated SQL
                    result = self.data_service.execute_sql(sql_query)
                    self._display_data(result)
                    event.input.value = ""
                except Exception as e:
                    self.notify(f"Query error: {str(e)}", severity="error")
            else:
                self.notify("LLM service not available", severity="warning")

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

    def action_switch_to_sql(self) -> None:
        """Switch to SQL mode."""
        if not self.input_focused:
            from interactive_csv.screens.sql_screen import SQLScreen
            self.app.push_screen(SQLScreen(self.data_service, self.llm_service))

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
        if not self.input_focused and self.data_service and self.data_service.has_data():
            # Clear the input field
            input_widget = self.query_one(Input)
            input_widget.value = ""

            # Display the original data preview
            self._display_data(self.data_service.reset_operation())
            self.notify("Reset to original data", severity="information")
