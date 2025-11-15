# tests/test_strategies.py
import pandas as pd
import pytest
from helios.strategies.trend_momentum import TrendMomentumRSI

# A sample configuration that our test strategy can use.
SAMPLE_CONFIG = {
    "enabled": True,
    "class": "helios.strategies.trend_momentum.TrendMomentumRSI",
    "symbol": "EURUSD",
    "parameters": {
        "ema_period": 10, # Using shorter periods for easier testing
        "rsi_period": 6,
        "rsi_oversold": 30,
        "rsi_overbought": 70
    }
}

@pytest.fixture
def strategy_instance():
    """
    A pytest fixture to create a fresh instance of our strategy for each test.
    """
    return TrendMomentumRSI(symbol="EURUSD", config=SAMPLE_CONFIG)

def test_call_signal_generation(strategy_instance):
    """
    Tests if a 'call' signal is correctly generated.
    We will create data that represents an uptrend where the RSI just
    crossed above the oversold level.
    """
    print("Testing for 'call' signal generation...")
    # Data: Close > EMA(10), and RSI crosses from <30 to >=30
    data = {
        'close': [105, 106, 107, 108, 109, 100, 101, 115],
        # Other OHLCV data is not needed for this strategy's indicators
    }
    df = pd.DataFrame(data)

    # Run the strategy logic
    df_with_indicators = strategy_instance.calculate_indicators(df)
    signal = strategy_instance.check_signal(df_with_indicators)

    # Assert that the signal is 'call'
    assert signal == "call", f"Expected 'call' signal, but got {signal}"
    print("... 'call' signal test passed.")

def test_put_signal_generation(strategy_instance):
    """
    Tests if a 'put' signal is correctly generated.
    We will create data that represents a downtrend where the RSI just
    crossed below the overbought level.
    """
    print("Testing for 'put' signal generation...")
    # Data: Close < EMA(10), and RSI crosses from >70 to <=70
    data = {
        'close': [100, 99, 98, 97, 96, 110, 109, 90],
    }
    df = pd.DataFrame(data)

    # Run the strategy logic
    df_with_indicators = strategy_instance.calculate_indicators(df)
    signal = strategy_instance.check_signal(df_with_indicators)

    # Assert that the signal is 'put'
    assert signal == "put", f"Expected 'put' signal, but got {signal}"
    print("... 'put' signal test passed.")

def test_no_signal_generation(strategy_instance):
    """
    Tests that no signal is generated during non-signal conditions (e.g., choppy market).
    """
    print("Testing for no signal generation...")
    # Data: Choppy market, RSI is not crossing any threshold
    data = {
        'close': [100, 101, 100, 101, 102, 101, 102, 103],
    }
    df = pd.DataFrame(data)

    # Run the strategy logic
    df_with_indicators = strategy_instance.calculate_indicators(df)
    signal = strategy_instance.check_signal(df_with_indicators)

    # Assert that the signal is None
    assert signal is None, f"Expected no signal, but got {signal}"
    print("... No signal test passed.")