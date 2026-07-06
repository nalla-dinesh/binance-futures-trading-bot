import logging
import os
import sys

def setup_logging():
    """
    Configures logging for the trading bot.
    Log messages are written to 'trading_bot.log' in a structured format,
    and a streamlined colored/formatted log is output to console.
    """
    log_file = "trading_bot.log"
    
    # Define formatting
    file_format = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(filename)s:%(lineno)d] - %(message)s"
    )
    
    # Root logger configuration
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)
    
    # Prevent multiple handlers being added if setup_logging is called twice
    if not root_logger.handlers:
        # File handler (logs all details including debugs)
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(file_format)
        root_logger.addHandler(file_handler)
        
        # Console handler (streamlined, showing INFO/WARNING/ERROR)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            "[%(levelname)s] %(message)s"
        )
        console_handler.setFormatter(console_formatter)
        root_logger.addHandler(console_handler)

    logging.info("Logging successfully initialized. File output saved to: %s", log_file)
