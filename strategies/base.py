from abc import ABC, abstractmethod
import pandas as pd

class BaseStrategy(ABC):

    @staticmethod
    @abstractmethod
    def render_parameters(st):
        pass

    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.DataFrame:
        pass

    def get_investment_amount(self, row, default_amount):
        return default_amount

    def get_charts(self):
        return []
