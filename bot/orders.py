"""
Order placement logic for Binance Futures.
Handles different order types and response formatting.
"""

from typing import Dict, Any, Optional
from dataclasses import dataclass
from decimal import Decimal, ROUND_DOWN

from .client import BinanceFuturesClient
from .validators import OrderRequest
from .logging_config import logger


@dataclass
class OrderResult:
    """Structured order result for display."""
    success: bool
    order_id: Optional[int] = None
    symbol: Optional[str] = None
    side: Optional[str] = None
    order_type: Optional[str] = None
    status: Optional[str] = None
    quantity: Optional[float] = None
    executed_qty: Optional[float] = None
    avg_price: Optional[float] = None
    price: Optional[float] = None
    stop_price: Optional[float] = None
    commission: Optional[float] = None
    commission_asset: Optional[str] = None
    error_message: Optional[str] = None
    raw_response: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for display."""
        return {
            k: v for k, v in self.__dict__.items() 
            if k != 'raw_response' and v is not None
        }


class OrderManager:
    """
    Manages order placement and processing.
    """

    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def _format_quantity(self, symbol: str, quantity: float) -> str:
        """
        Format quantity according to symbol's step size.
        This is a simplified version - in production, fetch from exchange info.
        """
        # Default to 3 decimal places for most futures
        qty = Decimal(str(quantity))
        return str(qty.quantize(Decimal('0.001'), rounding=ROUND_DOWN))

    def _format_price(self, price: float) -> str:
        """Format price to appropriate precision."""
        return f"{float(price):.2f}"

    def place_order(self, order_request: OrderRequest) -> OrderResult:
        """
        Place an order on Binance Futures Testnet.

        Args:
            order_request: Validated order parameters

        Returns:
            OrderResult with execution details
        """
        logger.info(
            f"Placing {order_request.order_type} {order_request.side} order: "
            f"{order_request.quantity} {order_request.symbol}"
        )

        # Build order parameters
        params = {
            'symbol': order_request.symbol,
            'side': order_request.side,
            'type': order_request.order_type,
            'quantity': self._format_quantity(order_request.symbol, order_request.quantity),
            'timestamp': self.client._get_timestamp()
        }

        # Add price for LIMIT orders
        if order_request.order_type == 'LIMIT':
            params['price'] = self._format_price(order_request.price)
            params['timeInForce'] = 'GTC'  # Good Till Cancel

        # Add stop price for STOP_LIMIT orders
        elif order_request.order_type == 'STOP_LIMIT':
            params['price'] = self._format_price(order_request.price)
            params['stopPrice'] = self._format_price(order_request.stop_price)
            params['timeInForce'] = 'GTC'

        try:
            # Place the order
            response = self.client._request(
                'POST', 
                '/fapi/v1/order', 
                params=params, 
                signed=True
            )

            logger.info(f"Order placed successfully: {response.get('orderId')}")

            # Parse fills for market orders
            fills = response.get('fills', [])
            avg_price = 0.0
            commission = 0.0
            commission_asset = None

            if fills:
                total_qty = sum(float(f['qty']) for f in fills)
                total_quote = sum(float(f['qty']) * float(f['price']) for f in fills)
                avg_price = total_quote / total_qty if total_qty > 0 else 0
                commission = sum(float(f.get('commission', 0)) for f in fills)
                commission_asset = fills[0].get('commissionAsset') if fills else None

            return OrderResult(
                success=True,
                order_id=response.get('orderId'),
                symbol=response.get('symbol'),
                side=response.get('side'),
                order_type=response.get('type'),
                status=response.get('status'),
                quantity=float(response.get('origQty', 0)),
                executed_qty=float(response.get('executedQty', 0)),
                avg_price=avg_price or float(response.get('avgPrice', 0)),
                price=float(response.get('price', 0)) if response.get('price') else None,
                stop_price=float(response.get('stopPrice', 0)) if response.get('stopPrice') else None,
                commission=commission if commission > 0 else None,
                commission_asset=commission_asset,
                raw_response=response
            )

        except Exception as e:
            logger.error(f"Order placement failed: {str(e)}")
            return OrderResult(
                success=False,
                error_message=str(e),
                symbol=order_request.symbol,
                side=order_request.side,
                order_type=order_request.order_type
            )

    def get_order_status(self, symbol: str, order_id: int) -> OrderResult:
        """Check status of an existing order."""
        try:
            params = {
                'symbol': symbol,
                'orderId': order_id,
                'timestamp': self.client._get_timestamp()
            }

            response = self.client._request(
                'GET', 
                '/fapi/v1/order', 
                params=params, 
                signed=True
            )

            return OrderResult(
                success=True,
                order_id=response.get('orderId'),
                symbol=response.get('symbol'),
                side=response.get('side'),
                order_type=response.get('type'),
                status=response.get('status'),
                quantity=float(response.get('origQty', 0)),
                executed_qty=float(response.get('executedQty', 0)),
                avg_price=float(response.get('avgPrice', 0)),
                price=float(response.get('price', 0)) if response.get('price') else None,
                raw_response=response
            )

        except Exception as e:
            logger.error(f"Failed to get order status: {str(e)}")
            return OrderResult(
                success=False,
                error_message=str(e),
                symbol=symbol,
                order_id=order_id
            )
