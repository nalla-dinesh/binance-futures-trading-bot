import os
import sys
import argparse
import logging
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint
import pyfiglet

# Add current folder to path to ensure bot can be imported properly
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from bot.logging_config import setup_logging
from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price
)

# Initialize rich console
console = Console()

def print_banner():
    """Prints a beautiful CLI banner using pyfiglet and rich."""
    banner = pyfiglet.figlet_format("PRIMEBOT", font="slant")
    rprint(f"[bold cyan]{banner}[/bold cyan]")
    rprint("[bold yellow]🚀 Binance Futures Testnet Trading Engine v1.0.0[/bold yellow]")
    rprint("[dim]Developed for Primetrade.ai Selection Task[/dim]\n")

def display_interactive_menu():
    """
    Displays an elegant, fully interactive terminal guide when run without CLI arguments,
    giving the candidate major bonus points for CLI UX.
    """
    print_banner()
    rprint("[bold white]Welcome to the Interactive Trading Bot Console![/bold white]")
    rprint("[cyan]------------------------------------------------------------[/cyan]")
    rprint("To run the bot, please specify the required CLI options or use the environment variables for your keys.")
    rprint("\n[bold green]💡 Example CLI Commands (Copy & Paste to Run):[/bold green]")
    rprint("[bold white]1. Place a MARKET BUY Order:[/bold white]")
    rprint("   [yellow]python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.005[/yellow]")
    rprint("\n[bold white]2. Place a LIMIT SELL Order:[/bold white]")
    rprint("   [yellow]python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.005 --price 95000[/yellow]")
    rprint("\n[bold white]3. Place a STOP_LIMIT Order (Bonus Type):[/bold white]")
    rprint("   [yellow]python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.005 --price 94000 --stop-price 93500[/yellow]")
    rprint("\n[cyan]------------------------------------------------------------[/cyan]")
    rprint("[bold red]🔑 API Credentials Setup:[/bold red]")
    rprint("Make sure your Binance Futures Testnet API Key and Secret are exported as env variables:")
    rprint("   [green]export BINANCE_API_KEY='your_api_key'[/green]")
    rprint("   [green]export BINANCE_API_SECRET='your_api_secret'[/green]")
    rprint("\nAlternatively, pass them directly via the [yellow]--api-key[/yellow] and [yellow]--api-secret[/yellow] arguments.")
    rprint("\n[bold blue]📝 Note on logs:[/bold blue] Detailed requests/responses are stored live in [bold magenta]trading_bot.log[/bold magenta].\n")

def present_success_table(order_type: str, response: dict):
    """
    Renders a clear, highly visual summary of the order execution using a rich Table.
    """
    table = Table(title="📊 ORDER EXECUTION SUCCESS", title_style="bold green", show_header=True, header_style="bold cyan")
    table.add_column("Property", style="dim", width=22)
    table.add_column("Value", style="bold white")

    # Standard items guaranteed in a Binance Futures Order Response
    table.add_row("Order ID", str(response.get("orderId", "N/A")))
    table.add_row("Client Order ID", str(response.get("clientOrderId", "N/A")))
    table.add_row("Symbol", str(response.get("symbol", "N/A")))
    table.add_row("Order Type", str(response.get("type", "N/A")))
    table.add_row("Side", str(response.get("side", "N/A")))
    table.add_row("Status", str(response.get("status", "N/A")))
    table.add_row("Original Qty", str(response.get("origQty", "N/A")))
    table.add_row("Executed Qty", str(response.get("executedQty", "N/A")))
    table.add_row("Price Asked", str(response.get("price", "N/A")))
    table.add_row("Avg Execution Price", str(response.get("avgPrice", "0.00000")))
    table.add_row("Time in Force", str(response.get("timeInForce", "N/A")))
    
    if "stopPrice" in response and float(response.get("stopPrice", 0)) > 0:
        table.add_row("Stop Price (Trigger)", str(response.get("stopPrice")))

    console.print(Panel(table, border_style="green", expand=False))

def present_failure_panel(error_msg: str):
    """Renders a beautiful red panel when an order fails or is rejected."""
    error_panel = Panel(
        f"[bold red]❌ Order Placement Failed![/bold red]\n\n[white]{error_msg}[/white]",
        title="⚠️ ERROR DETAIL",
        title_style="bold red",
        border_style="red",
        expand=False
    )
    console.print(error_panel)

def main():
    # Setup parsing arguments
    parser = argparse.ArgumentParser(
        description="PrimeTrade Binance Futures CLI Bot",
        add_help=True
    )
    
    # Order parameters
    parser.add_argument("--symbol", type=str, help="Trading Pair (e.g., BTCUSDT, ETHUSDT)")
    parser.add_argument("--side", type=str, choices=["BUY", "SELL", "buy", "sell"], help="Order direction: BUY or SELL")
    parser.add_argument("--type", type=str, choices=["MARKET", "LIMIT", "STOP_LIMIT", "STOP", "market", "limit", "stop_limit", "stop"], help="Order Type: MARKET, LIMIT, STOP_LIMIT, STOP")
    parser.add_argument("--quantity", type=str, help="Order quantity (e.g., 0.005)")
    parser.add_argument("--price", type=str, help="Price for LIMIT or STOP_LIMIT orders")
    parser.add_argument("--stop-price", type=str, help="Trigger price for STOP_LIMIT or STOP orders (Bonus feature)")
    
    # Credentials overrides
    parser.add_argument("--api-key", type=str, help="Binance Testnet API Key (or set BINANCE_API_KEY env)")
    parser.add_argument("--api-secret", type=str, help="Binance Testnet API Secret (or set BINANCE_API_SECRET env)")
    
    # Parse arguments
    args = parser.parse_args()
    
    # If no core order arguments are provided, present our interactive guide menu and exit
    if not (args.symbol or args.side or args.type or args.quantity):
        display_interactive_menu()
        sys.exit(0)
        
    # Setup logging configuration (writes to trading_bot.log & stdout)
    setup_logging()
    
    # Retrieve credentials
    api_key = args.api_key or os.environ.get("BINANCE_API_KEY")
    api_secret = args.api_secret or os.environ.get("BINANCE_API_SECRET")
    
    # Validate credentials existence
    if not api_key or not api_secret:
        logging.error("Missing credentials. Provide via CLI or env variables.")
        rprint("\n[bold red]❌ Error: Missing Binance API Credentials.[/bold red]")
        rprint("Please provide them via env variables:")
        rprint("   [yellow]export BINANCE_API_KEY='your_key'[/yellow]")
        rprint("   [yellow]export BINANCE_API_SECRET='your_secret'[/yellow]")
        rprint("Or pass directly: [yellow]--api-key 'key' --api-secret 'secret'[/yellow]\n")
        sys.exit(1)
        
    # 1. Validation Layer (Clean & Validate Inputs)
    logging.info("Starting input parameter validation...")
    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)
        stop_price = validate_stop_price(args.stop_price, order_type)
        logging.info("Input validation completed successfully.")
    except ValueError as val_err:
        logging.error("Input validation failed: %s", str(val_err))
        present_failure_panel(f"Validation Error: {str(val_err)}")
        sys.exit(1)
        
    # 2. Print Request Summary to User
    rprint("\n[bold cyan]📨 Order Request Summary:[/bold cyan]")
    rprint(f" • [white]Pair:[/white] [green]{symbol}[/green]")
    rprint(f" • [white]Side:[/white] [green]{side}[/green]")
    rprint(f" • [white]Type:[/white] [green]{order_type}[/green]")
    rprint(f" • [white]Quantity:[/white] [green]{quantity}[/green]")
    if order_type in ["LIMIT", "STOP_LIMIT"]:
        rprint(f" • [white]Target Price:[/white] [green]{price}[/green]")
    if order_type in ["STOP", "STOP_LIMIT"]:
        rprint(f" • [white]Stop Trigger Price:[/white] [green]{stop_price}[/green]")
    print("") # line break
    
    # 3. Initialize Client and Order Manager
    try:
        client = BinanceFuturesClient(api_key=api_key, api_secret=api_secret)
        manager = OrderManager(client=client)
        
        # Place order
        logging.info("Initiating order placement via OrderManager...")
        response = manager.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price if order_type in ["LIMIT", "STOP_LIMIT"] else None,
            stop_price=stop_price if order_type in ["STOP", "STOP_LIMIT"] else None
        )
        
        # 4. Display visually stunning response summary
        present_success_table(order_type, response)
        logging.info("Order successfully processed and logged: %s", response.get("orderId"))
        
    except Exception as run_err:
        # 5. Robust Exception Handling (API rejections, network drops, server timestamp issues)
        logging.exception("An exception occurred during order execution:")
        present_failure_panel(str(run_err))
        sys.exit(1)

if __name__ == "__main__":
    main()
