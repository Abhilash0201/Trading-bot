#!/usr/bin/env python3
"""
Trading Bot CLI - Enhanced User Interface
Interactive command-line interface for Binance Futures Testnet trading.
"""

import os
import sys
import argparse
from typing import Optional
from getpass import getpass

from dotenv import load_dotenv
load_dotenv()

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, FloatPrompt, Confirm
from rich.layout import Layout
from rich.live import Live
from rich.spinner import Spinner
from rich import box

from bot.client import BinanceFuturesClient
from bot.orders import OrderManager, OrderResult
from bot.validators import validate_order_inputs, OrderRequest
from bot.logging_config import setup_logging, logger

# Fix Windows console encoding for rich characters
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

console = Console()


def print_banner():
    """Display application banner."""
    banner = """
    ╔══════════════════════════════════════════════════════════╗
    ║           🚀 BINANCE FUTURES TESTNET BOT 🚀              ║
    ║                                                          ║
    ║  Professional Trading CLI with Enhanced UX               ║
    ╚══════════════════════════════════════════════════════════╝
    """
    console.print(Panel(banner, style="bold cyan", box=box.DOUBLE))


def setup_credentials():
    """Interactive setup for API credentials."""
    console.print(Panel(
        "[bold yellow]API Credentials Required[/bold yellow]\n\n"
        "Set environment variables:\n"
        "  export BINANCE_API_KEY=your_key\n"
        "  export BINANCE_API_SECRET=your_secret\n\n"
        "Or enter them now (input will be hidden):",
        title="🔑 Authentication",
        border_style="yellow"
    ))

    if Confirm.ask("Would you like to enter credentials now?"):
        api_key = Prompt.ask("API Key", password=True)
        api_secret = Prompt.ask("API Secret", password=True)
        os.environ['BINANCE_API_KEY'] = api_key
        os.environ['BINANCE_API_SECRET'] = api_secret
        return True
    return False


def display_order_summary(order_request: OrderRequest):
    """Display formatted order summary."""
    table = Table(title="📋 Order Request Summary", box=box.ROUNDED)
    table.add_column("Parameter", style="cyan", no_wrap=True)
    table.add_column("Value", style="green")

    table.add_row("Symbol", order_request.symbol)
    table.add_row("Side", f"[bold {'green' if order_request.side == 'BUY' else 'red'}]{order_request.side}[/]")
    table.add_row("Type", order_request.order_type)
    table.add_row("Quantity", str(order_request.quantity))

    if order_request.price:
        table.add_row("Price", f"${order_request.price:,.2f}")
    if order_request.stop_price:
        table.add_row("Stop Price", f"${order_request.stop_price:,.2f}")

    console.print(table)


def display_order_result(result: OrderResult):
    """Display formatted order result."""
    if result.success:
        table = Table(title=f"✅ Order Executed | ID: {result.order_id}", box=box.ROUNDED)
        table.add_column("Field", style="cyan")
        table.add_column("Value", style="green")

        table.add_row("Status", f"[bold]{result.status}[/]")
        table.add_row("Symbol", result.symbol)
        table.add_row("Side", f"[bold {'green' if result.side == 'BUY' else 'red'}]{result.side}[/]")
        table.add_row("Type", result.order_type)
        table.add_row("Quantity", f"{result.quantity:,.4f}")
        table.add_row("Executed", f"{result.executed_qty:,.4f}")

        if result.avg_price and result.avg_price > 0:
            table.add_row("Avg Price", f"${result.avg_price:,.2f}")
        if result.price:
            table.add_row("Limit Price", f"${result.price:,.2f}")
        if result.commission:
            table.add_row("Commission", f"{result.commission:.6f} {result.commission_asset}")

        console.print(table)
        console.print(f"[dim]Raw response logged to file[/dim]")
    else:
        console.print(Panel(
            f"[bold red]Order Failed[/bold red]\n\n{result.error_message}",
            title="❌ Error",
            border_style="red"
        ))


def interactive_mode(client: BinanceFuturesClient, order_manager: OrderManager):
    """Run interactive CLI mode with menus."""
    console.print("\n[bold green]Interactive Mode[/bold green] - Follow the prompts\n")

    # Get available symbols (simplified)
    symbols = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT"]

    while True:
        console.print("\n" + "="*60)

        # Symbol selection
        console.print("\n[bold]Available Symbols:[/bold] " + ", ".join(symbols))
        symbol = Prompt.ask("Enter symbol", choices=symbols, default="BTCUSDT")

        # Side selection
        side = Prompt.ask(
            "Order side", 
            choices=["BUY", "SELL"], 
            default="BUY"
        )

        # Order type selection
        order_type = Prompt.ask(
            "Order type",
            choices=["MARKET", "LIMIT", "STOP_LIMIT"],
            default="MARKET"
        )

        # Quantity
        quantity = FloatPrompt.ask("Quantity", default=0.01)

        # Price for limit orders
        price = None
        stop_price = None

        if order_type in ["LIMIT", "STOP_LIMIT"]:
            price = FloatPrompt.ask("Limit Price")

        if order_type == "STOP_LIMIT":
            stop_price = FloatPrompt.ask("Stop Price")

        # Validate inputs
        try:
            order_request = validate_order_inputs(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price
            )
        except ValueError:
            if not Confirm.ask("Validation failed. Try again?"):
                break
            continue

        # Display summary and confirm
        display_order_summary(order_request)

        if not Confirm.ask("\nProceed with this order?"):
            console.print("[yellow]Order cancelled by user[/yellow]")
            if not Confirm.ask("Place another order?"):
                break
            continue

        # Execute order with spinner
        with console.status("[bold green]Placing order on Testnet..."):
            result = order_manager.place_order(order_request)

        display_order_result(result)

        if not Confirm.ask("\nPlace another order?"):
            console.print("[bold cyan]Goodbye! 👋[/bold cyan]")
            break


def quick_order(
    client: BinanceFuturesClient,
    order_manager: OrderManager,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None
):
    """Execute a quick order from command line arguments."""
    try:
        order_request = validate_order_inputs(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            stop_price=stop_price
        )
    except ValueError as e:
        sys.exit(1)

    display_order_summary(order_request)

    with console.status("[bold green]Executing order..."):
        result = order_manager.place_order(order_request)

    display_order_result(result)

    if not result.success:
        sys.exit(1)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Binance Futures Testnet Trading Bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode
  python cli.py

  # Quick market order
  python cli.py --symbol BTCUSDT --side BUY --type MARKET --qty 0.01

  # Limit order
  python cli.py --symbol ETHUSDT --side SELL --type LIMIT --qty 0.1 --price 3500

  # Stop-limit order
  python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --qty 0.01 --price 65000 --stop-price 66000
        """
    )

    parser.add_argument(
        '--symbol', '-s',
        help='Trading pair (e.g., BTCUSDT)'
    )
    parser.add_argument(
        '--side',
        choices=['BUY', 'SELL'],
        help='Order side'
    )
    parser.add_argument(
        '--type', '-t',
        dest='order_type',
        choices=['MARKET', 'LIMIT', 'STOP_LIMIT'],
        help='Order type'
    )
    parser.add_argument(
        '--qty', '-q',
        type=float,
        help='Order quantity'
    )
    parser.add_argument(
        '--price', '-p',
        type=float,
        help='Limit price (required for LIMIT/STOP_LIMIT)'
    )
    parser.add_argument(
        '--stop-price',
        type=float,
        help='Stop price (required for STOP_LIMIT)'
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Test API connectivity and exit'
    )
    parser.add_argument(
        '--quiet', '-Q',
        action='store_true',
        help='Minimal output (for scripting)'
    )

    args = parser.parse_args()

    # Setup logging
    global logger
    logger = setup_logging(
        log_dir="logs",
        log_level=logging.INFO if not args.quiet else logging.WARNING,
        log_to_console=not args.quiet
    )

    if not args.quiet:
        print_banner()

    # Check credentials
    if not os.getenv('BINANCE_API_KEY') or not os.getenv('BINANCE_API_SECRET'):
        if not setup_credentials():
            console.print("[red]Error: API credentials required[/red]")
            sys.exit(1)

    # Initialize client
    try:
        client = BinanceFuturesClient()
        order_manager = OrderManager(client)
    except Exception as e:
        console.print(f"[red]Failed to initialize client: {e}[/red]")
        sys.exit(1)

    # Test connectivity
    if args.test:
        with console.status("Testing connectivity..."):
            if client.test_connectivity():
                console.print("[green]✓ Connected to Testnet successfully[/green]")
                sys.exit(0)
            else:
                console.print("[red]✗ Connection failed[/red]")
                sys.exit(1)

    # Determine mode
    if args.symbol and args.side and args.order_type and args.qty is not None:
        # Quick order mode
        quick_order(
            client, order_manager,
            args.symbol, args.side, args.order_type, args.qty,
            args.price, args.stop_price
        )
    else:
        # Interactive mode
        interactive_mode(client, order_manager)


if __name__ == "__main__":
    import logging
    main()
