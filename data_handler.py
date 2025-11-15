# helios/data_handler.py
import pandas as pd
from pathlib import Path

class HistoricalDataHandler:
    """
    Handles the loading and provision of historical market data from CSV files.
    """

    def __init__(self, csv_path: Path):
        """
        Initializes the Data Handler.

        Args:
            csv_path (Path): The path to the CSV file containing historical data.
        """
        if not csv_path.exists():
            raise FileNotFoundError(f"Data file not found at: {csv_path}")
        self.csv_path = csv_path
        self.data = None

    def load_data(self) -> pd.DataFrame:
        """
        Loads data from the CSV file into a pandas DataFrame.

        It performs basic validation to ensure essential columns are present.

        Returns:
            pd.DataFrame: The loaded historical data.
        """
        self.data = pd.read_csv(self.csv_path)

        # --- Data Validation ---
        required_columns = {'open', 'high', 'low', 'close', 'volume'}
        if not required_columns.issubset(self.data.columns):
            raise ValueError(
                f"CSV file must contain the following columns: {required_columns}"
            )

        return self.data