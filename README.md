# 🚀 PrimeTrade.ai AI Agent Development Assignment: Python Trading Bot on Binance Futures Testnet

Welcome! This repository hosts a clean, robust, and industry-grade Python CLI application designed to interact seamlessly with the **Binance Futures Testnet (USDT-M)**. It meets all core constraints and incorporates exceptional bonus features such as **Stop-Limit/Stop Order Support**, an **Enhanced CLI UI (using Pyfiglet & Rich Panels)**, and **Calculated Server-Time Clock Sync**.

---

## 🛠️ Project Structure
This project adheres to the exact requested structural guidelines:
```text
trading_bot/
  bot/
    __init__.py
    client.py          # Binance REST client with custom signature & clock sync layers
    orders.py          # Decoupled order construction and query logic
    validators.py      # Input validation logic (pre-flight check)
    logging_config.py  # Dual logging config (file-output vs. clear terminal console)
  cli.py               # Main CLI entrypoint with Pyfiglet & Rich visualizations
  requirements.txt     # Complete lightweight dependency list
```

---

## ✨ Features
1. **Direct REST Client Layer (`client.py`)**: Built manually using `requests` without dependency-heavy third-party libraries. Includes:
   - Dynamic **HMAC-SHA256 signature generation**.
   - **Automatic clock-offset synchronization** with the Binance server to eliminate standard `timestamp / recvWindow` errors.
2. **Pre-flight Validation Layer (`validators.py`)**: Checks all CLI inputs before making a network call, preventing wasteful API requests for invalid sizes, directions, or values.
3. **Multi-Order Support (`orders.py`)**: Places **Market**, **Limit**, **Stop-Limit**, and **Stop** orders with automatic parameter selection.
4. **Comprehensive Dual-Logging**: 
   - Generates fully populated, clean debug histories in `trading_bot.log`.
   - Displays beautiful, high-contrast, colored panels on standard output (`stdout`).
5. **Interactive Help Guide**: Running the bot without arguments displays sample commands and setup templates.

---

## 🚀 Setup & Installation

### Step 1: Clone or Copy the Codebase
Ensure all files are inside a directory named `trading_bot`.

### Step 2: Install Dependencies
Create a virtual environment (optional but recommended) and run:
```bash
pip install -r requirements.txt
```

### Step 3: Set Up Your Binance Futures Testnet Credentials
Log in to your [Binance Futures Testnet Account](https://testnet.binancefuture.com) and fetch your API Key and Secret.

Export them in your terminal:
```bash
# On Linux/macOS
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_secret_key_here"

# On Windows PowerShell
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_secret_key_here"
```

---

## 💻 Usage Examples (How to Run)

### 1. Show Help & Quickstart Examples
If you run the CLI with no parameters, it displays a beautiful visual banner and direct instructions/examples:
```bash
python cli.py
```

### 2. Place a MARKET Order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.005
```

### 3. Place a LIMIT Order (SELL)
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.005 --price 95000
```

### 4. Place a STOP_LIMIT Order (BUY) [Bonus Feature]
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.005 --price 94000 --stop-price 93500
```

---

## 🛠️ Design Assumptions & Edge Cases Handled

1. **Precision Formatting**: Quantities and prices are cast accurately to strings before building the query body to prevent floating-point representation bugs.
2. **Dual Log Routing**: A file handler saves complete HTTP request payloads, timestamps, error details, and status responses at the `DEBUG` level to `trading_bot.log`. A console handler filters logs above `INFO`, ensuring the operator is not spammed.
3. **Timestamp Sync**: Testnet systems often drift. The client polls `/fapi/v1/time` to measure latency and calculate time offset before running signed requests, solving the common `-1021: Timestamp for this request is outside of the recvWindow` exception.
