from abc import ABC, abstractmethod
import pandas as pd

class BaseScanner(ABC):
    """
    Base class for all scanners
    """

    name: str = "Base Scanner"
    description: str = ""

    def render_parameters(self, st) -> dict:
        """
        Optional UI controls (slider, dropdown).
        Override in child scanners.
        """
        return {}

    @abstractmethod
    def scan(self, tickers: dict, params: dict) -> pd.DataFrame:
        """
        Must return a pandas DataFrame
        """
        pass

    @abstractmethod
    def sort_column(self) -> str:
        """Column name used for sorting results"""
        pass