A Technical Framework for the Design and Implementation of Custom Trading Indicators and Signal Systems
Executive Summary and Report Mandate
This report provides a comprehensive technical framework for the research, design, and implementation of custom trading indicators and signal generation systems. The objective is to establish a rigorous theoretical foundation for common technical analysis methodologies and then provide platform-specific, code-level implementation guides.

The analysis of the target platforms reveals a critical, foundational architectural distinction that must be addressed before any development begins. The platforms identified as "IQ Option" and "Ex Nova" are, from a development perspective, functionally identical. They utilize a proprietary, on-platform scripting language known as QuadCode Script (QSC), which is based on Lua 5.3. This development paradigm is primarily suited for the visualization of custom indicators directly on the platform's charts, where a human trader interprets the signals to make manual execution decisions.   

Conversely, the reference to developer-centric "broker APIs"  and "Python" integration  points to a second, entirely different architecture: that of modern, API-first brokerages. The name "Avalon" appears to be a misidentification within this context; the definitive archetype for this model is a platform like Alpaca , which is designed for external automation via a language like Python. Complicating this, IQ Option also offers an external Python API (e.g., iqoptionapi) , allowing it to be used in this second architecture as well.   

Therefore, this report is structured around these two distinct development paths:

Architecture A: On-Platform Visualization (Using QuadCode/Lua for IQ Option/Ex Nova).

Architecture B: External Automation (Using Python/TA-Lib for API-driven brokers like Alpaca and the IQ Option API).

The report will first establish the mathematical and strategic "research on existing methods" before bifurcating into these two practical, code-based implementation tracks.

Part I: A Foundational Compendium of Technical Indicators
This section provides the theoretical and mathematical groundwork necessary for constructing any robust signal system. An understanding of what an indicator measures and how it is calculated is a prerequisite for its effective application.

Section 1.1: A Taxonomy of Technical Indicators: The System Builder's Blueprint
Before combining indicators, it is essential to understand their functional categories. This taxonomy is not academic; it is the primary design pattern for building a robust trading system. The most common error in system design is "indicator redundancy"—using multiple indicators from the same category (e.t., three momentum oscillators). This does not add new information; it merely amplifies confirmation bias.   

Professional-grade systems, in contrast, combine complementary indicators from different categories to achieve "confluence". Each indicator is selected to answer a different, non-redundant question.   

Indicators are classified into four primary functional categories :   

Trend-Following Indicators:

Function: Identify the primary direction (bullish/bearish) and strength of a market trend. They are lagging indicators, as they are based on past price data.   

Core Question: "What is the macro direction of the market?"

Examples: Moving Averages (MA), Moving Average Convergence Divergence (MACD).   

Momentum Indicators (Oscillators):

Function: Measure the velocity (speed and change) of price movements. They are designed to identify "overbought" or "oversold" conditions, where a move may be over-extended and due for a pullback or reversal.   

Core Question: "Is this a good price to enter the trade?"

Examples: Relative Strength Index (RSI), Stochastic Oscillator.   

Volatility Indicators:

Function: Measure the magnitude of price fluctuations, or the "range" of market behavior. They do not typically provide directional signals but rather define the market's state (trending vs. ranging).   

Core Question: "What is the market's current state and is it appropriate for my strategy?"

Examples: Bollinger Bands (BB), Average True Range (ATR).   

Volume Indicators:

Function: Measure market participation and the conviction behind a price move. A price move accompanied by high volume is considered more significant than one with low volume.   

Core Question: "Does the market agree with this price move?"

Examples: On-Balance Volume (OBV), Volume-Weighted Average Price (VWAP).   

Indicators are also classified by their implementation on a chart :   

Overlays: Plotted directly over the price on the main chart (e.g., Moving Averages, Bollinger Bands).   

Oscillators: Plotted in a separate pane, typically oscillating between fixed values (e.g., RSI, Stochastic).   

A well-designed system will typically select one indicator from each of the four functional categories to build a complete, logical signal (e.g., 1. Is the market trending? 2. Is the price currently oversold? 3. Is the trend strong? 4. Is volume confirming accumulation?).

Section 1.2: Mathematical Construction of Core Indicators
A developer must understand the underlying mathematics of an indicator to grasp its limitations and behavior.

1. Moving Averages (Trend)
Moving averages smooth out price data to create a single, clear trend line.   

Simple Moving Average (SMA): An arithmetic mean of prices over a specified period (n).   

Formula: SMA= 
n
P 
1
​
 +P 
2
​
 +⋯+P 
n
​
 
​
 , where P is the price at each period.   

Behavior: The SMA is the smoothest MA, making it ideal for identifying long-term, stable trends. Its slowness, however, means it is late to signal changes.   

Exponential Moving Average (EMA): A weighted average that gives greater importance to more recent price data, making it more responsive.   

Calculation: The EMA calculation is a three-step process for each period :   

Calculate the SMA: This is used for the first EMA value only.

Calculate the Multiplier: Multiplier= 
TimePeriod+1
2
​
 . For a 10-period EMA, this is  
10+1
2
​
 =0.1818.

Calculate the EMA: EMA=(Current_Close−EMA 
previous
​
 )×Multiplier+EMA 
previous
​
 .

This distinction is critical. The choice between an SMA and an EMA represents the developer's first explicit trade-off between Sensitivity and Noise. The EMA "captures momentum shifts sooner" but, as a direct consequence, also "generates more false signals in choppy markets". The SMA is slower to react but provides a more stable, less noisy signal.   

2. Relative Strength Index (RSI) (Momentum)
The RSI is a widely used momentum oscillator that measures the speed and change of price movements on a scale of 0 to 100. The calculation is a two-part process to smooth the results.   

RSI Step One (Initial Value): This is calculated for the first 14 periods.

First, calculate Average Gain and Average Loss over the lookback period (e.g., 14 days).

Average Gain= 
14
Sum of Gains
​
 

Average Loss= 
14
Sum of Losses
​
 

RS= 
Average Loss
Average Gain
​
 

$RSI_{StepOne} = 100 - \left$    

RSI Step Two (Smoothed Value): For every period after the first 14, a smoothing formula is applied to create a more stable index.

Average Gain 
Current
​
 = 
14
(Average Gain 
Previous
​
 ×13)+Current Gain
​
 

Average Loss 
Current
​
 = 
14
(Average Loss 
Previous
​
 ×13)+Current Loss
​
 

RS 
Smoothed
​
 = 
Average Loss 
Current
​
 
Average Gain 
Current
​
 
​
 

$RSI_{StepTwo} = 100 - \left$    

3. Stochastic Oscillator (Momentum)
The Stochastic Oscillator compares a security's closing price to its price range over a set period, operating on the assumption that prices tend to close near their highs in an uptrend and near their lows in a downtrend. It consists of two lines, %K and %D, and oscillates between 0 and 100.   

Fast Stochastic (%K): This line represents the current price relative to the period's range.

Formula: %K=( 
High 
n
​
 −Low 
n
​
 
Current_Close−Low 
n
​
 
​
 )×100    

n is the lookback period (typically 14). Low 
n
​
  is the lowest low in n periods, and High 
n
​
  is the highest high.

Slow Stochastic (%D): This is the "signal line" and is simply a 3-period SMA of the %K line, providing a smoothed signal.   

Formula: %D=3−period SMA of %K

4. Bollinger Bands (Volatility)
Bollinger Bands are a volatility-based overlay consisting of three lines: a middle band and two outer bands representing standard deviations from the middle.   

Middle Band: A Simple Moving Average, typically over 20 periods.   

Formula: Middle Band=20−period SMA

Upper Band: The middle band plus two standard deviations.   

Formula: Upper Band=20−period SMA+(20−period Standard Deviation×2)

Lower Band: The middle band minus two standard deviations.   

Formula: Lower Band=20−period SMA−(20−period Standard Deviation×2)

The key feature is that the bands dynamically adjust to volatility. They widen during volatile periods and contract (or "squeeze") during calm periods.   

5. On-Balance Volume (OBV) (Volume)
OBV is a leading momentum indicator that uses volume flow to predict price changes. It is a cumulative, running total based on three simple rules :   

If today's closing price is higher than yesterday's closing price:

Current OBV=Previous OBV+...[source](https://www.investmint.club/blog/what−is−the−obv−indicator−how−to−use−it−strategies/)OBV

The absolute numerical value of the OBV is unimportant; what matters is its direction, or slope. A rising OBV shows positive volume pressure (accumulation), while a falling OBV shows negative volume pressure (distribution).   

Indicator	Primary Function	Core Formula (Conceptual)	Default Parameters
Simple Moving Average (SMA)	Trend	SMA= 
n
∑(Close)
​
 	n=50 (medium), 200 (long)
Exponential Moving Average (EMA)	Trend	EMA=(Close−EMA 
prev
​
 )× 
n+1
2
​
 +EMA 
prev
​
 	n=12 (short), 26 (medium)
Relative Strength Index (RSI)	Momentum	RSI=100− 
1+( 
Avg Loss
Avg Gain
​
 )
100
​
 	n=14. Levels: 70 (Overbought), 30 (Oversold)
Stochastic Oscillator	Momentum	
%K= 
(High 
n
​
 −Low 
n
​
 )
(Close−Low 
n
​
 )
​
 ×100


%D=SMA(%K,3)

n=14 (for %K), 3 (for %D). Levels: 80, 20
Bollinger Bands (BB)	Volatility	
Middle=SMA(n)


Upper=Middle+(SD(n)×2)


Lower=Middle−(SD(n)×2)

n=20 (SMA), 2 (Standard Deviations)
On-Balance Volume (OBV)	Volume	OBV=OBV 
prev
​
 ±Volume (based on Close vs. Close 
prev
​
 )	N/A (Cumulative)

Part II: Architectures for Signal Generation
This section transitions from pure indicator calculation to practical, rule-based signal generation. A raw indicator value (e.g., "RSI is 25") is not a signal; a signal is an event (e.g., "RSI crossed above 30").

Section 2.1: Foundational Signal Strategies
These are the simplest, single-indicator logic systems. While often used as building blocks, they are notoriously unreliable on their own. A moving average crossover, for example, is often called the "Hello World of algos": a necessary starting point, but "useless in practice" when deployed in isolation due to a high number of false signals.   

Crossover Strategies:

Price-MA Crossover: A simple signal based on the price crossing a single moving average.

Buy Signal: Price crosses above the SMA (e.g., SMA-50).   

Sell Signal: Price crosses below the SMA.   

Double MA Crossover: This strategy uses a "fast" MA (e.g., 50-period) and a "slow" MA (e.g., 200-period) to reduce noise.   

Buy Signal ("Golden Cross"): The Fast MA crosses above the Slow MA.   

Sell Signal ("Death Cross"): The Fast MA crosses below the Slow MA.   

MACD Crossover: Based on the MACD line crossing its 9-period EMA signal line.

Buy Signal: MACD Line crosses above the Signal Line.   

Sell Signal: MACD Line crosses below the Signal Line.   

Threshold-Based Strategies (Mean Reversion):

RSI Overbought/Oversold: This strategy assumes an asset will revert to its mean.

Buy Signal: RSI crosses above the 30 level (exiting oversold).   

Sell Signal: RSI crosses below the 70 level (exiting overbought).   

Note: A common mistake is to trade as soon as the line enters the zone. The more conservative signal is generated when the line exits the zone, confirming a potential reversal in momentum.   

Stochastic Overbought/Oversold:

Buy Signal: %K line crosses above the 20 level.   

Sell Signal: %K line crosses below the 80 level.   

Volatility-Based Strategies:

Bollinger Band Bounce (Mean Reversion): The bands act as dynamic support and resistance.

Buy Signal: Price touches or bounces off the Lower Band.   

Sell Signal: Price touches or bounces off the Upper Band.   

Bollinger Band Squeeze (Breakout): This is a setup, not a signal.

Setup: The bands "squeeze" (narrow significantly), indicating a period of low volatility.   

Signal: A "squeeze" signals that a sharp price move (a breakout) is likely imminent. The strategy is to wait for the squeeze and then trade in the direction of the subsequent breakout.   

Divergence Analysis (Leading Signal): A divergence is a powerful, leading signal where the price and an indicator move in opposite directions, suggesting the current trend is weakening.

Bullish Divergence: Price makes a new low (or lower low), but a momentum (RSI, Stochastic, MACD) or volume (OBV) indicator makes a higher low. This signals that selling pressure is weakening, and a bullish reversal may be imminent.   

Bearish Divergence: Price makes a new high (or higher high), but the indicator makes a lower high. This signals that buying pressure is "exhausted," and a bearish reversal may be imminent.   

Section 2.2: Advanced Signal Refinement: The Confluence Model
This section directly addresses the failure of foundational strategies by "stacking the odds". A confluence model combines multiple, non-redundant indicators into a single, high-probability signal.   

The core principle is to solve the "false signal" problem. Single indicators are prone to failure in non-ideal market conditions (e.g., an RSI oversold signal will fail repeatedly in a strong downtrend). The solution is to use complementary indicators as filters. This requires avoiding the trap of "indicator redundancy" (e.g., using an RSI, a Stochastic, and a CCI together). While all three may agree, they are all measuring momentum; this is confirmation bias, not confluence.   

A robust system combines indicators from different categories (see Section 1.1) to validate a signal.

Confluence Strategy 1: Trend-Momentum Filter (MA + RSI)
This is the most common filter. It uses a long-term MA as a "trend filter" and the RSI for "entry timing". The goal is to only trade in the direction of the primary trend.   

Logic:

Filter (Trend): Identify the macro trend. (e.g., Price > 200-period EMA).

Entry (Momentum): Wait for a pullback to an optimal entry price. (e.g., RSI < 30).

Buy Signal (Pseudocode): IF (Price > EMA_200) AND (RSI crosses ABOVE 30)

Sell Signal (Pseudocode): IF (Price < EMA_200) AND (RSI crosses BELOW 70)

Result: This simple logic prevents the two most common amateur mistakes:

It prevents "catching a falling knife" (buying an RSI oversold signal in a strong downtrend).

It prevents "shorting a freight train" (selling an RSI overbought signal in a strong uptrend).

Confluence Strategy 2: Multi-Timeframe Confirmation
This strategy uses a higher timeframe (e.g., Daily chart) to establish a directional bias and a lower timeframe (e.g., 1-Hour chart) to fine-tune the entry.   

Logic:

Bias (e.g., Daily Chart): Determine the macro trend. (e.g., Is the Daily MACD bullish? Is Price > Daily EMA_50?). If yes, the bias for the day is "Longs Only."

Entry (e.g., 1-Hour Chart): Wait for a short-term pullback on the lower timeframe. (e.g., 1-Hour RSI < 30 or a 1-Hour MA Crossover).

Buy Signal (Pseudocode): Bias_Condition = (MACD_Daily_Line > MACD_Daily_Signal) AND (Price > EMA_50_Daily) Entry_Condition = (RSI_1H crosses ABOVE 30) IF (Bias_Condition is TRUE) AND (Entry_Condition is TRUE)

Result: This powerful technique aligns short-term entries with long-term institutional momentum, dramatically improving the probability of a trade by filtering out counter-trend "noise."

Confluence Strategy 3: The "Full Stack" Filter (EMA + ADX + RSI + OBV)
This is a professional-grade system that combines all four categories of indicators. Each component answers a distinct, critical question.   

Component Roles :   

EMA (Trend): Price > EMA. (Question: Is the macro trend up?)

ADX (Volatility/Filter): ADX > 25. (Question: Is the market trending? The ADX filters out low-volatility, "choppy" markets where trend strategies fail).

RSI (Momentum/Entry): RSI < 35. (Question: Is this an oversold/pullback entry point?)

OBV (Volume/Confirmation): OBV is rising. (Question: Is "smart money" accumulating on this dip, confirming the price?)

High-Probability Buy Signal (Pseudocode): Trend_OK = (Price > EMA_50) Filter_OK = (ADX > 25) Entry_OK = (RSI < 35) Confirm_OK = (OBV_Current > OBV_Previous) IF (Trend_OK AND Filter_OK AND Entry_OK AND Confirm_OK)

Result: This signal is vastly more reliable than any of its components in isolation. It will fire infrequently, but it demands that the market be in a strong uptrend, currently in a pullback, and that the pullback is being bought with significant volume—all simultaneously.

Strategy Name	Indicator 1 (Role)	Indicator 2 (Role)	Indicator 3 (Role)	Buy Signal Logic (Pseudocode)
Double MA Crossover	EMA(12) (Fast)	EMA(26) (Slow)	N/A	EMA(12) crosses ABOVE EMA(26)
RSI Overbought/Oversold	RSI(14) (Momentum)	N/A	N/A	RSI(14) crosses ABOVE 30
Bollinger Band Bounce	BB(20, 2) (Volatility)	N/A	N/A	Price touches Lower_Band
Trend-Momentum Filter	EMA(200) (Trend Filter)	RSI(14) (Entry)	N/A	(Price > EMA(200)) AND (RSI(14) crosses ABOVE 30)
Full Stack Confluence	EMA(50) (Trend)	ADX(14) (Filter)	RSI(14) (Entry)	(Price>EMA(50)) AND (ADX(14)>25) AND (RSI(14)<35) AND (OBV>OBV)

Part III: Implementation: Platform-Specific Scripting & API Integration
This section provides the practical, executable code to build the indicators and strategies developed in Parts I and II. The implementation is bifurcated into the two distinct architectures identified in the Executive Summary.

A developer must first make a foundational choice: is the goal to visualize a signal for a human, or automate the signal for a bot?

Feature	Architecture A: On-Platform	Architecture B: External API
Platforms	
IQ Option, Ex Nova 

Avalon (Alpaca archetype) , IQ Option (API) 

Method	On-Platform Script Editor	External API Client
Language	
QuadCode (Lua 5.3-based) 

Python 3.x 

Primary Goal	
Chart Visualization


(Creating indicators and alerts for a human trader) 

Full Automation


(Executing trades, managing portfolios, running ML models)

Key Library	
QuadCode Built-in Functions 

TA-Lib , iqoptionapi , alpaca-py 

Execution	
Manual (Human sees plotshape arrow, clicks "Buy") 

Automated (Code calls Iq.buy_digital_spot(...)) 


  
Section 3.1: Architecture A: On-Platform Scripting (IQ Option & Ex Nova via QuadCode)
This architecture is used to create custom indicators that run inside the IQ Option or Ex Nova trading platform. The scripting language is QuadCode (QSC), which is based on Lua 5.3. Scripts are added by navigating to the "Indicators" menu, selecting the "Scripts" tab, and adding a new script.   

Anatomy of a QuadCode Script
A QuadCode indicator script has a standard, declarative structure:

instrument {... } (Declaration): This block is mandatory. It defines the script's name (e.g., name = "My Custom SMA") and, most importantly, its display type: overlay = true plots it on the main price chart, while overlay = false plots it in a separate pane below the chart.   

input {... } (Parameters): This defines the user-configurable variables that appear in the indicator's settings menu. This allows a user to change parameters like the period, color, or source price without editing the code.   

Calculation (Logic): This is the core mathematical logic. QuadCode provides a "Popular Indicators Library" with built-in functions for most common indicators. This means developers do not need to re-implement the complex math from Part I; they simply call functions like sma(source, period) or rsi(source, period).   

plot {... } (Visualization): These are the functions that draw the final result on the chart. plot() draws a line , plot_candle() draws a full candle body , and plotshape() is used to draw signal arrows (e.g., a "Buy" or "Sell" signal).   

Indicator	QuadCode Function Syntax
Simple Moving Average	
sma(series, period) 

Exponential Moving Average	
ema(series, period) 

Relative Strength Index	
rsi(series, period) 

Stochastic Oscillator	
stochastic(series, k_period, d_period, smooth) 

Plot a Line	
plot(value, "Line Name", color, width) 

Plot a Shape (Signal)	
plotshape(condition, "Signal Name", style, location, color) 


  
QuadCode Example 1: Simple Moving Average (SMA)
This script creates a single, user-configurable SMA line overlaid on the price chart.

Lua
-- 1. Declaration
instrument {
    name = "Custom Simple Moving Average",
    short_name = "SMA",
    overlay = true -- Plot on the main chart
}

-- 2. User Inputs (Parameters)
input_group {
    "SMA Settings",
    period = input { default = 50, name = "Period", type = input.integer, min = 1 },
    src = input { default = close, name = "Source", type = input.source },
    line_color = input { default = "#2E77D1", name = "Line Color", type = input.color },
    line_width = input { default = 2, name = "Line Width", type = input.integer }
}

-- 3. Calculation
-- Use the built-in sma() function with the user's inputs
ma_value = sma(src, period)

-- 4. Visualization
-- Plot the calculated value as a line on the chart
plot(ma_value, "SMA", line_color, line_width)
QuadCode Example 2: Relative Strength Index (RSI)
This script creates a complete RSI oscillator in a separate pane, including the 70 and 30 overbought/oversold lines.

Lua
-- 1. Declaration
instrument {
    name = "Custom Relative Strength Index",
    short_name = "RSI",
    overlay = false -- Plot in a separate pane
}

-- 2. User Inputs (Parameters)
input_group {
    "RSI Settings",
    period = input { default = 14, name = "Period", type = input.integer, min = 1 },
    src = input { default = close, name = "Source", type = input.source },
    line_color = input { default = "#E74C3C", name = "RSI Color", type = input.color }
}

input_group {
    "Levels",
    ob_level = input { default = 70, name = "Overbought", type = input.integer },
    os_level = input { default = 30, name = "Oversold", type = input.integer }
}

-- 3. Calculation
rsi_value = rsi(src, period)

-- 4. Visualization
-- Plot the main RSI line
plot(rsi_value, "RSI", line_color, 2)

-- Plot the static Overbought (OB) and Oversold (OS) lines
plot(ob_level, "Overbought", "grey", 1)
plot(os_level, "Oversold", "grey", 1)
QuadCode Example 3: MA Crossover Signal System
This script implements the "Double MA Crossover" strategy from Part II. It calculates two MAs and uses plotshape() to draw a "Buy" or "Sell" arrow when they cross.

Lua
-- 1. Declaration
instrument {
    name = "MA Crossover Signals",
    short_name = "MA Cross",
    overlay = true -- Plot on the main chart
}

-- 2. User Inputs (Parameters)
input_group {
    "Moving Averages",
    fast_period = input { default = 10, name = "Fast Period", type = input.integer },
    slow_period = input { default = 20, name = "Slow Period", type = input.integer },
    src = input { default = close, name = "Source", type = input.source }
}

-- 3. Calculation
fast_ma = ema(src, fast_period)
slow_ma = ema(src, slow_period)

-- Define the crossover conditions
-- A crossover happens when the current fast_ma is above the slow_ma,
-- AND the previous fast_ma (fast_ma[1]) was below it.
buy_condition = fast_ma > slow_ma and fast_ma[1] <= slow_ma[1]
sell_condition = fast_ma < slow_ma and fast_ma[1] >= slow_ma[1]

-- 4. Visualization
-- Plot the MAs for reference
plot(fast_ma, "Fast MA", "green", 1)
plot(slow_ma, "Slow MA", "red", 1)

-- Plot the signal shapes
plotshape(buy_condition, "Buy Signal", shape.arrow_up, location.below_bar, "green", 0, 0)
plotshape(sell_condition, "Sell Signal", shape.arrow_down, location.above_bar, "red", 0, 0)
Section 3.2: Architecture B: External API Integration (Python & TA-Lib)
This architecture is designed for full automation. A Python script runs externally (on a local machine or server), pulls data from the broker via an API, performs calculations, and sends execution orders back to the API.

The Python Ecosystem
This model consists of two main component types:

The Calculation Engine (TA-Lib): The industry-standard open-source library for technical analysis is TA-Lib (Technical Analysis Library). It is a C library with a Python wrapper (talib). Its speed, stability, and comprehensive coverage of over 150 indicators make it the definitive choice for serious quantitative analysis. Calculations are not performed in pure Python, but are passed to the compiled C library, making them extremely fast.   

The Broker APIs (Execution): These are the libraries that communicate with the broker.

Alpaca (alpaca-py): A modern, API-first brokerage built for this exact purpose.   

IQ Option (iqoptionapi): An unofficial but functional Python wrapper for the IQ Option API. It allows for programmatic execution, such as Iq.buy_digital_spot(...).   

Indicator	TA-Lib Python Function Syntax	Required Data Inputs
Simple Moving Average	output = talib.SMA(close_prices, timeperiod=20)	
close_prices (NumPy array) 

Exponential Moving Average	output = talib.EMA(close_prices, timeperiod=20)	
close_prices (NumPy array) 

Relative Strength Index	output = talib.RSI(close_prices, timeperiod=14)	
close_prices (NumPy array) 

Stochastic Oscillator	slowk, slowd = talib.STOCH(high, low, close,...)	
high, low, close (NumPy arrays) 

Bollinger Bands	upper, middle, lower = talib.BBANDS(close,...)	
close_prices (NumPy array) 

On-Balance Volume	output = talib.OBV(close_prices, volume)	
close_prices, volume (NumPy arrays) 


  
Python Example 1: Calculating Indicators with TA-Lib
This script demonstrates the foundational step: fetching historical data, loading it into a Pandas DataFrame, and applying TA-Lib functions to create new indicator columns.

Python
import pandas as pd
import numpy as np
import talib

# This example assumes you have a CSV file with historical data.
# In a real system, you would fetch this data from the broker API.
# (e.g., Iq.get_candles(asset, interval, count, endtime))

# 1. Load Data
# Data must have 'open', 'high', 'low', 'close', 'volume' columns
df = pd.read_csv('EURUSD_1M_data.csv')

# 2. Get NumPy arrays (TA-Lib requires NumPy, not Pandas Series)
# It is critical to ensure data is in float format
close_prices = df['close'].values.astype(float)
high_prices = df['high'].values.astype(float)
low_prices = df['low'].values.astype(float)
volume = df['volume'].values.astype(float)

# 3. Calculate Indicators
# Note: TA-Lib functions will return NaN for the initial "lookback"
# period (e.g., the first 19 values of a 20-period SMA).

# Calculate a 50-period SMA
df['sma_50'] = talib.SMA(close_prices, timeperiod=50)

# Calculate a 200-period EMA
df['ema_200'] = talib.EMA(close_prices, timeperiod=200)

# Calculate a 14-period RSI
df['rsi_14'] = talib.RSI(close_prices, timeperiod=14)

# Calculate Bollinger Bands (20-period, 2 std dev)
# This returns three separate arrays
df['bb_upper'], df['bb_middle'], df['bb_lower'] = talib.BBANDS(
    close_prices, 
    timeperiod=20, 
    nbdevup=2, 
    nbdevdn=2
)

# Calculate OBV
df['obv'] = talib.OBV(close_prices, volume)

# Display the result
print(df.tail())
Python Example 2: Generating Vectorized Signal Logic
This script builds on Example 1. It demonstrates how to translate the "Confluence Strategy 1" (MA + RSI) into a discrete signal column using NumPy's where() function. This "vectorized" approach is vastly more efficient than iterating through the DataFrame with a for loop.

Python
import pandas as pd
import numpy as np
import talib

# (Assume df is the DataFrame from Example 1, with indicators calculated)
df = pd.read_csv('EURUSD_1M_with_indicators.csv') # Placeholder

# 1. Define the logical conditions for the confluence strategy
# Strategy: (Price > 200-EMA) AND (RSI < 30)
buy_condition = (
    (df['close'] > df['ema_200']) &  # Trend Filter
    (df['rsi_14'] < 30)             # Entry Signal
)

# Strategy: (Price < 200-EMA) AND (RSI > 70)
sell_condition = (
    (df['close'] < df['ema_200']) &  # Trend Filter
    (df['rsi_14'] > 70)             # Entry Signal
)

# 2. Create the final signal column
# Use np.where(condition, value_if_true, value_if_false)
# 1 = Buy, -1 = Sell, 0 = Hold
df['signal'] = np.where(buy_condition, 1, 0)
df['signal'] = np.where(sell_condition, -1, df['signal'])

# Display signals (1 or -1)
print(df[df['signal']!= 0])
Python Example 3: Signal-to-Execution (Conceptual)
This conceptual script shows the final piece of the puzzle: monitoring the signal from Example 2 and placing a trade via the broker API. This example uses the iqoptionapi.

Python
from iqoptionapi.stable_api import IQ_Option
import time
import pandas as pd
import numpy as np
import talib

# (Global variables for the bot)
Iq = IQ_Option("email", "password")
Iq.connect()
asset = "EURUSD"
amount = 10
duration = 1  # 1 minute

def get_latest_data_and_signal():
    # 1. Fetch live data
    candles = Iq.get_candles(asset, 60, 250, time.time()) # 250 1-min candles
    
    # 2. Load into DataFrame
    df = pd.DataFrame(candles)
    close_prices = df['close'].values.astype(float)
    
    # 3. Calculate Indicators
    df['ema_200'] = talib.EMA(close_prices, timeperiod=200)
    df['rsi_14'] = talib.RSI(close_prices, timeperiod=14)
    
    # 4. Generate Signal
    # A more robust signal checks for a state change (a crossover).
    # We check the last two candles to see if the RSI just crossed the threshold.
    is_uptrend = df['close'].iloc[-1] > df['ema_200'].iloc[-1]
    is_downtrend = df['close'].iloc[-1] < df['ema_200'].iloc[-1]

    # Buy signal: In an uptrend AND RSI just crossed *above* 30
    buy_condition = is_uptrend and (df['rsi_14'].iloc[-2] < 30) and (df['rsi_14'].iloc[-1] >= 30)
    sell_condition = is_downtrend and (df['rsi_14'].iloc[-2] > 70) and (df['rsi_14'].iloc[-1] <= 70)

    if buy_condition:
        return "call"
    elif sell_condition:
        return "put"
    return None

# --- Main Bot Loop ---
while True:
    signal = get_latest_data_and_signal()
    
    if signal == "call":
        print("Buy Signal Detected. Executing CALL.")
        # Execute trade via API 
        Iq.buy_digital_spot(asset, amount, signal, duration)
        
    elif signal == "put":
        print("Sell Signal Detected. Executing PUT.")
        # Execute trade via API 
        Iq.buy_digital_spot(asset, amount, signal, duration)
        
    time.sleep(60) # Wait for the next candle
Part IV: From Indicators to Automated Systems: A Framework for Refinement
This final section addresses the "refine" aspect of the query, moving beyond static, rule-based logic into a dynamic, data-driven framework. The strategies in Part II are manual refinements. The ultimate refinement is to use machine learning (ML) to discover the optimal, non-linear patterns that define a "signal."

Section 4.1: The Machine Learning Workflow for Signal Generation
In a modern quantitative system, the indicators from Part I are not treated as direct signal generators. Instead, they are reframed as "features"—inputs for a machine learning model. The ML model then learns the complex, hidden relationships between these features and future price movements.   

The Machine Learning for Trading (ML4T) workflow typically follows these steps :   

Data Collection: Aggregate vast amounts of historical data (price, volume, fundamental, etc.).   

Financial Feature Engineering: This is the new role of indicators. Instead of just calculating an EMA and an RSI, the system calculates all of them (RSI, MACD, OBV, ATR, various MAs, Stochastics, etc.). This creates a wide "feature set" that numerically describes the market's state at any given candle.   

Model Selection & Training: This feature set is fed to a supervised learning model (e.g., Logistic Regression, Random Forest, Gradient Boosting). The model is trained on a defined target, such as, "Will the price be higher in 5 candles? (Yes/No)" or "What will the % return be in 20 candles?"   

Backtesting & Portfolio Optimization: The model's predictions (e.g., "75% probability of 'Yes'") become the new, refined trading signal. This signal is then rigorously backtested on out-of-sample data, and its statistical quality is evaluated using metrics like accuracy, balanced accuracy, and F1-score.   

This approach fundamentally shifts the development paradigm. A manual confluence strategy (Part II) is a human guessing at a good set of rules (e.g., IF RSI < 30 AND Price > EMA). This is limited by the human's ability to test combinations.

The ML approach, by contrast, discovers the optimal rules from the data. The model may learn a far more complex and effective pattern, such as: "An RSI of 45 (not 30) is actually the most bullish signal, but only if the ADX is below 15 (low volatility) and the OBV has been rising for three consecutive candles." This is a non-linear, non-obvious pattern that a human would likely never find, but which a machine can identify as statistically predictive. This is the true path from building a simple "indicator script" to refining a genuine "algorithmic trading system."   

Section 4.2: Final Recommendations and System Architecture
This report has detailed the two primary architectures for building indicator-based systems:

The Visualizer (QuadCode/Lua): This path is for traders who want to create custom, on-chart visual aids for the IQ Option / Ex Nova platforms. The goal is to improve manual trading decisions by creating novel indicators or clear signals (e.g., crossover arrows). The process is fast, visual, and contained entirely within the platform.

The Automator (Python/TA-Lib): This path is for developers building fully automated trading bots for API-driven brokers (like Alpaca or the IQ Option API). The goal is execution, not visualization. This architecture is infinitely more powerful, scalable, and is the required foundation for advanced backtesting and machine learning refinement.

Building an indicator is the first step. Building a system requires a rigorous focus on confluence, signal logic, and, most importantly, statistical validation. Over-reliance on any single indicator, or even a static set of indicators, without a proper risk management and backtesting framework is a common path to failure. The most robust refinement comes from moving from static rules to a dynamic, data-driven system that can learn and adapt.   


forexfactory.com
Revised iqoption script | Forex Factory
Abre em uma nova janela

tracxn.com
Top startups in Investment Tech in Caribbean (Jul, 2025) - Tracxn
Abre em uma nova janela

forexfactory.com
Script for IQoption and Exnova - Forex Factory
Abre em uma nova janela

github.com
Muhammad-1990/iqoption: IQoption custom indicator scripts - GitHub
Abre em uma nova janela

stackoverflow.com
trading - IQOption Script | QuadCode - Stack Overflow
Abre em uma nova janela

quadcode-tech.github.io
Script Basics - Quadcode - GitHub Pages
Abre em uma nova janela

reddit.com
Recommend: Trading Platforms that you can run scripts and return live data (via API) : r/investing - Reddit
Abre em uma nova janela

reddit.com
Python developers -- what broker and api do you use? : r/algotrading - Reddit
Abre em uma nova janela

alpaca.markets
Alpaca - Developer-first API for Stock, Options, Crypto Trading
Abre em uma nova janela

iqoptionapi.github.io
Digital - iqoptionapi document
Abre em uma nova janela

github.com
iqoptionapi/iqoptionapi: IQ Option API (Python 3.7.2 ... - GitHub
Abre em uma nova janela

tradeciety.com
How To Combine The Best Indicators And Avoid Wrong Signals - - Tradeciety
Abre em uma nova janela

reddit.com
Confirmation Bias + Multiple Indicators = Short trading career : r/TradingView - Reddit
Abre em uma nova janela

tradingview.com
Trading Strategies & Indicators Built by TradingView Community
Abre em uma nova janela

medium.com
Multi-Indicator Trend Confirmation and Reversal Quantitative ...
Abre em uma nova janela

investopedia.com
7 Technical Indicators to Build a Trading Tool Kit - Investopedia
Abre em uma nova janela

luxalgo.com
Technical Indicators: Types and How They Work - LuxAlgo
Abre em uma nova janela

altrady.com
Understanding the 4 Types of Technical Indicators - Altrady
Abre em uma nova janela

investopedia.com
Moving Average (MA): Purpose, Uses, Formula, and Examples
Abre em uma nova janela

investopedia.com
Understanding Technical Indicators: Types, Uses, and Key Examples - Investopedia
Abre em uma nova janela

fidelity.com
Understanding Indicators in Technical Analysis - Fidelity Investments
Abre em uma nova janela

oanda.com
Moving averages for trend-following trading strategies - Oanda
Abre em uma nova janela

ninjatrader.com
Identifying Trend With Moving Averages | Futures Trading - NinjaTrader
Abre em uma nova janela

trendspider.com
Moving Average Crossover Strategies: A Complete Guide - TrendSpider
Abre em uma nova janela

investopedia.com
How To Use a Moving Average to Buy Stocks - Investopedia
Abre em uma nova janela

investopedia.com
Relative Strength Index (RSI): What It Is, How It Works, and Formula - Investopedia
Abre em uma nova janela

investopedia.com
Master the Stochastic Oscillator: Definition, Functionality & Calculation
Abre em uma nova janela

britannica.com
Bollinger Bands Explained: Formula & Trading Strategies ...
Abre em uma nova janela

chartmill.com
Navigating the Volatility: Bollinger Bands Explained | ChartMill.com
Abre em uma nova janela

schwab.com
Bollinger Bands: What They Are and How to Use Them | Charles Schwab
Abre em uma nova janela

investopedia.com
On-Balance Volume (OBV): How It Works and How to Use It - Investopedia
Abre em uma nova janela

corporatefinanceinstitute.com
On-Balance Volume Indicator (OBV) - Definition, Formula - Corporate Finance Institute
Abre em uma nova janela

xs.com
On-Balance Volume (OBV): Formula, Strategy, and Benefits - XS
Abre em uma nova janela

alchemymarkets.com
On Balance Volume (OBV) Explained With Examples - Alchemy Markets
Abre em uma nova janela

reddit.com
Moving average crossover strategy
Abre em uma nova janela

luxalgo.com
2 Moving Average Crossover Strategies - Explained - LuxAlgo
Abre em uma nova janela

kavout.com
Trading Signals and Technical Indicators for Effective Market Scanning - Kavout
Abre em uma nova janela

luxalgo.com
RSI Overbought and Oversold Signals Explained - LuxAlgo
Abre em uma nova janela

oanda.com
A Complete Understanding of the RSI | Trading Knowledge | OANDA | US
Abre em uma nova janela

macroption.com
RSI Overbought-Oversold with Confirmation - Macroption
Abre em uma nova janela

fidelity.com
What Are Bollinger Bands? - Fidelity Investments
Abre em uma nova janela

blog.quantinsti.com
Bollinger Bands Explained: Trading Strategy, Formula, Calculation and More
Abre em uma nova janela

quantifiedstrategies.com
RSI Trading Strategy (91% Win Rate): Backtest, Indicator, And Settings - QuantifiedStrategies.com
Abre em uma nova janela

titanfx.com
Combining technical indicators to trade more effectively - Titan FX
Abre em uma nova janela

tradeciety.com
How To Combine The Best Indicators And Avoid Wrong Signals -
Abre em uma nova janela

luxalgo.com
5 Steps to Confirm Entries with Multi-Timeframes - LuxAlgo
Abre em uma nova janela

quadcode-tech.github.io
Popular Indicators Library | Quadcode Script - GitHub Pages
Abre em uma nova janela

github.com
TA-Lib/ta-lib-python: Python wrapper for TA-Lib (http://ta-lib.org/). - GitHub
Abre em uma nova janela

github.com
sumanblack666/IQ-Option-Lua-scripts - GitHub
Abre em uma nova janela

github.com
danimaffei32/iqoption_scripts: Scripts for IQ Option platform - GitHub
Abre em uma nova janela

quadcode-tech.github.io
Your First Indicator | Quadcode Script
Abre em uma nova janela

scribd.com
Binary Options Hunt - Quadcode Script 1.1. - Scribd
Abre em uma nova janela

ta-lib.org
TA-Lib - Technical Analysis Library
Abre em uma nova janela

ta-lib.github.io
Examples - TA-Lib : Technical Analysis Library
Abre em uma nova janela

fmz.com
talib.EMA - Syntax Manual
Abre em uma nova janela

campus.datacamp.com
Create moving average and RSI features | Python
Abre em uma nova janela

stackoverflow.com
How does talib calculate RSI (Relative Strength Index)? - Stack Overflow
Abre em uma nova janela

fmz.com
talib.OBV - Syntax Manual
Abre em uma nova janela

trendspider.com
How to Apply Machine Learning to Investing or Trading | TrendSpider Learning Center
Abre em uma nova janela

github.com
stefan-jansen/machine-learning-for-trading: Code for ... - GitHub
Abre em uma nova janela

academic.oup.com
Statistical Predictions of Trading Strategies in Electronic Markets - Oxford Academic
Abre em uma nova janela

macrosynergy.com
How to measure the quality of a trading signal | Macrosynergy