"""Data service for CSV loading and SQL query execution."""

from typing import Protocol, Optional
from threading import Lock
import polars as pl
import duckdb

TABLE_NAME = 'data'

class DataQueryService(Protocol):
    """Interface for data query operations (DuckDB)."""
    def load_csv(self, file_path: str) -> None: ...
    def query(self, sql: str) -> pl.DataFrame: ...
    def get_preview(self, limit: int = 100) -> pl.DataFrame: ...
    def get_schema(self) -> str: ...
    def reset(self) -> "DataQueryService": ...


class DuckDBService:
    _instance: Optional["DuckDBService"] = None
    _lock: Lock = Lock()
    _conn: duckdb.DuckDBPyConnection
    
    def __new__(cls):
        """Singleton pattern implementation to ensure only one instance of the class is created.

        This method will return the same instance of the class if it has already been created.
        """
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._conn = duckdb.connect(":memory:")
        return cls._instance

    def register(self, name: str, df: pl.DataFrame) -> None:
        """
        Register a Polars DataFrame with DuckDB under a given name.

        Args:
            name: str, name of the DataFrame to register.
            df: pl.DataFrame, DataFrame to register.

        Returns:
            None
        """
        self._conn.register(name, df)

    def load_csv(self, file_path: str) -> None:
        """
        Load a CSV file into memory and register it with DuckDB.

        Args:
            file_path: str, path to the CSV file to load.

        Returns:
            None
        """
        self._df = pl.read_csv(file_path)
        self._df = self._df.rename({
            col: col.replace(" ", "_").replace("\n", "_").replace("(","").replace(")","").replace("__","_") 
            for col in self._df.columns
        })
        with self._lock:
            self._current = self._df
            self.register(TABLE_NAME, self._current)
    
    def query(self, sql: str) -> pl.DataFrame:
        """
        Execute a SQL query on the registered DataFrame.

        Args:
            sql: str, SQL query to execute.

        Returns:
            pl.DataFrame, result of the executed SQL query.
        """
        with self._lock:
            self._current = self._conn.execute(sql).pl()
            self._current = self._current.rename({
                col: col.replace("(","_").replace(")","").replace("__","_") 
                for col in self._current.columns
            })
            self.register(TABLE_NAME, self._current)
        return self._current

    def get_preview(self, limit: int = 100) -> pl.DataFrame:
        return self._current.head(limit)
    
    def get_schema(self) -> str:
        with self._lock:
            schema = self._conn.execute(f"DESCRIBE {TABLE_NAME}").fetchall()
            columns = [f"    {col[0]} {col[1]}" for col in schema]
        return f"CREATE TABLE {TABLE_NAME} (\n{',\n'.join(columns)}\n);"

    def reset(self) -> "DuckDBService":
        with self._lock:
            self._current = self._df
            self._conn.execute(f"DROP VIEW IF EXISTS {TABLE_NAME}")
            self.register(TABLE_NAME, self._current)
        return self

    def close(self):
        with self._lock:
            self._conn.close()
