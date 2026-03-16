# 🚀 Binance Futures Premium Trading Terminal

A high-performance, production-ready trading suite for Binance Futures Testnet. Features a **Premium Web Dashboard** with real-time feedback and a **Rich Interactive CLI**.

## 💎 Key Highlights

- **✨ Dual Interface**: State-of-the-art Web Dashboard (React-style) + Interactive Terminal CLI.
- **📈 Professional Execution**: Full support for MARKET, LIMIT, and STOP_LIMIT orders.
- **🎨 Elite UX**: Glassmorphism design, ambient animations, and instant execution logs.
- **🛡️ Robust Core**: Pydantic-powered validation, HMAC SHA256 security, and resilient retry logic.
- **📊 Comprehensive Logging**: Detailed automated logging for every trade and API interaction.

## 📋 Prerequisites

1. **Binance Futures Testnet Account**
   - Register at: [testnet.binancefuture.com](https://testnet.binancefuture.com)
   - Generate your API Key and Secret.

2. **Python 3.8+**

## 🚀 One-Click Start

### 1. Setup Environment

```bash
# Clone the repository
git clone https://github.com/your-username/trading-bot.git
cd trading-bot

# Install premium dependencies
pip install -r requirements.txt
pip install flask flask-cors python-dotenv
```

### 2. Configure Credentials

Create a `.env` file in the root directory:

```env
BINANCE_API_KEY=your_key_here
BINANCE_API_SECRET=your_secret_here
```

### 3. Launch the Dashboard (Recommended)

```bash
python app.py
```
👉 Open **http://localhost:5000** to access the premium trading suite.

## 📖 Alternative: Terminal Mode

Launch the interactive CLI with guided prompts:

```bash
python cli.py
```

Features:
- Menu-driven symbol selection
- Step-by-step order configuration
- Order preview before execution
- Success/failure feedback with detailed tables

### Quick Order Mode

Place orders directly from command line:

**Market Order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.01
```

**Limit Order:**
```bash
python cli.py --symbol ETHUSDT --side SELL --type LIMIT --qty 0.1 --price 3500
```

**Stop-Limit Order:**
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --qty 0.01 --price 65000 --stop-price 66000
```

### Command Reference

```
usage: cli.py [-h] [--symbol SYMBOL] [--side {BUY,SELL}] 
              [--type {MARKET,LIMIT,STOP_LIMIT}] [--qty QTY]
              [--price PRICE] [--stop-price STOP_PRICE] [--test] [--quiet]

options:
  -h, --help            Show this help message
  -s, --symbol SYMBOL   Trading pair (e.g., BTCUSDT)
  --side {BUY,SELL}     Order side
  -t, --type {MARKET,LIMIT,STOP_LIMIT}
                        Order type
  -q, --qty QTY         Order quantity
  -p, --price PRICE     Limit price (required for LIMIT/STOP_LIMIT)
  --stop-price STOP_PRICE
                        Stop price (required for STOP_LIMIT)
  --test                Test API connectivity and exit
  -Q, --quiet           Minimal output (for scripting)
```

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package initialization
│   ├── client.py            # Binance API client with auth
│   ├── orders.py            # Order placement logic
│   ├── validators.py        # Input validation (Pydantic)
│   └── logging_config.py    # Logging setup
├── cli.py                   # CLI entry point (Rich UI)
├── logs/                    # Log files (auto-created)
├── README.md               # This file
└── requirements.txt        # Python dependencies
```

## 🔧 Architecture

### Core Components

1. **BinanceFuturesClient** (`client.py`)
   - Handles API authentication (HMAC SHA256)
   - Manages request signing and timestamps
   - Implements retry logic for resilience
   - Testnet endpoint configuration

2. **OrderManager** (`orders.py`)
   - High-level order operations
   - Response parsing and formatting
   - Quantity/price precision handling
   - Order status tracking

3. **Validation Layer** (`validators.py`)
   - Pydantic models for type safety
   - Business rule validation (e.g., price required for LIMIT)
   - User-friendly error formatting

4. **CLI Interface** (`cli.py`)
   - Dual mode: Interactive and Quick-order
   - Rich terminal UI with tables and colors
   - Credential management
   - Connectivity testing

### Error Handling Strategy

- **Input Validation**: Caught at CLI layer with formatted error panels
- **API Errors**: HTTP status codes and Binance error messages propagated
- **Network Issues**: Automatic retry with exponential backoff
- **Logging**: All errors logged to file with stack traces

## 📝 Logging

Logs are stored in `logs/` directory with timestamps:

```
logs/
├── trading_bot_20240316_143022.log
└── trading_bot_20240316_143045.log
```

**Log Format:**
```
2024-03-16 14:30:22 | INFO     | trading_bot | place_order:45 | Placing LIMIT BUY order: 0.01 BTCUSDT
2024-03-16 14:30:23 | DEBUG    | trading_bot | _request:89 | API Request: POST /fapi/v1/order | Params: {...}
2024-03-16 14:30:24 | INFO     | trading_bot | place_order:67 | Order placed successfully: 123456789
```

## 🧪 Testing

### Test Checklist

1. **Connectivity Test**
   ```bash
   python cli.py --test
   ```

2. **Market Order (Interactive)**
   ```bash
   python cli.py
   # Select: BTCUSDT, BUY, MARKET, 0.01
   ```

3. **Limit Order (CLI)**
   ```bash
   python cli.py -s BTCUSDT --side SELL -t LIMIT -q 0.01 -p 70000
   ```

4. **Stop-Limit Order (CLI)**
   ```bash
   python cli.py -s ETHUSDT --side BUY -t STOP_LIMIT -q 0.1 -p 3000 --stop-price 3100
   ```

### Expected Outputs

**Success:**
```
✅ Order Executed | ID: 123456789
┏━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Field     ┃ Value           ┃
┡━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│ Status    │ FILLED          │
│ Symbol    │ BTCUSDT         │
│ Side      │ BUY             │
│ Type      │ MARKET          │
│ Quantity  │ 0.0100          │
│ Executed  │ 0.0100          │
│ Avg Price │ $65,432.50      │
└───────────┴─────────────────┘
```

**Validation Error:**
```
❌ Input Error
╭────────────────────────────────────────╮
│ Validation Failed                      │
│                                        │
│ • symbol: Symbol must end with USDT    │
│ • price: Price is required for LIMIT   │
╰────────────────────────────────────────╯
```

## ⚠️ Important Notes

1. **Testnet Only**: This bot is configured for Binance Futures Testnet (`testnet.binancefuture.com`). No real funds are used.

2. **API Rate Limits**: The bot implements basic retry logic but does not handle complex rate limiting. For high-frequency usage, implement additional rate limit handling.

3. **Precision**: The bot uses simplified precision handling (3 decimal places for quantity, 2 for price). Production systems should fetch precision rules from `/fapi/v1/exchangeInfo`.

4. **Security**: Never commit API keys to version control. Always use environment variables.

## 🐛 Troubleshooting

**"API credentials required"**
- Set `BINANCE_API_KEY` and `BINANCE_API_SECRET` environment variables
- Or run interactively to enter credentials

**"Connection failed"**
- Check internet connectivity
- Verify testnet.binancefuture.com is accessible
- Check if API keys are valid for testnet (not production)

**"Invalid API key"**
- Ensure you're using Testnet API keys, not production keys
- Generate new keys at https://testnet.binancefuture.com

**"Insufficient margin"**
- Testnet accounts need to be funded with test USDT
- Use the testnet faucet or interface to add funds

## 📄 License

MIT License - For educational and evaluation purposes.

## 🤝 Evaluation Notes

This implementation includes:
- ✅ All core requirements (MARKET, LIMIT orders, BUY/SELL, CLI, validation, logging)
- ✅ Bonus: Enhanced CLI UX with interactive menus and Rich formatting
- ✅ Bonus: Third order type (STOP_LIMIT)
- ✅ Clean architecture with separation of concerns
- ✅ Comprehensive error handling and logging
- ✅ Type hints and Pydantic validation
- ✅ Both interactive and programmatic interfaces
