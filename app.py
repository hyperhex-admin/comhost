import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import yaml
import os
import time
from database import (
    get_all_latest_prices, 
    get_price_history, 
    get_price_summary,
    get_all_tickers
)
from fetcher import fetch_current_prices, fetch_and_save
from config import get_config, get_metals, add_ticker, remove_ticker

st.set_page_config(
    page_title="Metal Intelligence",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<meta http-equiv="refresh" content="60">
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .stMetric { background: #f0f2f6; padding: 15px; border-radius: 10px; }
    .status-ok { color: #28a745; }
    .status-stale { color: #dc3545; }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    if 'last_refresh' not in st.session_state:
        st.session_state.last_refresh = None
    if 'last_fetch' not in st.session_state:
        st.session_state.last_fetch = None


def get_metal_name(ticker: str, metals_dict=None) -> str:
    if metals_dict is None:
        metals_dict = get_metals()
    for name, t in metals_dict.items():
        if t == ticker:
            return name
    return ticker


def calculate_change(current: float, previous: float) -> tuple:
    if previous == 0:
        return 0, 0
    change = current - previous
    pct = (change / previous) * 100
    return change, pct


def refresh_data():
    saved = fetch_and_save()
    if saved > 0:
        st.session_state.last_refresh = datetime.now()
        st.session_state.last_fetch = datetime.now()
    return saved


def main():
    init_session_state()
    
    metals = get_metals()
    
    st.markdown('<p class="main-header">Metal Intelligence Dashboard</p>', unsafe_allow_html=True)
    
    should_refresh = False
    
    if st.session_state.last_fetch is None:
        should_refresh = True
    else:
        seconds_since = (datetime.now() - st.session_state.last_fetch).total_seconds()
        if seconds_since >= 60:
            should_refresh = True
    
    with st.sidebar:
        st.header("⚙️ Manage Tickers")
        
        if should_refresh:
            with st.spinner("Auto-fetching prices..."):
                saved = refresh_data()
        
        with st.expander("Add New Ticker"):
            new_name = st.text_input("Display Name", placeholder="e.g., Gold")
            new_symbol = st.text_input("Stooq Symbol", placeholder="e.g., GC.F")
            if st.button("Add", type="primary"):
                if new_name and new_symbol:
                    if add_ticker(new_name, new_symbol):
                        st.success(f"Added {new_name}")
                        st.rerun()
                    else:
                        st.error("Name or symbol already exists")
                else:
                    st.warning("Fill both fields")
        
        with st.expander("Remove Ticker"):
            tickers_to_remove = list(metals.keys())
            if tickers_to_remove:
                ticker_to_remove = str(st.selectbox("Select ticker", tickers_to_remove))
                if st.button("Remove", type="secondary"):
                    if ticker_to_remove and remove_ticker(ticker_to_remove):
                        st.warning(f"Removed {ticker_to_remove}")
                        st.rerun()
            else:
                st.info("No tickers to remove")
        
        st.divider()
        
        st.subheader("Current Tickers")
        for name, symbol in metals.items():
            st.caption(f"• {name}: `{symbol}`")
    
    col_status, col_next, col_manual = st.columns([2, 1, 1])
    
    with col_status:
        if st.session_state.last_refresh:
            age = (datetime.now() - st.session_state.last_refresh).total_seconds()
            if age < 60:
                st.success(f"✓ Live ({age:.0f}s ago)")
            elif age < 300:
                st.warning(f"⚠ Stale ({age/60:.1f}m ago)")
            else:
                st.error(f"✗ Offline ({age/60:.1f}m ago)")
        else:
            st.info("Fetching data...")
    
    with col_next:
        if st.session_state.last_fetch:
            next_in = max(0, 60 - (datetime.now() - st.session_state.last_fetch).total_seconds())
            st.caption(f"Next: ~{next_in:.0f}s")
    
    with col_manual:
        if st.button("🔄 Refresh Now"):
            with st.spinner("Fetching..."):
                refresh_data()
                st.rerun()
    
    st.divider()
    
    df_latest = get_all_latest_prices()
    
    if df_latest.empty:
        st.warning("No data in database. Run `backfill_history.py` or click Refresh.")
        return
    
    metal_cards = st.columns(len(df_latest))
    
    for idx, (_, row) in enumerate(df_latest.iterrows()):
        with metal_cards[idx]:
            ticker = str(row['Ticker'])
            close_price = float(row['ClosePrice'])
            open_price = float(row['OpenPrice'])
            volume = int(row['Volume'])
            
            name = get_metal_name(ticker)
            
            history = get_price_history(ticker, days=2)
            prev_close = float(history.iloc[0]['ClosePrice']) if len(history) > 1 else close_price
            change, pct = calculate_change(close_price, prev_close)
            
            delta_color = "normal" if change >= 0 else "inverse"
            delta_prefix = "+" if change >= 0 else ""
            
            st.metric(
                label=f"**{name}**",
                value=f"${close_price:.4f}",
                delta=f"{delta_prefix}{change:.4f} ({delta_prefix}{pct:.2f}%)",
                delta_color=delta_color
            )
            
            st.caption(f"Open: ${open_price:.4f} | Vol: {volume:,}")
    
    st.divider()
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "📈 Historical Trends", 
        "📊 Price Summary", 
        "🧮 Margin Calculator",
        "📋 Raw Data"
    ])
    
    with tab1:
        st.subheader("90-Day Price Trends")
        
        ticker_options = [t for t in df_latest['Ticker'].tolist()]
        selected_tickers = st.multiselect(
            "Select metals to compare:",
            ticker_options,
            default=ticker_options[:2] if len(ticker_options) >= 2 else ticker_options
        )
        
        days_range = st.slider("Days to display:", 7, 365, 90)
        
        if selected_tickers:
            combined_df = pd.DataFrame()
            
            for ticker in selected_tickers:
                hist = get_price_history(ticker, days=days_range)
                if not hist.empty:
                    hist['Metal'] = get_metal_name(ticker)
                    combined_df = pd.concat([combined_df, hist], ignore_index=True)
            
            if not combined_df.empty:
                fig = px.line(
                    combined_df,
                    x='PriceDate',
                    y='ClosePrice',
                    color='Metal',
                    title=f"Closing Prices - Last {days_range} Days",
                    labels={'PriceDate': 'Date', 'ClosePrice': 'Price ($)'}
                )
                fig.update_layout(
                    hovermode='x unified',
                    template='plotly_white',
                    height=400
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Select tickers with available data.")
        else:
            st.info("Select at least one metal above.")
    
    with tab2:
        st.subheader("30-Day Price Summary")
        
        summary = get_price_summary(days=30)
        
        if not summary.empty:
            summary['Metal'] = summary['Ticker'].apply(get_metal_name)
            summary = summary[['Metal', 'Days', 'AvgPrice', 'MinPrice', 'MaxPrice', 'Volatility']]
            summary.columns = ['Metal', 'Trading Days', 'Avg Price', 'Min Price', 'Max Price', 'Volatility']
            
            st.dataframe(
                summary.style.format({
                    'Avg Price': '${:.4f}',
                    'Min Price': '${:.4f}',
                    'Max Price': '${:.4f}',
                    'Volatility': '${:.4f}'
                }, na_rep='-'),
                use_container_width=True,
                hide_index=True
            )
            
            st.divider()
            
            fig = go.Figure()
            
            for ticker in ticker_options:
                hist = get_price_history(ticker, days=30)
                if not hist.empty:
                    fig.add_trace(go.Candlestick(
                        x=hist['PriceDate'],
                        open=hist['OpenPrice'],
                        high=hist['HighPrice'],
                        low=hist['LowPrice'],
                        close=hist['ClosePrice'],
                        name=get_metal_name(ticker)
                    ))
            
            fig.update_layout(
                title="30-Day Candlestick Chart",
                height=400,
                template='plotly_white',
                xaxis_rangeslider_visible=False
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Not enough data for summary. Add more historical data.")
    
    with tab3:
        st.subheader("Profit Margin Calculator")
        
        calc_col1, calc_col2 = st.columns(2)
        
        with calc_col1:
            selected_metal = st.selectbox("Select Metal:", ticker_options, format_func=lambda t: get_metal_name(t, metals))
        
        latest_row = df_latest[df_latest['Ticker'] == selected_metal].iloc[0]
        market_price = float(latest_row['ClosePrice'])
        
        with calc_col2:
            st.info(f"Current Market Price: **${market_price:.4f}**")
        
        st.divider()
        
        yard_cost = st.number_input(
            "Operating Cost ($/ton):",
            min_value=0.0,
            value=50.0,
            step=5.0,
            format="%.2f"
        )
        
        desired_margin = st.number_input(
            "Desired Margin ($/ton):",
            min_value=0.0,
            value=100.0,
            step=10.0,
            format="%.2f"
        )
        
        recommended_buy = market_price - yard_cost - desired_margin
        
        st.divider()
        
        result_col1, result_col2, result_col3 = st.columns(3)
        
        with result_col1:
            st.metric(
                "Recommended Buy Price",
                f"${recommended_buy:.2f}/ton",
                help="Price at which you can buy scrap and maintain desired margin"
            )
        
        with result_col2:
            spread = market_price - recommended_buy
            st.metric(
                "Actual Spread",
                f"${spread:.2f}/ton",
                help="Difference between market price and your buy price"
            )
        
        with result_col3:
            margin_pct = (desired_margin / market_price * 100) if market_price > 0 else 0
            st.metric(
                "Margin %",
                f"{margin_pct:.1f}%",
                help="Your margin as percentage of market price"
            )
        
        st.divider()
        
        st.subheader("Hedge Timing Analysis")
        
        history = get_price_history(selected_metal, days=30)
        if not history.empty:
            avg_30d = history['ClosePrice'].mean()
            min_30d = history['ClosePrice'].min()
            max_30d = history['ClosePrice'].max()
            
            timing_col1, timing_col2, timing_col3 = st.columns(3)
            
            with timing_col1:
                if market_price < avg_30d:
                    st.success(f"✅ Buy Signal: Price (${market_price:.2f}) is below 30-day average (${avg_30d:.2f})")
                else:
                    st.warning(f"⚠️ Above Average: Price (${market_price:.2f}) vs avg (${avg_30d:.2f})")
            
            with timing_col2:
                st.info(f"30-Day Range: ${min_30d:.2f} - ${max_30d:.2f}")
            
            with timing_col3:
                position = ((market_price - min_30d) / (max_30d - min_30d) * 100) if max_30d != min_30d else 50
                st.metric("Price Position", f"{position:.0f}%", 
                         help="Position within 30-day range (0% = low, 100% = high)")
    
    with tab4:
        st.subheader("Raw Price Data")
        
        view_days = st.slider("Days to show:", 7, 365, 30)
        
        for ticker in ticker_options:
            hist = get_price_history(ticker, days=view_days)
            if not hist.empty:
                with st.expander(f"{get_metal_name(ticker)} ({ticker})"):
                    st.dataframe(
                        hist.sort_values('PriceDate', ascending=False),
                        use_container_width=True,
                        hide_index=True
                    )
    
    st.divider()
    
    footer_col1, footer_col2 = st.columns(2)
    
    with footer_col1:
        st.caption("Data Source: Stooq (15-min delay) | No API key required")
    
    with footer_col2:
        st.caption(f"Last refresh: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    main()
