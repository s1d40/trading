# helios/strategies/base.py
from abc import ABC, abstractmethod
from typing import Literal, Optional
import pandas as pd

Signal = Optional[Literal["call", "put"]]

class BaseStrategy(ABC):
    """
    Abstract Base Class for all trading strategies.

    This class defines the standard interface that every strategy must implement.
    It ensures that the main trading engine can interact with any strategy
    in a consistent way, regardless of its internal logic.
    """

    def __init__(self, symbol: str, config: dict):
        """
        Initializes the BaseStrategy.

        Args:
            symbol (str): The trading symbol (e.g., 'EURUSD').
            config (dict): A dictionary of strategy-specific parameters
                           loaded from the configuration file.
        """
        self.symbol = symbol
        self.config = config

    @property
    @abstractmethod
    def name(self) -> str:
        """The unique name of the strategy."""
        pass

    @abstractmethod
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates and adds all necessary indicators to the DataFrame.

        This method should be pure and not modify the DataFrame in place,
        but rather return a new DataFrame with the added indicator columns.

        Args:
            df (pd.DataFrame): DataFrame with 'open', 'high', 'low', 'close', 'volume'.

        Returns:
            pd.DataFrame: The DataFrame with calculated indicator columns.
        """
        pass

    @abstractmethod
    def check_signal(self, df: pd.DataFrame) -> Signal:
        """
        Checks the most recent candle for a buy ('call') or sell ('put') signal.

        This method uses the indicator values calculated by `calculate_indicators`.

        Args:
            df (pd.DataFrame): DataFrame with indicator columns.

        Returns:
            Signal: "call", "put", or None if no signal is generated.
        """
        pass