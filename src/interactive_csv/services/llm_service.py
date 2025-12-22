"""LLM service for text-to-SQL conversion using Gemma 3."""

from abc import ABC, abstractmethod


class LLMServiceInterface(ABC):
    """Interface for LLM service operations."""

    @abstractmethod
    def text_to_sql(self, text_query: str, columns: list[str]) -> str:
        """Convert natural language query to SQL."""
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if LLM service is available."""
        pass


class GemmaLLMService(LLMServiceInterface):
    """Gemma 3 270m based LLM service using MLX framework."""

    def __init__(self):
        """Initialize the LLM service."""
        self._model = None
        self._available = False
        # TODO: Initialize MLX and load Gemma 3 270m model

    def text_to_sql(self, text_query: str, columns: list[str]) -> str:
        """Convert natural language query to SQL.

        Args:
            text_query: Natural language query from user
            columns: List of column names in the dataframe

        Returns:
            SQL query string
        """
        assert text_query.strip(), "Query cannot be empty"

        if not self._available:
            raise RuntimeError("LLM model not loaded")

        # TODO: Implement actual text-to-SQL conversion using Gemma 3
        # For now, return a placeholder
        # This would use MLX to run the model and generate SQL

        # Placeholder implementation
        columns_str = ", ".join(columns)
        prompt = f"""Convert this natural language query to SQL.
Available columns: {columns_str}
Table name: data

Query: {text_query}

SQL:"""

        # TODO: Use MLX to generate SQL from prompt
        # For now, just return a simple SELECT *
        return "SELECT * FROM data LIMIT 10"

    def is_available(self) -> bool:
        """Check if LLM service is available."""
        return self._available


class MockLLMService(LLMServiceInterface):
    """Mock LLM service for testing without actual model."""

    def __init__(self):
        """Initialize mock service."""
        self._available = True

    def text_to_sql(self, text_query: str, columns: list[str]) -> str:
        """Convert natural language query to SQL using simple pattern matching.

        Args:
            text_query: Natural language query from user
            columns: List of column names in the dataframe

        Returns:
            SQL query string
        """
        assert text_query.strip(), "Query cannot be empty"

        query_lower = text_query.lower()

        # Simple pattern matching for common queries
        if "all" in query_lower or "everything" in query_lower:
            return "SELECT * FROM data LIMIT 100"
        elif "count" in query_lower:
            return "SELECT COUNT(*) as count FROM data"
        elif "first" in query_lower or "top" in query_lower:
            # Extract number if present
            words = query_lower.split()
            for i, word in enumerate(words):
                if word.isdigit():
                    limit = word
                    return f"SELECT * FROM data LIMIT {limit}"
            return "SELECT * FROM data LIMIT 10"
        else:
            # Default: show sample data
            return "SELECT * FROM data LIMIT 20"

    def is_available(self) -> bool:
        """Check if LLM service is available."""
        return self._available
