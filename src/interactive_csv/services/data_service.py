"""Data service for CSV loading and SQL query execution."""

from abc import ABC, abstractmethod
from pathlib import Path
import polars as pl


class DataServiceInterface(ABC):
    """Interface for data service operations."""

    @abstractmethod
    def load_csv(self, file_path: Path) -> None:
        """Load CSV file into memory."""
        pass

    @abstractmethod
    def execute_sql(self, query: str) -> pl.DataFrame:
        """Execute SQL query and return results."""
        pass

    @abstractmethod
    def get_preview(self, limit: int = 100) -> pl.DataFrame:
        """Get preview of the data."""
        pass

    @abstractmethod
    def has_data(self) -> bool:
        """Check if data is loaded."""
        pass

    @abstractmethod
    def get_columns(self) -> list[str]:
        """Get column names."""
        pass

    @abstractmethod
    def reset_operation(self, limit=100) -> pl.DataFrame:
        """Reset the operation."""
        pass


class PolarsDataService(DataServiceInterface):
    """Polars-based data service implementation."""

    def __init__(self):
        """Initialize the data service."""
        self._df: pl.DataFrame | None = None
        self._current_df: pl.DataFrame | None = None
        self._file_path: Path | None = None

    def load_csv(self, file_path: Path) -> None:
        """Load CSV file into memory."""
        assert file_path.exists(), f"File not found: {file_path}"
        assert file_path.suffix.lower() == ".csv", f"Not a CSV file: {file_path}"

        self._file_path = file_path
        self._df = pl.read_csv(file_path)
        self._current_df = self._df

    def execute_sql(self, query: str) -> pl.DataFrame:
        """Execute SQL query and return results."""
        assert self._df is not None, "No data loaded. Call load_csv first."
        assert query.strip(), "Query cannot be empty"

        # Register the dataframe as a table named 'data'
        ctx = pl.SQLContext(data=self._df)
        result = ctx.execute(query)
        self._current_df = result.collect()
        return self._current_df

    def get_preview(self, limit: int = 100) -> pl.DataFrame:
        """Get preview of the data."""
        assert self._df is not None, "No data loaded. Call load_csv first."

        return self._df.head(limit)

    def has_data(self) -> bool:
        """Check if data is loaded."""
        return self._df is not None

    def get_columns(self) -> list[str]:
        """Get column names."""
        assert self._df is not None, "No data loaded. Call load_csv first."
        return self._df.columns

    def reset_operation(self, limit=100) -> pl.DataFrame:
        """Reset the operation."""
        assert self._df is not None, "No data loaded. Call load_csv first."
        self._current_df = self._df
        return self._df.head(limit)

    def get_shape(self) -> tuple[int, int]:
        """Get dataframe shape (rows, columns)."""
        assert self._df is not None, "No data loaded. Call load_csv first."
        return self._df.shape
