"""
Portfolio Manager
Tracks positions, performance, and portfolio metrics
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
import pandas as pd


class PortfolioManager:
    """Manages portfolio positions and performance tracking"""

    def __init__(self, initial_capital: float):
        """
        Initialize portfolio manager

        Args:
            initial_capital: Starting capital
        """
        self.initial_capital = initial_capital
        self.positions = {}
        self.closed_positions = []
        self.performance_history = []

    def add_position(self, position: Dict):
        """
        Add or update a position

        Args:
            position: Position details
        """
        symbol = position['option_symbol']
        self.positions[symbol] = position

    def remove_position(self, option_symbol: str) -> Optional[Dict]:
        """
        Remove a position

        Args:
            option_symbol: Option symbol to remove

        Returns:
            Removed position or None
        """
        if option_symbol in self.positions:
            position = self.positions.pop(option_symbol)
            position['closed_at'] = datetime.now()
            self.closed_positions.append(position)
            return position
        return None

    def get_position(self, option_symbol: str) -> Optional[Dict]:
        """
        Get a specific position

        Args:
            option_symbol: Option symbol

        Returns:
            Position details or None
        """
        return self.positions.get(option_symbol)

    def get_all_positions(self) -> List[Dict]:
        """Get all open positions"""
        return list(self.positions.values())

    def get_positions_by_symbol(self, symbol: str) -> List[Dict]:
        """
        Get all positions for a symbol

        Args:
            symbol: Underlying symbol

        Returns:
            List of positions
        """
        return [
            pos for pos in self.positions.values()
            if pos.get('symbol') == symbol
        ]

    def update_position_values(self, market_data: Dict[str, Dict]):
        """
        Update position values with current market data

        Args:
            market_data: Dictionary of current market prices
        """
        for option_symbol, position in self.positions.items():
            if option_symbol in market_data:
                quote = market_data[option_symbol]
                mid_price = (quote.get('bid', 0) + quote.get('ask', 0)) / 2

                position['current_price'] = mid_price
                position['market_value'] = mid_price * 100 * abs(position['quantity'])

                # Calculate unrealized P&L
                entry_value = position['avg_price'] * 100 * position['quantity']
                current_value = mid_price * 100 * position['quantity']
                position['unrealized_pnl'] = current_value - entry_value

                # Update Greeks if available
                for greek in ['delta', 'gamma', 'theta', 'vega', 'rho']:
                    if greek in quote:
                        position['option_data'][greek] = quote[greek]

    def calculate_portfolio_value(self, current_cash: float) -> float:
        """
        Calculate total portfolio value

        Args:
            current_cash: Current cash balance

        Returns:
            Total portfolio value
        """
        positions_value = sum(
            pos.get('market_value', 0)
            for pos in self.positions.values()
        )
        return current_cash + positions_value

    def calculate_returns(self, current_value: float) -> Dict:
        """
        Calculate portfolio returns

        Args:
            current_value: Current portfolio value

        Returns:
            Returns metrics
        """
        total_return = current_value - self.initial_capital
        return_pct = (total_return / self.initial_capital * 100) if self.initial_capital > 0 else 0

        return {
            'total_return': total_return,
            'return_percentage': return_pct,
            'initial_capital': self.initial_capital,
            'current_value': current_value
        }

    def get_performance_summary(self, current_cash: float) -> Dict:
        """
        Get comprehensive performance summary

        Args:
            current_cash: Current cash balance

        Returns:
            Performance summary
        """
        portfolio_value = self.calculate_portfolio_value(current_cash)
        returns = self.calculate_returns(portfolio_value)

        total_unrealized_pnl = sum(
            pos.get('unrealized_pnl', 0)
            for pos in self.positions.values()
        )

        total_realized_pnl = sum(
            pos.get('realized_pnl', 0)
            for pos in self.closed_positions
        )

        winning_positions = sum(
            1 for pos in self.closed_positions
            if pos.get('realized_pnl', 0) > 0
        )
        losing_positions = sum(
            1 for pos in self.closed_positions
            if pos.get('realized_pnl', 0) < 0
        )

        win_rate = (
            (winning_positions / len(self.closed_positions) * 100)
            if self.closed_positions else 0
        )

        return {
            'portfolio_value': portfolio_value,
            'cash': current_cash,
            'positions_value': portfolio_value - current_cash,
            'total_return': returns['total_return'],
            'return_percentage': returns['return_percentage'],
            'unrealized_pnl': total_unrealized_pnl,
            'realized_pnl': total_realized_pnl,
            'total_pnl': total_unrealized_pnl + total_realized_pnl,
            'open_positions': len(self.positions),
            'closed_positions': len(self.closed_positions),
            'winning_positions': winning_positions,
            'losing_positions': losing_positions,
            'win_rate': win_rate
        }

    def get_position_breakdown(self) -> pd.DataFrame:
        """
        Get breakdown of all positions

        Returns:
            DataFrame with position details
        """
        if not self.positions:
            return pd.DataFrame()

        data = []
        for pos in self.positions.values():
            data.append({
                'Symbol': pos.get('symbol', ''),
                'Option': pos.get('option_symbol', ''),
                'Quantity': pos.get('quantity', 0),
                'Entry Price': pos.get('avg_price', 0),
                'Current Price': pos.get('current_price', 0),
                'Market Value': pos.get('market_value', 0),
                'Unrealized P&L': pos.get('unrealized_pnl', 0),
                'P&L %': (
                    (pos.get('unrealized_pnl', 0) / pos.get('total_cost', 1) * 100)
                    if pos.get('total_cost', 0) != 0 else 0
                ),
                'Delta': pos.get('option_data', {}).get('delta', 0),
                'Days to Expiry': pos.get('option_data', {}).get('days_to_expiry', 0)
            })

        return pd.DataFrame(data)

    def record_performance(self, portfolio_value: float, timestamp: datetime = None):
        """
        Record portfolio performance

        Args:
            portfolio_value: Current portfolio value
            timestamp: Timestamp (default: now)
        """
        if timestamp is None:
            timestamp = datetime.now()

        self.performance_history.append({
            'timestamp': timestamp,
            'value': portfolio_value,
            'return': portfolio_value - self.initial_capital,
            'return_pct': (portfolio_value - self.initial_capital) / self.initial_capital * 100
        })

    def get_performance_chart_data(self) -> pd.DataFrame:
        """
        Get performance data for charting

        Returns:
            DataFrame with performance over time
        """
        if not self.performance_history:
            return pd.DataFrame()

        return pd.DataFrame(self.performance_history)
