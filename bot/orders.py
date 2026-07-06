import logging
from .client import BinanceFuturesClient

class OrderManager:
    """
    Handles business logic for preparing and issuing orders to the BinanceFuturesClient.
    """
    def __init__(self, client: BinanceFuturesClient):
        self.client = client

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None, stop_price: float = None) -> dict:
        """
        Builds the parameters and places an order on Binance Futures Testnet.
        Supports MARKET, LIMIT, STOP_LIMIT, and STOP.
        """
        # Base parameters required for all order types
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": str(quantity),
        }

        # Add specific parameters based on the order type
        if order_type == "LIMIT":
            params["price"] = str(price)
            # Time in force defaults to GTC (Good Til Cancelled) for LIMIT orders
            params["timeInForce"] = "GTC"
            
        elif order_type == "STOP_LIMIT":
            params["price"] = str(price)
            params["stopPrice"] = str(stop_price)
            params["timeInForce"] = "GTC"
            
        elif order_type == "STOP":
            params["stopPrice"] = str(stop_price)
            
        # Log request preparation
        logging.info("Preparing %s order: %s %s %s units of %s%s%s",
                     order_type, side, order_type, params["quantity"], symbol,
                     f" at price {price}" if price else "",
                     f" trigger stopPrice {stop_price}" if stop_price else "")

        # Call API layer
        response = self.client.post_signed(endpoint="/fapi/v1/order", params=params)
        
        logging.info("Successfully received order response from Binance.")
        return response

    def check_order_status(self, symbol: str, order_id: int) -> dict:
        """
        Retrieves details of an existing order.
        """
        params = {
            "symbol": symbol,
            "orderId": order_id
        }
        logging.info("Querying status for order ID: %s (%s)", order_id, symbol)
        return self.client.get_signed(endpoint="/fapi/v1/order", params=params)
