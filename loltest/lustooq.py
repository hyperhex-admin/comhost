import requests
import pandas as pd
from io import StringIO
from datetime import datetime

def get_scrap_prices():
    # Tickers: HG.F (Copper), Q8.F (Aluminum), C-.F (Steel Scrap Turkey)
    tickers = ['GC.F']
    ticker_str = ",".join(tickers).lower()
    
    # Stooq URL for latest CSV data (Open, High, Low, Close/Last)
    url = f"https://stooq.com/q/l/?s={ticker_str}&f=sd2t2ohlcv&h&e=csv"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        # Read CSV into DataFrame
        df = pd.read_csv(StringIO(response.text))
        
        # Rename columns for clarity in your business
        rename_map = {
            'Symbol': 'Ticker',
            'Open': 'Market_Open',
            'Close': 'Current_Price',
            'Date': 'Trade_Date',
            'Time': 'Trade_Time'
        }
        df = df.rename(columns=rename_map)
        
        return df[['Ticker', 'Trade_Date', 'Trade_Time', 'Market_Open', 'Current_Price']]

    except Exception as e:
        print(f"Error fetching data: {e}")
        return None

# Execute
prices = get_scrap_prices()
if prices is not None:
    print(prices)