"""Agent screen for AI-powered natural language queries."""


from textual.screen import Screen
from textual.widgets import Input, DataTable, Label, Footer, TextArea
from textual.containers import Container, Vertical
from textual.binding import Binding
from textual import events
from typing import Callable, Optional
from interactive_csv.services.data_service import DataQueryService, TABLE_NAME
from interactive_csv.services.llm_service import LLMServiceInterface


class SQLTextArea(TextArea):
    """Extended TextArea with SQL execution on Shift+Enter."""

    def __init__(self, *args, on_shift_enter: Optional[Callable[[], None]] = None, **kwargs):
        """Initialize SQLTextArea with optional callback.

        Args:
            on_shift_enter: Optional callback function to call when Shift+Enter is pressed
        """
        super().__init__(*args, **kwargs)
        self._on_shift_enter_callback = on_shift_enter
        self.shifted = False

    async def _on_key(self, event: events.Key) -> None:
        """Handle key events, specifically Shift+Enter for SQL execution."""
        # Check for Shift+Enter
        if event.key == "ctrl":
            self.shifted = True
        elif event.key == "enter" and self.shifted:
            self.text = self.text + "\n"
            self.shifted = False
        elif event.key == "enter":
            if self._on_shift_enter_callback:
                # Call the callback function
                self._on_shift_enter_callback()
            event.prevent_default()
            event.stop()
        else:
            # Call parent handler for other keys
            await super()._on_key(event)


class AgentScreen(Screen):
    """Agent mode screen with AI query support."""

    BINDINGS = [
        Binding("tab", "switch_to_sql", "Switch to SQL Mode"),
        Binding("i", "focus_text_input", "Enter Text Query"),
        Binding("s", "focus_sql_input", "Edit SQL Query"),
        Binding("shift+enter", "execute_sql", "Execute SQL"),
        Binding("escape", "blur_input", "Exit Input"),
        Binding("r", "reset_query", "Reset to Original Data"),
    ]

    def __init__(self, data_service: DataQueryService, llm_service: LLMServiceInterface):
        """Initialize agent screen."""
        super().__init__()
        self.data_service = data_service
        self.llm_service = llm_service
        self.text_input_focused = False
        self.sql_input_focused = False

    def compose(self):
        """Create child widgets."""
        yield Label("AGENT MODE", id="mode-label")
        yield Input(placeholder="Text query...", id="agent-input")
        yield Label("Generated SQL (press 's' to edit):", id="sql-label")
        yield SQLTextArea(id="agent-sql-input", on_shift_enter=self._handle_test, language="sql")
        yield DataTable(id=f"{TABLE_NAME}-table")
        yield Footer()

    def _handle_test(self):
        self.notify("Test", severity="information")
        self.notify(self.get_child_by_id("agent-sql-input").text, severity="information")
    def on_mount(self) -> None:
        """Set up the table when mounted."""
        table = self.query_one(DataTable)
        table.cursor_type = "row"

        if self.data_service:
            self._display_data(self.data_service.get_preview())

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle input submission from text input."""
        if event.input.id == "agent-input":
            # Handle text query
            self._handle_text_query(event.value)
            event.input.value = ""

    def _handle_text_query(self, query: str) -> None:
        """Process natural language query and generate SQL."""
        if not query or not self.data_service:
            return

        if not self.llm_service:
            self.notify("LLM service not available", severity="error")
            return

        if not self.llm_service.is_available():
            self.notify("LLM model not loaded. Please install: pip install torch transformers accelerate", severity="error")
            return

        try:
            # Convert text to SQL using LLM
            self.notify(f"Generating SQL for {query}", severity="information")
            sql_query = self.llm_service.text_to_sql(query ,self.data_service.get_schema())
            self.notify(f"Generated SQL ={sql_query}", severity="information")

            # Display the generated SQL in the SQL input
            sql_input = self.query_one("#agent-sql-input", TextArea)
            sql_input.load_text(sql_query)

            # Execute the SQL automatically
            result = self.data_service.query(sql_query)
            self.notify(f"Generated columns {result.columns}", severity="information")
            self._display_data(result)
        except RuntimeError as e:
            self.notify(f"LLM error: {str(e)}", severity="error")
        except Exception as e:
            self.notify(f"Query error: {str(e)}", severity="error")

    def _handle_sql_query(self) -> None:
        """Execute the SQL query from the TextArea."""
        if not self.data_service:
            return

        sql_input = self.query_one("#agent-sql-input", TextArea)
        self.notify(f"Executing SQL: {sql_input.text}", severity="information")
        sql_query = sql_input.text

        if not sql_query or not sql_query.strip():
            return

        try:
            result = self.data_service.query(sql_query)
            self._display_data(result)
            self.notify("SQL executed successfully", severity="information")
        except Exception as e:
            self.notify(f"SQL error: {str(e)}", severity="error")

    def _display_data(self, df) -> None:
        """Display dataframe in the table."""
        table = self.query_one(DataTable)
        table.clear(columns=True)

        if df is None or df.height == 0:
            self.notify("No data to display", severity="information")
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
        self.notify("Switching to SQL mode", severity="information")
        if not self.text_input_focused and not self.sql_input_focused:
            from interactive_csv.screens.sql_screen import SQLScreen
            self.notify("Switching now....", severity="information")
            self.app.push_screen(SQLScreen(self.data_service, self.llm_service))

    def action_focus_text_input(self) -> None:
        """Focus the text query input field."""
        if not self.text_input_focused and not self.sql_input_focused:
            input_widget = self.query_one("#agent-input", Input)
            input_widget.focus()
            self.text_input_focused = True

    def action_focus_sql_input(self) -> None:
        """Focus the SQL query input field."""
        if not self.text_input_focused and not self.sql_input_focused:
            input_widget = self.query_one("#agent-sql-input", TextArea)
            input_widget.focus()
            self.sql_input_focused = True

    def action_execute_sql(self) -> None:
        """Execute the SQL query from the TextArea."""
        self._handle_sql_query()

    def action_blur_input(self) -> None:
        """Blur any focused input field."""
        if self.text_input_focused or self.sql_input_focused:
            self.focus_next()
            self.text_input_focused = False
            self.sql_input_focused = False

    def on_input_changed(self, event: Input.Changed) -> None:
        """Track when text input gets focus."""
        if event.input.id == "agent-input":
            self.text_input_focused = event.input.has_focus

    def action_reset_query(self) -> None:
        """Reset query and display original dataframe."""
        if not self.text_input_focused and not self.sql_input_focused:
            if self.data_service :
                # Clear both input fields
                text_input = self.query_one("#agent-input", Input)
                sql_input = self.query_one("#agent-sql-input", TextArea)
                text_input.value = ""
                sql_input.clear()

                # Display the original data preview
                self._display_data(self.data_service.reset().get_preview())
                self.notify("Reset to original data", severity="information")
