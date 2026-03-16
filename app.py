import sys
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv

# Fix Windows console encoding for rich characters/emojis
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from bot.client import BinanceFuturesClient
from bot.orders import OrderManager, OrderResult
from bot.validators import validate_order_inputs
from bot.logging_config import setup_logging, logger

# Load environment variables
load_dotenv()

# Setup logging
setup_logging(log_dir="logs", log_to_console=True)

app = Flask(__name__, static_folder="static")
CORS(app)

def get_client() -> BinanceFuturesClient:
    """Helper to initialize client with latest env vars."""
    # Ensure client is using the latest env vars
    load_dotenv(override=True)
    return BinanceFuturesClient()

@app.route("/")
def index():
    return send_from_directory(app.static_folder, "index.html")

@app.route("/<path:path>")
def static_files(path):
    return send_from_directory(app.static_folder, path)

@app.route("/api/order", methods=["POST"])
def place_order():
    try:
        data = request.json
        if not data:
            return jsonify({"success": False, "error": "No data provided"}), 400
            
        symbol = data.get("symbol", "BTCUSDT")
        side = data.get("side", "BUY")
        order_type = data.get("type", "MARKET")
        quantity = float(data.get("qty", 0))
        
        price = data.get("price")
        if price: price = float(price)
        
        stop_price = data.get("stopPrice")
        if stop_price: stop_price = float(stop_price)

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
        except ValueError as e:
            return jsonify({"success": False, "error": str(e)}), 400

        # Initialize API Client
        try:
            client = get_client()
            if os.getenv("BINANCE_API_KEY") == "dummy_key_to_view_menu":
                return jsonify({
                    "success": False, 
                    "error": "You are currently using dummy keys! Please update your .env file with real Testnet credentials to place orders."
                }), 401
                
            order_manager = OrderManager(client)
        except Exception as e:
            return jsonify({"success": False, "error": f"Failed to initialize client: {str(e)}"}), 500

        # Place the order
        result = order_manager.place_order(order_request)

        if result.success:
            return jsonify({
                "success": True,
                "data": {
                    "order_id": result.order_id,
                    "status": result.status,
                    "symbol": result.symbol,
                    "side": result.side,
                    "type": result.order_type,
                    "quantity": result.quantity,
                    "executed": result.executed_qty,
                    "avg_price": result.avg_price,
                    "limit_price": result.price,
                    "commission": f"{result.commission} {result.commission_asset}" if result.commission else "0"
                }
            })
        else:
            return jsonify({"success": False, "error": result.error_message}), 400

    except Exception as e:
        logger.exception("Error in /api/order")
        return jsonify({"success": False, "error": str(e)}), 500

@app.route("/api/test_connection", methods=["GET"])
def test_connection():
    try:
        client = get_client()
        is_connected = client.test_connectivity()
        if is_connected:
            return jsonify({"success": True, "message": "Connected to Testnet successfully"})
        else:
            return jsonify({"success": False, "error": "Failed to connect to Testnet"})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == "__main__":
    print("🚀 Premium Web App Started at http://localhost:5000")
    app.run(debug=True, port=5000)
