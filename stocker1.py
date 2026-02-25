import yfinance as yf
from datetime import datetime

print("Stock Price Tracker")
print("===================\n")

tickers_input = input("Enter stock tickers (comma-separated): ")
tickers = [t.strip().upper() for t in tickers_input.split(',')]

print("\nFetching stock data...\n")

stocks_data = []

for ticker in tickers:
    stock = yf.Ticker(ticker)
    info = stock.info
    
    current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))
    previous_close = info.get('previousClose', 0)
    
    if previous_close > 0:
        change = current_price - previous_close
        change_percent = (change / previous_close) * 100
    else:
        change = 0
        change_percent = 0
    
    volume = info.get('volume', 0)
    market_cap = info.get('marketCap', 0)
    week_52_high = info.get('fiftyTwoWeekHigh', 0)
    week_52_low = info.get('fiftyTwoWeekLow', 0)
    
    stocks_data.append({
        'ticker': ticker,
        'price': current_price,
        'change': change,
        'change_percent': change_percent,
        'volume': volume,
        'market_cap': market_cap,
        'week_52_high': week_52_high,
        'week_52_low': week_52_low
    })

print("Stock Market Data")
print("─" * 70)
print(f"{'Ticker':<8} {'Price':<12} {'Change':<12} {'Change%':<10} {'Volume':<14} {'Market Cap'}")
print("─" * 70)

for stock in stocks_data:
    price_str = f"${stock['price']:.2f}"
    change_str = f"{'+' if stock['change'] >= 0 else ''}{stock['change']:.2f}"
    change_pct_str = f"{'+' if stock['change_percent'] >= 0 else ''}{stock['change_percent']:.2f}%"
    
    volume_str = f"{stock['volume'] / 1_000_000:.1f}M" if stock['volume'] > 0 else "N/A"
    
    if stock['market_cap'] >= 1_000_000_000_000:
        market_cap_str = f"${stock['market_cap'] / 1_000_000_000_000:.2f}T"
    elif stock['market_cap'] >= 1_000_000_000:
        market_cap_str = f"${stock['market_cap'] / 1_000_000_000:.2f}B"
    elif stock['market_cap'] >= 1_000_000:
        market_cap_str = f"${stock['market_cap'] / 1_000_000:.2f}M"
    else:
        market_cap_str = "N/A"
    
    print(f"{stock['ticker']:<8} {price_str:<12} ${change_str:<11} {change_pct_str:<10} {volume_str:<14} {market_cap_str}")

print("─" * 70)

print("\n52-Week Range:")
for stock in stocks_data:
    if stock['week_52_low'] > 0 and stock['week_52_high'] > 0:
        print(f"{stock['ticker']}: ${stock['week_52_low']:.2f} - ${stock['week_52_high']:.2f}")

now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
print(f"\nLast Updated: {now} EST")
