"""
Input validation utilities for trading parameters.
Uses Pydantic for robust validation with clear error messages.
"""

from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator, ValidationError
from rich.console import Console
from rich.panel import Panel

console = Console()


class OrderRequest(BaseModel):
    """
    Validated order request model.
    """
    symbol: str = Field(..., min_length=5, max_length=20, description="Trading pair (e.g., BTCUSDT)")
    side: Literal["BUY", "SELL"] = Field(..., description="Order side")
    order_type: Literal["MARKET", "LIMIT", "STOP_LIMIT"] = Field(..., description="Order type")
    quantity: float = Field(..., gt=0, description="Order quantity")
    price: Optional[float] = Field(None, gt=0, description="Price for LIMIT orders")
    stop_price: Optional[float] = Field(None, gt=0, description="Stop price for STOP_LIMIT orders")

    @field_validator('symbol')
    @classmethod
    def validate_symbol(cls, v: str) -> str:
        """Normalize and validate symbol format."""
        v = v.upper().strip()
        if not v.endswith('USDT'):
            raise ValueError(f"Symbol must end with USDT (e.g., BTCUSDT), got: {v}")
        return v

    @field_validator('price')
    @classmethod
    def validate_price_for_limit(cls, v: Optional[float], info) -> Optional[float]:
        """Ensure price is provided for LIMIT orders."""
        order_type = info.data.get('order_type')
        if order_type == 'LIMIT' and (v is None or v <= 0):
            raise ValueError("Price is required for LIMIT orders and must be > 0")
        return v

    @field_validator('stop_price')
    @classmethod
    def validate_stop_price(cls, v: Optional[float], info) -> Optional[float]:
        """Ensure stop_price is provided for STOP_LIMIT orders."""
        order_type = info.data.get('order_type')
        if order_type == 'STOP_LIMIT' and (v is None or v <= 0):
            raise ValueError("Stop price is required for STOP_LIMIT orders and must be > 0")
        return v


def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None
) -> OrderRequest:
    """
    Validate and normalize order inputs.

    Args:
        symbol: Trading pair
        side: BUY or SELL
        order_type: MARKET, LIMIT, or STOP_LIMIT
        quantity: Order quantity
        price: Limit price (required for LIMIT)
        stop_price: Stop price (required for STOP_LIMIT)

    Returns:
        Validated OrderRequest object

    Raises:
        ValueError: If validation fails with user-friendly message
    """
    try:
        return OrderRequest(
            symbol=symbol,
            side=side.upper(),
            order_type=order_type.upper(),
            quantity=float(quantity),
            price=float(price) if price is not None else None,
            stop_price=float(stop_price) if stop_price is not None else None
        )
    except ValidationError as e:
        # Format validation errors for CLI display
        errors = []
        for error in e.errors():
            field = error['loc'][0]
            msg = error['msg']
            errors.append(f"• [bold red]{field}[/bold red]: {msg}")

        error_msg = "\n".join(errors)
        console.print(Panel(
            f"[bold red]Validation Failed[/bold red]\n\n{error_msg}",
            title="❌ Input Error",
            border_style="red"
        ))
        raise ValueError("Input validation failed")
    except (ValueError, TypeError) as e:
        console.print(Panel(
            f"[bold red]Invalid input format:[/bold red] {str(e)}",
            title="❌ Error",
            border_style="red"
        ))
        raise ValueError(f"Invalid input: {str(e)}")
