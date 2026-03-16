#!/usr/bin/env python3
"""
Example usage of the Trading Bot as a library.
Demonstrates programmatic usage without CLI.
"""

import os
from bot.client import BinanceFuturesClient
from bot.orders import OrderManager
from bot.validators import validate_order_inputs
from bot.logging_config import setup_logging

# Setup logging
logger = setup_logging(log_to_console=True)

def main():
    """Example: Place orders programmatically."""

    # Initialize client (reads API keys from env vars)
    client = BinanceFuturesClient()
    order_manager = OrderManager(client)

    # Example 1: Market Buy Order
    print("\n=== Example 1: Market Order ===")
    market_order = validate_order_inputs(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=0.01
    )
    result = order_manager.place_order(market_order)
    print(f"Market Order Result: {result.to_dict()}")

    # Example 2: Limit Sell Order
    print("\n=== Example 2: Limit Order ===")
    limit_order = validate_order_inputs(
        symbol="ETHUSDT",
        side="SELL",
        order_type="LIMIT",
        quantity=0.1,
        price=3500.0
    )
    result = order_manager.place_order(limit_order)
    print(f"Limit Order Result: {result.to_dict()}")

    # Example 3: Stop-Limit Order (Bonus)
    print("\n=== Example 3: Stop-Limit Order ===")
    stop_order = validate_order_inputs(
        symbol="BTCUSDT",
        side="BUY",
        order_type="STOP_LIMIT",
        quantity=0.01,
        price=65000.0,      # Limit price
        stop_price=66000.0  # Trigger price
    )
    result = order_manager.place_order(stop_order)
    print(f"Stop-Limit Order Result: {result.to_dict()}")

if __name__ == "__main__":
    main()
