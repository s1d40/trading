# helios/backtester.py
import yaml
import pandas as pd
from pathlib import Path
from importlib import import_module
from .data_handler import HistoricalDataHandler

class Backtester:
    """
    A simple event-driven backtester.

    It loads strategies from a configuration file, runs them against
    historical data, and logs the generated signals.
    """

    def __init__(self, config_path: Path, data_path: Path):
        """
        Initializes the Backtester.

        Args:
            config_path (Path): Path to the strategy configuration YAML file.
            data_path (Path): Path to the historical data CSV file.
        """
        self.config_path = config_path
        self.data_path = data_path
        self.strategies = []
        self.signals = []

    def _load_strategies(self):
        """
        Dynamically loads and instantiates strategies from the config file.
        """
        with open(self.config_path, 'r') as file:
            config = yaml.safe_load(file)

        for name, details in config.items():
            if details.get('enabled', False):
                print(f"Loading strategy: {name}")
                module_path, class_name = details['class'].rsplit('.', 1)
                
                # Dynamically import the module and get the class
                module = import_module(module_path)
                StrategyClass = getattr(module, class_name)
                
                # Instantiate the strategy and add to our list
                instance = StrategyClass(symbol=details['symbol'], config=details)
                self.strategies.append(instance)

    def run(self):
        """
        Runs the backtest.
        """
        self._load_strategies()
        if not self.strategies:
            print("No enabled strategies to run.")
            return

        handler = HistoricalDataHandler(self.data_path)
        full_data = handler.load_data()

        # We start from a later index to ensure we have enough historical
        # data for long-period indicators (like a 200-period EMA).
        start_index = 250
        print(f"Starting backtest from index {start_index}...")

        for i in range(start_index, len(full_data)):
            # Create a 'rolling window' of data for each step
            market_data_slice = full_data.iloc[0:i]

            for strategy in self.strategies:
                # 1. Calculate indicators on the current slice of data
                df_with_indicators = strategy.calculate_indicators(market_data_slice)

                # 2. Check for a signal on the most recent candle
                signal = strategy.check_signal(df_with_indicators)

                if signal:
                    signal_log = {
                        "timestamp": market_data_slice.iloc[-1].get('timestamp', i),
                        "strategy": strategy.name,
                        "symbol": strategy.symbol,
                        "signal": signal
                    }
                    print(f"Signal found! {signal_log}")
                    self.signals.append(signal_log)

        self.print_results()

    def print_results(self):
        """
        Prints a summary of the backtest results.
        """
        print("\n--- Backtest Complete ---")
        print(f"Total signals generated: {len(self.signals)}")
        if self.signals:
            print("Signals:")
            for signal in self.signals:
                print(f"  - {signal}")
        print("-------------------------\n")