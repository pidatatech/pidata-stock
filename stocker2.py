import yfinance as yf
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

def calculate_rsi(data, period=14):
    delta = data['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi.iloc[-1]

def get_stock_data(ticker):
    stock = yf.Ticker(ticker)
    info = stock.info
    hist = stock.history(period="1y")
    
    current_price = info.get('currentPrice', info.get('regularMarketPrice', 0))
    previous_close = info.get('previousClose', 0)
    
    change = current_price - previous_close
    change_percent = (change / previous_close) * 100 if previous_close > 0 else 0
    volume = info.get('volume', 0)
    
    rsi = calculate_rsi(hist)
    sma_50 = hist['Close'].rolling(window=50).mean().iloc[-1]
    
    signal = "BUY" if (current_price > sma_50 and rsi < 70) else "HOLD" if rsi < 70 else "SELL"
    
    return {
        'ticker': ticker,
        'price': current_price,
        'change': change,
        'change_percent': change_percent,
        'volume': volume,
        'rsi': rsi,
        'signal': signal
    }

def generate_html_report(stocks_data):
    now = datetime.now().strftime('%B %d, %Y')
    
    stocks_data_sorted = sorted(stocks_data, key=lambda x: x['change_percent'], reverse=True)
    top_gainers = [s for s in stocks_data_sorted if s['change_percent'] > 0][:3]
    top_losers = [s for s in stocks_data_sorted if s['change_percent'] < 0][-3:]
    
    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; background-color: #f5f5f5; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px; text-align: center; border-radius: 10px; margin-bottom: 20px; }}
            .section {{ background: white; padding: 20px; margin-bottom: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 10px; }}
            th {{ background-color: #f8f9fa; padding: 12px; text-align: left; border-bottom: 2px solid #dee2e6; }}
            td {{ padding: 10px; border-bottom: 1px solid #e9ecef; }}
            .positive {{ color: #28a745; font-weight: bold; }}
            .negative {{ color: #dc3545; font-weight: bold; }}
            .signal-buy {{ background-color: #d4edda; padding: 5px 10px; border-radius: 4px; color: #155724; }}
            .signal-hold {{ background-color: #fff3cd; padding: 5px 10px; border-radius: 4px; color: #856404; }}
            .signal-sell {{ background-color: #f8d7da; padding: 5px 10px; border-radius: 4px; color: #721c24; }}
            .footer {{ text-align: center; color: #6c757d; font-size: 12px; margin-top: 20px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>📊 Daily Market Report</h1>
            <p>{now}</p>
        </div>
        
        <div class="section">
            <h2>Market Summary</h2>
            <table>
                <tr>
                    <th>Ticker</th>
                    <th>Price</th>
                    <th>Change</th>
                    <th>Change %</th>
                    <th>Volume</th>
                </tr>
    """
    
    for stock in stocks_data:
        change_class = 'positive' if stock['change'] >= 0 else 'negative'
        change_sign = '+' if stock['change'] >= 0 else ''
        volume_str = f"{stock['volume'] / 1_000_000:.1f}M"
        
        html += f"""
                <tr>
                    <td><strong>{stock['ticker']}</strong></td>
                    <td>${stock['price']:.2f}</td>
                    <td class="{change_class}">{change_sign}${stock['change']:.2f}</td>
                    <td class="{change_class}">{change_sign}{stock['change_percent']:.2f}%</td>
                    <td>{volume_str}</td>
                </tr>
        """
    
    html += """
            </table>
        </div>
    """
    
    if top_gainers:
        html += """
        <div class="section">
            <h2>Top Gainers Today</h2>
            <table>
        """
        for stock in top_gainers:
            html += f"""
                <tr>
                    <td>🟢 <strong>{stock['ticker']}</strong></td>
                    <td class="positive">+{stock['change_percent']:.2f}%</td>
                    <td>${stock['price']:.2f}</td>
                </tr>
            """
        html += """
            </table>
        </div>
        """
    
    if top_losers:
        html += """
        <div class="section">
            <h2>Top Losers Today</h2>
            <table>
        """
        for stock in top_losers:
            html += f"""
                <tr>
                    <td>🔴 <strong>{stock['ticker']}</strong></td>
                    <td class="negative">{stock['change_percent']:.2f}%</td>
                    <td>${stock['price']:.2f}</td>
                </tr>
            """
        html += """
            </table>
        </div>
        """
    
    html += """
        <div class="section">
            <h2>Technical Signals</h2>
            <table>
    """
    
    for stock in stocks_data:
        signal_class = f"signal-{stock['signal'].lower()}"
        html += f"""
                <tr>
                    <td><strong>{stock['ticker']}</strong></td>
                    <td><span class="{signal_class}">{stock['signal']}</span></td>
                    <td>RSI: {stock['rsi']:.1f}</td>
                </tr>
        """
    
    html += f"""
            </table>
        </div>
        
        <div class="footer">
            <p>Report generated at {datetime.now().strftime('%I:%M %p')} EST</p>
            <p>This is educational software. Not financial advice.</p>
        </div>
    </body>
    </html>
    """
    
    return html

def send_email_report(html_content, recipient_email):
    sender_email = os.getenv('SENDER_EMAIL', 'your_email@gmail.com')
    sender_password = os.getenv('SENDER_PASSWORD', 'YOUR PASSWORD')
    
    msg = MIMEMultipart('alternative')
    msg['Subject'] = f"📊 Daily Market Report - {datetime.now().strftime('%B %d, %Y')}"
    msg['From'] = sender_email
    msg['To'] = recipient_email
    
    html_part = MIMEText(html_content, 'html')
    msg.attach(html_part)
    
    try:
        with smtplib.SMTP('smtp.gmail.com', 587) as server:
            server.starttls()
            server.login(sender_email, sender_password)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

print("Stock Market Email Report Generator")
print("====================================\n")

tickers_input = input("Enter stock tickers (comma-separated, or press Enter for default): ")

if not tickers_input.strip():
    tickers = ['AAPL', 'TSLA', 'MSFT', 'GOOGL', 'AMZN']
else:
    tickers = [t.strip().upper() for t in tickers_input.split(',')]

recipient = input("Recipient email: ")

print("\nGenerating daily market report...\n")

stocks_data = []
for ticker in tickers:
    try:
        data = get_stock_data(ticker)
        stocks_data.append(data)
        print(f"✓ Fetched data for {ticker}")
    except:
        print(f"✗ Failed to fetch {ticker}")

if not stocks_data:
    print("\nNo data fetched. Exiting.")
    exit()

print("✓ Calculated technical indicators")

html_report = generate_html_report(stocks_data)
print("✓ Generated HTML report")

print(f"✓ Sending email to {recipient}...\n")

if send_email_report(html_report, recipient):
    print("✅ Email sent successfully!\n")
    
    print("Report Summary:")
    print(f"- Stocks tracked: {len(stocks_data)}")
    top_gainer = max(stocks_data, key=lambda x: x['change_percent'])
    top_loser = min(stocks_data, key=lambda x: x['change_percent'])
    print(f"- Top gainer: {top_gainer['ticker']} (+{top_gainer['change_percent']:.2f}%)")
    print(f"- Top loser: {top_loser['ticker']} ({top_loser['change_percent']:.2f}%)")
    print(f"- Email size: {len(html_report) / 1024:.1f} KB")
else:
    print("✗ Email failed. Check your .env configuration.")
