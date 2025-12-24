"""LLM service for text-to-SQL conversion using Gemma 3."""

import json
from typing import Protocol
import ollama

class LLMServiceInterface(Protocol):
    """Interface for LLM service operations."""
    def text_to_sql(self, text_query: str, df_schema: str) -> str: ...
    def is_available(self) -> bool: ...

###############Constants#####################
from interactive_csv.services.data_service import TABLE_NAME
MODEL_NAME = 'duckdb-nsql:7b-q4_0'

class OllamaService:
    def __init__(self, model_name: str = MODEL_NAME):
        self._available = False
        self.model_name = model_name
         # Check and pull model on initialization
        self._available = self._check_and_pull_model()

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
        r = ollama.generate(
            model=self.model_name,
            system=system,
            prompt=text_query,
        )
        assert "response" in r, f"Failed to generate response \n {r}"
        return str(r["response"])
