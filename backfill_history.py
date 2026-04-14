import time
import concurrent.futures
from fetcher import fetch_historical, get_metals
from database import init_db, save_price_record


def backfill_single_metal(symbol: str, name: str) -> tuple:
    print(f"Fetching {name} ({symbol})...", end=" ", flush=True)
    
    df = fetch_historical(symbol, days=365)
    if df is None or df.empty:
        print("No data")
        return symbol, 0
    
    saved = 0
    for _, row in df.iterrows():
        price_date = row['PriceDate']
        if hasattr(price_date, 'strftime'):
            price_date = price_date.strftime('%Y-%m-%d')
        else:
            price_date = str(price_date)[:10]
        
        record = {
            'Ticker': symbol,
            'PriceDate': price_date,
            'CaptureTime': None,
            'OpenPrice': row['OpenPrice'],
            'HighPrice': row['HighPrice'],
            'LowPrice': row['LowPrice'],
            'ClosePrice': row['ClosePrice'],
            'Volume': int(row.get('Volume', 0))
        }
        if save_price_record(record):
            saved += 1
    
    print(f"Saved {saved}")
    return symbol, saved


def backfill_all(max_workers: int = 5) -> dict:
    print("=" * 60)
    print("Historical Data Backfill (Parallel)")
    print("=" * 60)
    
    init_db()
    metals = get_metals()
    
    results = {}
    
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(backfill_single_metal, symbol, name): name 
            for name, symbol in metals.items()
        }
        
        for future in concurrent.futures.as_completed(futures):
            symbol, saved = future.result()
            results[symbol] = saved
    
    total = sum(results.values())
    
    print(f"\n{'=' * 60}")
    print(f"Backfill complete: {total} total records")
    print("=" * 60)
    
    return results


def backfill_single(name: str, symbol: str) -> tuple:
    return backfill_single_metal(symbol, name)


if __name__ == "__main__":
    backfill_all()
