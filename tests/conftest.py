"""Shared test fixtures for Interactive CSV tests."""

import pytest
import polars as pl
from unittest.mock import Mock
from textual.app import App
from interactive_csv.screens.agent_screen import AgentScreen


@pytest.fixture
def mock_llm_service():
    """Create a mock LLM service."""
    mock = Mock()
    mock.is_available.return_value = True
    mock.text_to_sql.return_value = "SELECT * FROM data LIMIT 10"
    return mock


@pytest.fixture
def mock_llm_service_unavailable():
    """Create a mock LLM service that is unavailable."""
    mock = Mock()
    mock.is_available.return_value = False
    return mock


@pytest.fixture
def mock_data_service():
    """Create a mock data service."""
    mock = Mock()

    # Create sample DataFrame for testing
    sample_df = pl.DataFrame({
        "name": ["Alice", "Bob", "Charlie", "David", "Eve"],
        "age": [25, 30, 35, 40, 45],
        "city": ["NYC", "LA", "Chicago", "Boston", "Seattle"]
    })

    mock.get_schema.return_value = "CREATE TABLE data (name TEXT, age INT, city TEXT)"
    mock.get_preview.return_value = sample_df
    mock.query.return_value = sample_df.head(3)  # Return subset for queries
    mock.reset.return_value = mock  # Chain reset calls

    return mock


@pytest.fixture
def sample_dataframe():
    """Create a sample DataFrame for testing."""
    return pl.DataFrame({
        "name": ["Alice", "Bob", "Charlie"],
        "age": [25, 30, 35],
        "city": ["NYC", "LA", "Chicago"]
    })


@pytest.fixture
def empty_dataframe():
    """Create an empty DataFrame for testing."""
    return pl.DataFrame({
        "name": [],
        "age": [],
        "city": []
    })


@pytest.fixture
def large_dataframe():
    """Create a larger DataFrame for testing."""
    return pl.DataFrame({
        "id": list(range(100)),
        "value": [f"Value_{i}" for i in range(100)],
        "score": [i * 10 for i in range(100)]
    })


class AgentScreenTestApp(App):
    """Test app for AgentScreen."""

    def __init__(self, data_service, llm_service):
        super().__init__()
        self.data_service = data_service
        self.llm_service = llm_service

    def on_mount(self):
        """Push AgentScreen when app mounts."""
        self.push_screen(AgentScreen(self.data_service, self.llm_service))


@pytest.fixture
def agent_screen_app():
    """Factory fixture to create AgentScreenTestApp instances."""
    def _create_app(data_service, llm_service):
        return AgentScreenTestApp(data_service, llm_service)
    return _create_app
