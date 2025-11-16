# tests/test_strategies.py
import pandas as pd
import pytest
from helios.strategies.base import Signal
from helios.strategies.trend_momentum import TrendMomentumRSI

# A sample configuration that our test strategy can use.
SAMPLE_CONFIG = {
    "enabled": True,
    "class": "helios.strategies.trend_momentum.TrendMomentumRSI",
    "symbol": "EURUSD",
    "symbol": "TEST_ASSET",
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
    return TrendMomentumRSI(symbol=SAMPLE_CONFIG["symbol"], config=SAMPLE_CONFIG)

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
@pytest.mark.parametrize(
    "test_id, data, expected_signal",
    [
        (
            "call_signal",
            # Test Data: Uptrend (close > ema) AND RSI just crossed above oversold
            pd.DataFrame({
                'close':    [100, 110],
                'ema_10':   [95,  105], # Price is above EMA
                'rsi_6':    [25,  35]   # RSI crossed from below 30 to above 30
            }),
            "call"
        ),
        (
            "put_signal",
            # Test Data: Downtrend (close < ema) AND RSI just crossed below overbought
            pd.DataFrame({
                'close':    [100, 90],
                'ema_10':   [105, 95], # Price is below EMA
                'rsi_6':    [75,  65]  # RSI crossed from above 70 to below 70
            }),
            "put"
        ),
        (
            "no_signal_choppy_market",
            # Test Data: Uptrend but RSI is not in a signal zone
            pd.DataFrame({
                'close':    [100, 110],
                'ema_10':   [95,  105],
                'rsi_6':    [45,  55]   # RSI is in a neutral zone
            }),
            None
        ),
    ]
)
def test_signal_generation(strategy_instance: TrendMomentumRSI, test_id: str, data: pd.DataFrame, expected_signal: Signal):
    """
    Tests if a 'put' signal is correctly generated.
    We will create data that represents a downtrend where the RSI just
    crossed below the overbought level.
    Tests the check_signal method with various market conditions.
    This test provides pre-calculated indicator values to isolate the signal logic.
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
    # We directly test the check_signal method with a controlled DataFrame
    generated_signal = strategy_instance.check_signal(data)
    
    assert generated_signal == expected_signal, f"Test case '{test_id}' failed."