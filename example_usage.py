import nse_data_fetcher as nse
from intraday_prediction_model import IntradayPredictionModel
import pandas as pd

def main():
    """
    Example usage of the Intraday Trading Prediction Model
    """
    allstocks = pd.read_csv('AllOptionsStocks.csv')
    #ticker_symbol = row['Symbol']
    # Configuration
    ticker_symbol = 'ABB.NS'  # Change to your desired stock
    higher_timeframe = '30m'       # Primary timeframe: 30m or 1h
    lower_timeframe = '5m'         # Confirmation timeframe: 15m or 5m
    time_period = '30d'            # Data period to fetch
    
    print(f"=== Intraday Trading Prediction for {ticker_symbol} ===\n")
    
    # Fetch data for both timeframes
    print(f"Fetching data for {higher_timeframe} timeframe...")
    higher_df = nse.fetch_data(ticker_symbol, higher_timeframe, time_period)
    higher_df = higher_df.sort_index(ascending=True)  # Sort ascending for analysis
    
    print(f"Fetching data for {lower_timeframe} timeframe...")
    lower_df = nse.fetch_data(ticker_symbol, lower_timeframe, time_period)
    lower_df = lower_df.sort_index(ascending=True)  # Sort ascending for analysis
    
    print(f"\nData fetched successfully!")
    print(f"Higher timeframe ({higher_timeframe}): {len(higher_df)} candles")
    print(f"Lower timeframe ({lower_timeframe}): {len(lower_df)} candles\n")
    
    # Initialize the prediction model
    model = IntradayPredictionModel(higher_timeframe, lower_timeframe)
    
    # Make prediction
    print("Running three-level validation analysis...\n")
    prediction = model.predict(higher_df, lower_df)
    
    # Display results
    summary = model.get_summary(prediction)
    print(summary)
    
    # Print final recommendation
    print("\n" + "="*50)
    print(f"FINAL RECOMMENDATION: {prediction['final_decision']}")
    print("="*50)
    
    # Optional: Send notification
    # from Sendnotification import send_telegram_notification
    # message = f"Intraday Prediction for {ticker_symbol}\n{summary}\nFinal Decision: {prediction['final_decision']}"
    # send_telegram_notification(message)


if __name__ == "__main__":
    main()
