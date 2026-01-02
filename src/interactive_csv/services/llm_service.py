"""LLM service for text-to-SQL conversion using Gemma 3."""

from typing import Protocol, Optional
from threading import Lock
import ollama

class LLMServiceInterface(Protocol):
    """Interface for LLM service operations."""
    def text_to_sql(self, text_query: str, df_schema: str) -> str: ...
    def is_available(self) -> bool: ...

###############Constants#####################
MODEL_NAME = 'duckdb-nsql:7b-q4_0' 
# MODEL_NAME = 'sqlcoder:7b'

class OllamaService:
    _instance: Optional["OllamaService"] = None
    _lock: Lock = Lock()
    model_name: str
    _available: bool

    def __new__(cls, model_name: str = MODEL_NAME):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance.model_name = model_name
                    cls._instance._available = cls._instance._check_and_pull_model()
        return cls._instance
    def _check_and_pull_model(self) -> bool:
        """Check if model exists, pull if not."""
        try:
            
            models = ollama.list()
            model_names = [m['model'] for m in models.get('models', [])]
            
            if self.model_name in model_names or f"{self.model_name}:latest" in model_names:
                print(f"✓ Model '{self.model_name}' is available.")
                return True
            
            print(f"Pulling model '{self.model_name}'...")
            ollama.pull(self.model_name)
            print(f"✓ Model pulled successfully.")
            return True
            
        except Exception as e:
            print(f"✗ Failed to initialize model: {e}")
            return False

    def is_available(self):
        return self._available

    def text_to_sql(self, text_query: str, df_schema: str) -> str:
        system=f'''Here is the database schema that the SQL query will run on:
{df_schema}
'''
        with self._lock:
            r = ollama.generate(
                model=self.model_name,
                system=system,
                prompt=f'{text_query}',
            )
        assert "response" in r, f"Failed to generate response \n {r}"
        return str(r["response"])
