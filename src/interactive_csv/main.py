"""Main entry point for the Interactive CSV Analysis Tool."""

from textual.app import App


class InteractiveCSVApp(App):
    """Main application class for Interactive CSV Analysis Tool."""

    def compose(self):
        """Create child widgets for the app."""
        yield from []

    def on_mount(self) -> None:
        """Called when app starts."""
        pass


def main():
    """Run the application."""
    app = InteractiveCSVApp()
    app.run()


if __name__ == "__main__":
    main()
