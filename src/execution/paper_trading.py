"""
Paper Trading Simulation Engine
Simulates options trading without real money
"""

from typing import Dict, List, Optional
from datetime import datetime
import uuid
import json


class PaperTradingEngine:
    """Simulates options trading for testing strategies"""

    def __init__(self, initial_capital: float, commission_per_contract: float = 0.65, slippage: float = 0.001):
        """
        Initialize paper trading engine

        Args:
            initial_capital: Starting capital
            commission_per_contract: Commission per options contract
            slippage: Slippage percentage (e.g., 0.001 = 0.1%)
        """
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.commission = commission_per_contract
        self.slippage = slippage

        # Portfolio tracking
        self.positions = {}  # symbol -> position details
        self.orders = {}  # order_id -> order details
        self.trade_history = []
        self.equity_curve = [(datetime.now(), initial_capital)]

        # Statistics
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.total_pnl = 0
        self.total_commissions = 0

    def place_order(
        self,
        symbol: str,
        option_symbol: str,
        quantity: int,
        action: str,
        order_type: str = "LIMIT",
        limit_price: Optional[float] = None,
        option_data: Optional[Dict] = None
    ) -> Dict:
        """
        Place a simulated order

        Args:
            symbol: Underlying symbol
            option_symbol: Full option symbol
            quantity: Number of contracts
            action: BUY_TO_OPEN, SELL_TO_OPEN, BUY_TO_CLOSE, SELL_TO_CLOSE
            order_type: MARKET or LIMIT
            limit_price: Limit price for LIMIT orders
            option_data: Option contract data

        Returns:
            Order confirmation
        """
        order_id = str(uuid.uuid4())

        # Calculate execution price with slippage
        if order_type == "MARKET":
            if "BUY" in action:
                exec_price = option_data.get('ask', 0) * (1 + self.slippage)
            else:
                exec_price = option_data.get('bid', 0) * (1 - self.slippage)
        else:  # LIMIT
            exec_price = limit_price

        # Calculate costs
        contract_value = exec_price * 100 * quantity
        commission = self.commission * quantity
        total_cost = contract_value + commission if "BUY" in action else contract_value - commission

        # Check if we have enough cash for buys
        if "BUY" in action and total_cost > self.cash:
            return {
                'status': 'REJECTED',
                'reason': 'Insufficient funds',
                'order_id': order_id
            }

        # Execute order
        order = {
            'order_id': order_id,
            'symbol': symbol,
            'option_symbol': option_symbol,
            'quantity': quantity,
            'action': action,
            'order_type': order_type,
            'limit_price': limit_price,
            'exec_price': exec_price,
            'contract_value': contract_value,
            'commission': commission,
            'total_cost': total_cost,
            'status': 'FILLED',
            'timestamp': datetime.now(),
            'option_data': option_data
        }

        self.orders[order_id] = order

        # Update cash
        if "BUY" in action:
            self.cash -= total_cost
        else:
            self.cash += (contract_value - commission)

        # Update positions
        self._update_position(order)

        # Record trade
        self.trade_history.append(order)
        self.total_trades += 1
        self.total_commissions += commission

        # Update equity curve
        current_value = self.get_portfolio_value()
        self.equity_curve.append((datetime.now(), current_value))

        return {
            'status': 'FILLED',
            'order_id': order_id,
            'exec_price': exec_price,
            'total_cost': total_cost,
            'commission': commission
        }

    def _update_position(self, order: Dict):
        """
        Update position based on order

        Args:
            order: Order details
        """
        option_symbol = order['option_symbol']
        action = order['action']
        quantity = order['quantity']

        if option_symbol not in self.positions:
            self.positions[option_symbol] = {
                'symbol': order['symbol'],
                'option_symbol': option_symbol,
                'quantity': 0,
                'avg_price': 0,
                'total_cost': 0,
                'option_data': order['option_data'],
                'opened_at': datetime.now()
            }

        position = self.positions[option_symbol]

        if "OPEN" in action:
            # Opening position
            old_qty = position['quantity']
            old_cost = position['total_cost']

            if "BUY" in action:
                new_qty = old_qty + quantity
                new_cost = old_cost + order['total_cost']
            else:  # SELL
                new_qty = old_qty - quantity
                new_cost = old_cost - order['total_cost']

            position['quantity'] = new_qty
            position['total_cost'] = new_cost
            position['avg_price'] = new_cost / (abs(new_qty) * 100) if new_qty != 0 else 0

        else:  # CLOSE
            # Closing position
            if "BUY" in action:
                position['quantity'] += quantity
                position['total_cost'] += order['total_cost']
            else:  # SELL
                position['quantity'] -= quantity
                position['total_cost'] -= (order['contract_value'] - order['commission'])

            # Calculate P&L for closed portion
            pnl = self._calculate_position_pnl(position, order)
            self.total_pnl += pnl

            if pnl > 0:
                self.winning_trades += 1
            else:
                self.losing_trades += 1

            # Remove position if fully closed
            if position['quantity'] == 0:
                del self.positions[option_symbol]

    def _calculate_position_pnl(self, position: Dict, closing_order: Dict) -> float:
        """
        Calculate P&L for a closing order

        Args:
            position: Position details
            closing_order: Closing order details

        Returns:
            Profit or loss
        """
        quantity = closing_order['quantity']
        avg_entry = position['avg_price']
        exit_price = closing_order['exec_price']

        if "SELL_TO_CLOSE" in closing_order['action']:
            # We bought to open, selling to close
            pnl = (exit_price - avg_entry) * 100 * quantity
        else:  # BUY_TO_CLOSE
            # We sold to open, buying to close
            pnl = (avg_entry - exit_price) * 100 * quantity

        pnl -= closing_order['commission']

        return pnl

    def update_positions(self, current_quotes: Dict[str, Dict]):
        """
        Update position values with current market data

        Args:
            current_quotes: Dictionary of current option quotes
        """
        for option_symbol, position in self.positions.items():
            if option_symbol in current_quotes:
                quote = current_quotes[option_symbol]
                position['current_price'] = (quote.get('bid', 0) + quote.get('ask', 0)) / 2
                position['market_value'] = position['current_price'] * 100 * abs(position['quantity'])
                position['unrealized_pnl'] = (
                    (position['current_price'] - position['avg_price']) * 100 * position['quantity']
                )

    def get_portfolio_value(self) -> float:
        """
        Calculate current portfolio value

        Returns:
            Total portfolio value (cash + positions)
        """
        positions_value = sum(
            pos.get('market_value', pos['total_cost'])
            for pos in self.positions.values()
        )
        return self.cash + positions_value

    def get_statistics(self) -> Dict:
        """
        Get trading statistics

        Returns:
            Dictionary of statistics
        """
        portfolio_value = self.get_portfolio_value()
        total_return = portfolio_value - self.initial_capital
        return_pct = (total_return / self.initial_capital * 100) if self.initial_capital > 0 else 0

        win_rate = (
            (self.winning_trades / self.total_trades * 100)
            if self.total_trades > 0 else 0
        )

        return {
            'initial_capital': self.initial_capital,
            'current_cash': self.cash,
            'portfolio_value': portfolio_value,
            'total_return': total_return,
            'return_percentage': return_pct,
            'total_trades': self.total_trades,
            'winning_trades': self.winning_trades,
            'losing_trades': self.losing_trades,
            'win_rate': win_rate,
            'total_pnl': self.total_pnl,
            'total_commissions': self.total_commissions,
            'open_positions': len(self.positions),
            'avg_win': self._calculate_avg_win(),
            'avg_loss': self._calculate_avg_loss(),
        }

    def _calculate_avg_win(self) -> float:
        """Calculate average winning trade"""
        winning_pnls = [
            self._get_trade_pnl(trade)
            for trade in self.trade_history
            if "CLOSE" in trade['action'] and self._get_trade_pnl(trade) > 0
        ]
        return sum(winning_pnls) / len(winning_pnls) if winning_pnls else 0

    def _calculate_avg_loss(self) -> float:
        """Calculate average losing trade"""
        losing_pnls = [
            self._get_trade_pnl(trade)
            for trade in self.trade_history
            if "CLOSE" in trade['action'] and self._get_trade_pnl(trade) < 0
        ]
        return sum(losing_pnls) / len(losing_pnls) if losing_pnls else 0

    def _get_trade_pnl(self, trade: Dict) -> float:
        """Get P&L for a trade"""
        # This is a simplified calculation
        # In reality, we'd need to match opens and closes
        return 0

    def get_open_positions(self) -> List[Dict]:
        """
        Get all open positions

        Returns:
            List of open positions
        """
        return list(self.positions.values())

    def get_trade_history(self, limit: int = 100) -> List[Dict]:
        """
        Get trade history

        Args:
            limit: Maximum number of trades to return

        Returns:
            List of recent trades
        """
        return self.trade_history[-limit:]

    def export_results(self, filepath: str):
        """
        Export trading results to file

        Args:
            filepath: Path to save results
        """
        results = {
            'statistics': self.get_statistics(),
            'positions': self.get_open_positions(),
            'trade_history': [
                {**trade, 'timestamp': trade['timestamp'].isoformat()}
                for trade in self.trade_history
            ],
            'equity_curve': [
                {'timestamp': ts.isoformat(), 'value': val}
                for ts, val in self.equity_curve
            ]
        }

        with open(filepath, 'w') as f:
            json.dump(results, f, indent=2)

        print(f"Results exported to {filepath}")

    def reset(self):
        """Reset the simulation"""
        self.cash = self.initial_capital
        self.positions = {}
        self.orders = {}
        self.trade_history = []
        self.equity_curve = [(datetime.now(), self.initial_capital)]
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.total_pnl = 0
        self.total_commissions = 0
