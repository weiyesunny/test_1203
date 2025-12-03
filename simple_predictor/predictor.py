#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Shanghai Index Predictor using Dual Moving Average Model
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import akshare as ak

# Configuration
INDEX_SYMBOL = 'sh000001'  # Shanghai Composite Index code
SHORT_WINDOW = 5  # Short-term moving average (5 days)
LONG_WINDOW = 20  # Long-term moving average (20 days)
PREDICTION_DAYS = 7  # Predict next 7 days

def fetch_data():
    """Fetch real Shanghai Index data from akshare"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=400)  # Get more data to ensure we have enough
    
    start_str = start_date.strftime('%Y%m%d')
    end_str = end_date.strftime('%Y%m%d')
    
    print(f"Fetching real Shanghai Index data from {start_date.date()} to {end_date.date()}...")
    
    try:
        # Fetch Shanghai Composite Index data
        df = ak.stock_zh_index_daily(symbol=INDEX_SYMBOL)
        
        # Filter date range
        df['date'] = pd.to_datetime(df['date'])
        df = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
        df = df.set_index('date')
        
        # Rename columns to standard format
        df = df.rename(columns={
            'open': 'Open',
            'high': 'High',
            'low': 'Low',
            'close': 'Close',
            'volume': 'Volume'
        })
        
        # Select only needed columns
        df = df[['Open', 'High', 'Low', 'Close', 'Volume']]
        
        # Sort by date
        df = df.sort_index()
        
        # Keep only last year of data
        df = df.tail(252)  # Approximately 252 trading days in a year
        
        print(f"Real data fetched: {len(df)} trading days")
        
        if len(df) < LONG_WINDOW:
            raise ValueError(f"Not enough data. Need at least {LONG_WINDOW} days.")
        
        return df
        
    except Exception as e:
        print(f"Error fetching data: {e}")
        raise

def calculate_moving_averages(data):
    """Calculate short and long term moving averages"""
    data['MA_Short'] = data['Close'].rolling(window=SHORT_WINDOW).mean()
    data['MA_Long'] = data['Close'].rolling(window=LONG_WINDOW).mean()
    return data

def predict_future(data):
    """Simple prediction based on dual moving average trend"""
    # Get the last known values
    last_price = data['Close'].iloc[-1]
    last_ma_short = data['MA_Short'].iloc[-1]
    last_ma_long = data['MA_Long'].iloc[-1]
    
    # Calculate recent trend
    recent_data = data.tail(10)
    price_trend = (recent_data['Close'].iloc[-1] - recent_data['Close'].iloc[0]) / 10
    
    # Predict based on MA crossover signal and trend
    signal = last_ma_short - last_ma_long
    
    # Simple linear projection
    predictions = []
    current_price = last_price
    
    for i in range(1, PREDICTION_DAYS + 1):
        # Adjust prediction based on signal strength
        adjustment = (signal / last_price) * 0.01  # 1% adjustment factor
        predicted_change = price_trend + (last_price * adjustment)
        current_price = current_price + predicted_change
        predictions.append(current_price)
    
    return predictions

def visualize_results(data, predictions):
    """Visualize historical data and predictions"""
    # Prepare prediction dates
    last_date = data.index[-1]
    pred_dates = pd.date_range(start=last_date + timedelta(days=1), 
                                periods=PREDICTION_DAYS, 
                                freq='B')  # Business days
    
    # Create figure
    plt.figure(figsize=(14, 8))
    
    # Plot 1: Full historical data with moving averages
    plt.subplot(2, 1, 1)
    plt.plot(data.index, data['Close'], label='Close Price', linewidth=2, alpha=0.8)
    plt.plot(data.index, data['MA_Short'], label=f'MA{SHORT_WINDOW}', linewidth=1.5, alpha=0.7)
    plt.plot(data.index, data['MA_Long'], label=f'MA{LONG_WINDOW}', linewidth=1.5, alpha=0.7)
    plt.title('Shanghai Index - Historical Data with Dual Moving Averages', fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Index Value')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    # Plot 2: Recent data with predictions
    plt.subplot(2, 1, 2)
    recent_data = data.tail(60)  # Last 60 days
    plt.plot(recent_data.index, recent_data['Close'], label='Historical Close', 
             linewidth=2, marker='o', markersize=3, alpha=0.8)
    plt.plot(pred_dates, predictions, label='Predicted (Next 7 days)', 
             linewidth=2, marker='s', markersize=5, linestyle='--', color='red', alpha=0.8)
    
    plt.title('Shanghai Index - Recent Performance and 7-Day Prediction', fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Index Value')
    plt.legend()
    plt.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('/Users/weiye/test_1203/test_1203/simple_predictor/prediction_result.png', dpi=300)
    print(f"\nVisualization saved to: prediction_result.png")
    plt.show()

def main():
    """Main execution function"""
    print("=" * 60)
    print("Shanghai Index Dual Moving Average Predictor")
    print("=" * 60)
    
    # Fetch data
    data = fetch_data()
    print(f"Data fetched: {len(data)} trading days")
    
    # Calculate moving averages
    data = calculate_moving_averages(data)
    
    # Display current status
    last_close = data['Close'].iloc[-1]
    last_ma_short = data['MA_Short'].iloc[-1]
    last_ma_long = data['MA_Long'].iloc[-1]
    
    print(f"\nCurrent Status (as of {data.index[-1].date()}):")
    print(f"  Close Price: {last_close:.2f}")
    print(f"  MA{SHORT_WINDOW}: {last_ma_short:.2f}")
    print(f"  MA{LONG_WINDOW}: {last_ma_long:.2f}")
    
    if last_ma_short > last_ma_long:
        print(f"  Signal: BULLISH (MA{SHORT_WINDOW} > MA{LONG_WINDOW})")
    else:
        print(f"  Signal: BEARISH (MA{SHORT_WINDOW} < MA{LONG_WINDOW})")
    
    # Make predictions
    predictions = predict_future(data)
    
    print(f"\n7-Day Predictions:")
    for i, pred in enumerate(predictions, 1):
        print(f"  Day {i}: {pred:.2f}")
    
    # Visualize
    visualize_results(data, predictions)
    
    print("\n" + "=" * 60)
    print("Prediction complete!")
    print("=" * 60)

if __name__ == "__main__":
    main()

