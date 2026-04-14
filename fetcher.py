import requests
import pandas as pd
from datetime import datetime
import time
from config import get_metals


def fetch_single_stooq(ticker: str, timeout: int = 30) -> dict | None:
    url = f'https://stooq.com/q/l/?s={ticker.lower()}&f=sd2t2ohlcv&h&e=csv'
    
    try:
        response = requests.get(url, timeout=timeout)
        
        if response.status_code != 200:
            return None
        
        lines = response.text.strip().split('\r\n')
        if len(lines) < 2:
            return None
        
        data = lines[1].split(',')
        
        if len(data) < 8:
            return None
        
        close_val = data[6].strip()
        if close_val == 'N/D' or not close_val:
            return None
        
        return {
            'Ticker': data[0].strip(),
            'Date': data[1].strip(),
            'Time': data[2].strip(),
            'Open': float(data[3]) if data[3] != 'N/D' else 0,
            'High': float(data[4]) if data[4] != 'N/D' else 0,
            'Low': float(data[5]) if data[5] != 'N/D' else 0,
            'Close': float(close_val),
            'Volume': int(data[7]) if data[7].strip() else 0
        }
    
    except Exception:
        return None


def fetch_all_prices(tickers: list = None) -> pd.DataFrame:
    if tickers is None:
        metals = get_metals()
        tickers = list(metals.values())
    
    results = []
    
    for ticker in tickers:
        data = fetch_single_stooq(ticker)
        if data:
            results.append(data)
    
    if results:
        return pd.DataFrame(results)
    return pd.DataFrame(columns=['Ticker', 'Date', 'Time', 'Open', 'High', 'Low', 'Close', 'Volume'])


def fetch_current_prices() -> pd.DataFrame | None:
    df = fetch_all_prices()
    return df if not df.empty else None


def display_prices(df: pd.DataFrame) -> None:
    if df is None or df.empty:
        print("No data from Stooq")
        return
    
    print(f"\n{'='*60}")
    print(f"Stooq Metal Prices - {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*60}\n")
    
    for _, row in df.iterrows():
        ticker = str(row['Ticker'])
        name = get_metal_display_name(ticker)
        print(f"{name:20} | Close: ${row['Close']:>10.2f} | Vol: {row['Volume']:>8,}")
    
    print()


def get_metal_display_name(ticker: str) -> str:
    metals = get_metals()
    for name, t in metals.items():
        if t.lower() == ticker.lower():
            return name
    return ticker


def fetch_and_save() -> int:
    from database import save_price_record
    
    df = fetch_current_prices()
    if df is None or df.empty:
        return 0
    
    saved = 0
    for _, row in df.iterrows():
        record = {
            'Ticker': row['Ticker'],
            'PriceDate': row['Date'],
            'CaptureTime': row['Time'],
            'OpenPrice': row['Open'],
            'HighPrice': row['High'],
            'LowPrice': row['Low'],
            'ClosePrice': row['Close'],
            'Volume': row['Volume']
        }
        if save_price_record(record):
            saved += 1
    
    return saved


if __name__ == "__main__":
    from database import init_db
    
    init_db()
    df = fetch_current_prices()
    
    if df is not None and not df.empty:
        display_prices(df)
        saved = fetch_and_save()
        print(f"Saved {saved} records")
    else:
        print("No data from Stooq")
