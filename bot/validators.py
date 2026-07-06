import re
import logging

def validate_symbol(symbol: str) -> str:
    """
    Validates Binance USDT-M symbol format (e.g., BTCUSDT, ETHUSDT).
    Must be alphanumeric, capitalized, and non-empty.
    """
    if not symbol:
        raise ValueError("Symbol cannot be empty.")
    
    clean_sym = symbol.strip().upper()
    if not re.match(r"^[A-Z0-9]{3,12}$", clean_sym):
        raise ValueError(f"Invalid symbol format: '{symbol}'. Must be alphanumeric and 3-12 characters.")
    
    return clean_sym

def validate_side(side: str) -> str:
    """
    Validates order side. Must be BUY or SELL.
    """
    if not side:
        raise ValueError("Side cannot be empty.")
    
    clean_side = side.strip().upper()
    if clean_side not in ["BUY", "SELL"]:
        raise ValueError(f"Invalid side: '{side}'. Must be BUY or SELL.")
    
    return clean_side

def validate_order_type(order_type: str) -> str:
    """
    Validates order type. Must be MARKET, LIMIT, STOP_LIMIT or STOP.
    """
    if not order_type:
        raise ValueError("Order type cannot be empty.")
    
    clean_type = order_type.strip().upper()
    allowed_types = ["MARKET", "LIMIT", "STOP_LIMIT", "STOP"]
    if clean_type not in allowed_types:
        raise ValueError(f"Invalid order type: '{order_type}'. Must be one of {allowed_types}.")
    
    return clean_type

def validate_quantity(quantity: str) -> float:
    """
    Validates quantity. Must be a positive number.
    """
    try:
        qty_val = float(quantity)
    except ValueError:
        raise ValueError(f"Invalid quantity: '{quantity}'. Must be a valid numeric value.")
    
    if qty_val <= 0:
        raise ValueError(f"Quantity must be strictly greater than 0. Got: {qty_val}")
    
    return qty_val

def validate_price(price: str, order_type: str) -> float:
    """
    Validates price. Required for LIMIT and STOP_LIMIT orders.
    Must be a positive number.
    """
    clean_type = order_type.strip().upper()
    
    if clean_type in ["LIMIT", "STOP_LIMIT"]:
        if not price:
            raise ValueError(f"Price is required for '{clean_type}' orders.")
        
        try:
            price_val = float(price)
        except ValueError:
            raise ValueError(f"Invalid price: '{price}'. Must be a valid numeric value.")
        
        if price_val <= 0:
            raise ValueError(f"Price must be strictly greater than 0. Got: {price_val}")
            
        return price_val
    else:
        # For MARKET/STOP orders, price is not needed, return 0.0 or raise error if user passed one
        if price:
            logging.warning("Price '%s' was provided but is ignored for '%s' orders.", price, clean_type)
        return 0.0

def validate_stop_price(stop_price: str, order_type: str) -> float:
    """
    Validates stopPrice. Required for STOP_LIMIT and STOP orders.
    Must be a positive number.
    """
    clean_type = order_type.strip().upper()
    
    if clean_type in ["STOP_LIMIT", "STOP"]:
        if not stop_price:
            raise ValueError(f"Stop Price is required for '{clean_type}' orders.")
        
        try:
            sp_val = float(stop_price)
        except ValueError:
            raise ValueError(f"Invalid stop price: '{stop_price}'. Must be a valid numeric value.")
        
        if sp_val <= 0:
            raise ValueError(f"Stop price must be strictly greater than 0. Got: {sp_val}")
            
        return sp_val
    else:
        if stop_price:
            logging.warning("Stop Price '%s' was provided but is ignored for '%s' orders.", stop_price, clean_type)
        return 0.0
