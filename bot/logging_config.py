import os
import logging
from datetime import datetime

# Global logger instance
logger = logging.getLogger("trading_bot")

def setup_logging(log_dir="logs", log_level=logging.INFO, log_to_console=True):
    """
    Setup trading bot logging.
    
    Args:
        log_dir: Directory to save log files
        log_level: Logging level (e.g., logging.INFO)
        log_to_console: Whether to also log to console using rich
    """
    os.makedirs(log_dir, exist_ok=True)
    
    # Generate timestamped log filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"{log_dir}/trading_bot_{timestamp}.log"
    
    # Clear existing handlers
    logger.handlers.clear()
    logger.setLevel(log_level)
    
    # File formatter
    file_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | trading_bot | %(funcName)s:%(lineno)d | %(message)s', 
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # File handler
    file_handler = logging.FileHandler(log_filename)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    if log_to_console:
        try:
            from rich.logging import RichHandler
            console_handler = RichHandler(rich_tracebacks=True, show_time=False, show_path=False)
            console_handler.setFormatter(logging.Formatter('%(message)s'))
            logger.addHandler(console_handler)
        except ImportError:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(file_formatter)
            logger.addHandler(console_handler)
            
    return logger
