# helios/strategies/trend_momentum.py
import pandas as pd
import talib
from .base import BaseStrategy, Signal

class TrendMomentumRSI(BaseStrategy):
    """
    Implements the 'Trend-Momentum Filter' confluence strategy.
    - Trend Filter: Uses a long-term EMA to determine the macro trend.
    - Entry Signal: Uses the RSI to find oversold/overbought pullback opportunities.
    """

    @property
    def name(self) -> str:
        return "TrendMomentumRSI"

    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculates the EMA and RSI indicators."""
        df_copy = df.copy()
        
        # Ensure data is in the correct format for TA-Lib
        close_prices = df_copy['close'].values.astype(float)
        
        # Retrieve parameters from the config dictionary
        ema_period = self.config['parameters']['ema_period']
        rsi_period = self.config['parameters']['rsi_period']
        
        df_copy[f'ema_{ema_period}'] = talib.EMA(close_prices, timeperiod=ema_period)
        df_copy[f'rsi_{rsi_period}'] = talib.RSI(close_prices, timeperiod=rsi_period)
        
        return df_copy

    def check_signal(self, df: pd.DataFrame) -> Signal:
        """
        Checks for a signal using the robust crossover logic.
        A signal is only generated on the exact candle the condition is met.
        """
        # Ensure we have enough data to look back
        if len(df) < 2:
            return None

        # Get the last two candles for crossover detection
        last_candle = df.iloc[-1]
        prev_candle = df.iloc[-2]

        # Retrieve parameters from config for clarity
        ema_period = self.config['parameters']['ema_period']
        rsi_period = self.config['parameters']['rsi_period']
        rsi_oversold = self.config['parameters']['rsi_oversold']
        rsi_overbought = self.config['parameters']['rsi_overbought']
        
        ema_col = f'ema_{ema_period}'
        rsi_col = f'rsi_{rsi_period}'

        # Define trend conditions based on the last candle
        is_uptrend = last_candle['close'] > last_candle[ema_col]
        is_downtrend = last_candle['close'] < last_candle[ema_col]

        # Define crossover conditions using the last two candles
        rsi_crossed_above_oversold = (prev_candle[rsi_col] < rsi_oversold) and \
                                     (last_candle[rsi_col] >= rsi_oversold)
                                     
        rsi_crossed_below_overbought = (prev_candle[rsi_col] > rsi_overbought) and \
                                       (last_candle[rsi_col] <= rsi_overbought)

        # Generate final signal based on confluence
        if is_uptrend and rsi_crossed_above_oversold:
            return "call"
        
        if is_downtrend and rsi_crossed_below_overbought:
            return "put"
            
        return None