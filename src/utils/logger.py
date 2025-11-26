"""
Logging Configuration
Centralized logging for the trading bot
"""

import logging
import colorlog
from datetime import datetime
import os


def setup_logger(name: str = 'TradingBot', level: str = 'INFO', log_file: str = None) -> logging.Logger:
    """
    Setup colored logging

    Args:
        name: Logger name
        level: Logging level
        log_file: Optional file to log to

    Returns:
        Configured logger
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))

    # Remove existing handlers
    logger.handlers = []

    # Console handler with colors
    console_handler = colorlog.StreamHandler()
    console_handler.setLevel(getattr(logging, level.upper()))

    console_format = colorlog.ColoredFormatter(
        '%(log_color)s%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'red,bg_white',
        }
    )
    console_handler.setFormatter(console_format)
    logger.addHandler(console_handler)

    # File handler (if specified)
    if log_file:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(getattr(logging, level.upper()))

        file_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_format)
        logger.addHandler(file_handler)

    return logger


class TradingLogger:
    """Specialized logger for trading operations"""

    def __init__(self, logger: logging.Logger):
        """
        Initialize trading logger

        Args:
            logger: Base logger instance
        """
        self.logger = logger

    def log_signal(self, signal: dict):
        """Log a trading signal"""
        self.logger.info(
            f"SIGNAL: {signal['strategy']} on {signal['symbol']} - "
            f"Score: {signal.get('score', 0):.2f}, "
            f"Expected Return: ${signal.get('expected_return', 0):.2f}"
        )

    def log_order(self, order: dict):
        """Log an order"""
        self.logger.info(
            f"ORDER: {order.get('action', 'UNKNOWN')} "
            f"{order.get('quantity', 0)} {order.get('option_symbol', '')} @ "
            f"${order.get('exec_price', 0):.2f}"
        )

    def log_fill(self, order: dict):
        """Log an order fill"""
        self.logger.info(
            f"FILLED: {order['order_id']} - "
            f"{order.get('action', '')} {order.get('quantity', 0)} contracts @ "
            f"${order.get('exec_price', 0):.2f}"
        )

    def log_position_opened(self, position: dict):
        """Log a new position"""
        self.logger.info(
            f"POSITION OPENED: {position.get('option_symbol', '')} - "
            f"Qty: {position.get('quantity', 0)}, "
            f"Avg Price: ${position.get('avg_price', 0):.2f}"
        )

    def log_position_closed(self, position: dict, pnl: float):
        """Log a closed position"""
        pnl_str = f"+${pnl:.2f}" if pnl > 0 else f"-${abs(pnl):.2f}"
        self.logger.info(
            f"POSITION CLOSED: {position.get('option_symbol', '')} - "
            f"P&L: {pnl_str}"
        )

    def log_risk_rejection(self, reason: str):
        """Log a risk management rejection"""
        self.logger.warning(f"RISK REJECTION: {reason}")

    def log_error(self, error: Exception, context: str = ""):
        """Log an error"""
        self.logger.error(f"ERROR {context}: {str(error)}", exc_info=True)

    def log_performance(self, stats: dict):
        """Log performance statistics"""
        self.logger.info(
            f"PERFORMANCE: Portfolio Value: ${stats.get('portfolio_value', 0):.2f}, "
            f"Return: {stats.get('return_percentage', 0):.2f}%, "
            f"Win Rate: {stats.get('win_rate', 0):.2f}%"
        )
