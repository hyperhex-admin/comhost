import requests
import pandas as pd
from io import StringIO

def get_stooq_proxy_prices():
    # Stooq uses HG.F (COMEX Copper) and Q8.F (Aluminum) instead of LME tickers
    tickers = ['HG.F', 'Q8.F']
    ticker_str = ",".join(tickers).lower()
    
    # f=sd2t2ohlcv pulls Date, Time, Open, High, Low, Close, Volume
    url = f"https://stooq.com/q/l/?s={ticker_str}&f=sd2t2ohlcv&h&e=csv"
    
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        df = pd.read_csv(StringIO(response.text))
        
        rename_map = {
            'Symbol': 'Ticker',
            'Open': 'Market_Open',
            'Close': 'Current_Price',
            'Date': 'Trade_Date',
            'Time': 'Trade_Time'
        }
        df = df.rename(columns=rename_map)
        
        # Add a custom column so the Finance IT team knows the exact metal type
        metal_names = {'HG.F': 'Copper_Proxy', 'Q8.F': 'Aluminum_Proxy'}
        df['Metal_Type'] = df['Ticker'].map(metal_names)
        
        return df[['Ticker', 'Metal_Type', 'Trade_Date', 'Trade_Time', 'Market_Open', 'Current_Price']]

    except Exception as e:
        print(f"Error fetching Stooq data: {e}")
        return None

# Execute the Stooq script
proxy_prices = get_stooq_proxy_prices()
if proxy_prices is not None:
    print(proxy_prices)