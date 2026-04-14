import sqlite3
from datetime import datetime
from typing import Dict, Optional
import pandas as pd
from config import get_config

_db_path = "metal_prices.db"


def get_db_connection():
    return sqlite3.connect(_db_path)


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS MetalPrices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Ticker VARCHAR(10) NOT NULL,
            PriceDate DATE NOT NULL,
            CaptureTime TIME,
            OpenPrice FLOAT,
            HighPrice FLOAT,
            LowPrice FLOAT,
            ClosePrice FLOAT,
            Volume INTEGER,
            CaptureTimestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(Ticker, PriceDate)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS PriceSnapshots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Ticker VARCHAR(10) NOT NULL,
            SnapshotTime DATETIME NOT NULL,
            OpenPrice FLOAT,
            HighPrice FLOAT,
            LowPrice FLOAT,
            ClosePrice FLOAT,
            IsMidday BOOLEAN DEFAULT 0,
            UNIQUE(Ticker, SnapshotTime)
        )
    """)
    
    conn.commit()
    conn.close()


def save_price_record(record: Dict) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO MetalPrices 
            (Ticker, PriceDate, CaptureTime, OpenPrice, HighPrice, LowPrice, ClosePrice, Volume)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            record['Ticker'],
            record['PriceDate'],
            record.get('CaptureTime'),
            record.get('OpenPrice'),
            record.get('HighPrice'),
            record.get('LowPrice'),
            record.get('ClosePrice'),
            record.get('Volume')
        ))
        conn.commit()
        return True
    except Exception as e:
        print(f"DB save error: {e}")
        return False
    finally:
        conn.close()


def save_snapshot(ticker: str, prices: Dict, is_midday: bool = False) -> bool:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT OR REPLACE INTO PriceSnapshots 
            (Ticker, SnapshotTime, OpenPrice, HighPrice, LowPrice, ClosePrice, IsMidday)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            ticker,
            datetime.now(),
            prices.get('OpenPrice'),
            prices.get('HighPrice'),
            prices.get('LowPrice'),
            prices.get('ClosePrice'),
            is_midday
        ))
        conn.commit()
        return True
    except Exception as e:
        print(f"Snapshot save error: {e}")
        return False
    finally:
        conn.close()


def get_price_history(ticker: str, days: int = 90) -> pd.DataFrame:
    conn = get_db_connection()
    
    query = """
        SELECT PriceDate, OpenPrice, HighPrice, LowPrice, ClosePrice, Volume
        FROM MetalPrices
        WHERE Ticker = ?
        ORDER BY PriceDate DESC
        LIMIT ?
    """
    
    df = pd.read_sql_query(query, conn, params=[ticker, days])
    conn.close()
    
    if not df.empty and 'PriceDate' in df.columns:
        df['PriceDate'] = pd.to_datetime(df['PriceDate'])
        df = df.sort_values('PriceDate')
    
    return df


def get_all_latest_prices() -> pd.DataFrame:
    conn = get_db_connection()
    
    query = """
        SELECT m.Ticker, m.PriceDate, m.OpenPrice, m.HighPrice, m.LowPrice, 
               m.ClosePrice, m.Volume, m.CaptureTime
        FROM MetalPrices m
        INNER JOIN (
            SELECT Ticker, MAX(PriceDate) as MaxDate
            FROM MetalPrices
            GROUP BY Ticker
        ) latest ON m.Ticker = latest.Ticker AND m.PriceDate = latest.MaxDate
        ORDER BY m.Ticker
    """
    
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df


def get_price_summary(days: int = 30) -> pd.DataFrame:
    conn = get_db_connection()
    
    query = """
        SELECT 
            Ticker,
            COUNT(*) as Days,
            ROUND(AVG(ClosePrice), 4) as AvgPrice,
            ROUND(MIN(LowPrice), 4) as MinPrice,
            ROUND(MAX(HighPrice), 4) as MaxPrice,
            ROUND(MAX(HighPrice) - MIN(LowPrice), 4) as Volatility
        FROM MetalPrices
        WHERE PriceDate >= DATE('now', ?)
        GROUP BY Ticker
        ORDER BY Ticker
    """
    
    df = pd.read_sql_query(query, conn, params=[f'-{days} days'])
    conn.close()
    return df


def get_all_tickers() -> list:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT Ticker FROM MetalPrices ORDER BY Ticker")
    tickers = [row[0] for row in cursor.fetchall()]
    conn.close()
    return tickers
