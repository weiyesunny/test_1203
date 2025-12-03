# Shanghai Index Predictor

A simple dual moving average model to predict Shanghai Composite Index for the next 7 days.

## Features

- Uses past year's daily data
- Dual moving average model (MA5 and MA20)
- Predicts next 7 trading days
- Visualizes results with English labels

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python predictor.py
```

## Output

- Console output showing current status and predictions
- `prediction_result.png`: Visualization chart showing historical data and predictions

## Model Description

The dual moving average model uses:
- **Short-term MA (5 days)**: Captures recent trends
- **Long-term MA (20 days)**: Captures overall trends
- **Signal**: When MA5 > MA20 = Bullish; When MA5 < MA20 = Bearish
- **Prediction**: Based on recent price trends and MA crossover signals

