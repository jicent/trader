"""
Risk Management System
Manages position sizing, risk limits, and portfolio risk
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging


class RiskManager:
    """Manages trading risk and position sizing"""

    def __init__(self, config: Dict):
        """
        Initialize risk manager

        Args:
            config: Risk management configuration
        """
        self.config = config
        self.daily_pnl = 0
        self.daily_pnl_reset = datetime.now().date()
        self.position_limits = {}
        self.logger = logging.getLogger(__name__)

    def check_order(
        self,
        signal: Dict,
        portfolio_value: float,
        current_positions: List[Dict],
        cash_available: float
    ) -> Dict:
        """
        Check if order passes risk management rules

        Args:
            signal: Trading signal
            portfolio_value: Current portfolio value
            current_positions: List of current positions
            cash_available: Available cash

        Returns:
            Dictionary with 'approved' boolean and 'reason' if rejected
        """
        # Reset daily P&L if new day
        self._check_daily_reset()

        # Check 1: Daily loss limit
        max_daily_loss = self.config.get('max_daily_loss', float('inf'))
        if abs(self.daily_pnl) >= max_daily_loss and self.daily_pnl < 0:
            return {
                'approved': False,
                'reason': f'Daily loss limit reached: ${abs(self.daily_pnl):.2f}'
            }

        # Check 2: Maximum position size
        capital_required = signal.get('capital_required', 0)
        max_position_size = self.config.get('max_position_size', float('inf'))
        if capital_required > max_position_size:
            return {
                'approved': False,
                'reason': f'Position size ${capital_required:.2f} exceeds limit ${max_position_size:.2f}'
            }

        # Check 3: Available cash
        if capital_required > cash_available:
            return {
                'approved': False,
                'reason': f'Insufficient cash: need ${capital_required:.2f}, have ${cash_available:.2f}'
            }

        # Check 4: Maximum open positions
        max_positions = self.config.get('max_open_positions', float('inf'))
        if len(current_positions) >= max_positions:
            return {
                'approved': False,
                'reason': f'Maximum open positions ({max_positions}) reached'
            }

        # Check 5: Portfolio risk limit
        max_portfolio_risk = self.config.get('max_portfolio_risk', 1.0)
        max_loss = signal.get('max_loss', 0)

        if isinstance(max_loss, (int, float)) and portfolio_value > 0:
            position_risk = max_loss / portfolio_value
            if position_risk > max_portfolio_risk:
                return {
                    'approved': False,
                    'reason': f'Position risk {position_risk:.2%} exceeds portfolio limit {max_portfolio_risk:.2%}'
                }

        # Check 6: Diversification - limit per symbol
        symbol = signal.get('symbol', '')
        symbol_exposure = self._calculate_symbol_exposure(symbol, current_positions)
        max_symbol_exposure = 0.25  # Max 25% in single symbol

        if symbol_exposure + (capital_required / portfolio_value) > max_symbol_exposure:
            return {
                'approved': False,
                'reason': f'Symbol {symbol} exposure would exceed {max_symbol_exposure:.0%}'
            }

        # Check 7: Greeks limits (for options)
        if not self._check_portfolio_greeks(signal, current_positions):
            return {
                'approved': False,
                'reason': 'Portfolio Greeks limits would be exceeded'
            }

        # All checks passed
        return {'approved': True, 'reason': 'All risk checks passed'}

    def calculate_position_size(
        self,
        signal: Dict,
        portfolio_value: float,
        risk_per_trade: float = 0.02
    ) -> int:
        """
        Calculate appropriate position size

        Args:
            signal: Trading signal
            portfolio_value: Current portfolio value
            risk_per_trade: Risk percentage per trade (default 2%)

        Returns:
            Number of contracts to trade
        """
        max_loss = signal.get('max_loss', 0)

        if isinstance(max_loss, (int, float)) and max_loss > 0:
            # Risk-based position sizing
            risk_amount = portfolio_value * risk_per_trade
            contracts = int(risk_amount / max_loss)
        else:
            # Capital-based sizing
            max_position_size = self.config.get('max_position_size', 10000)
            capital_required = signal.get('capital_required', 0)

            if capital_required > 0:
                contracts = int(max_position_size / capital_required)
            else:
                contracts = 1

        # Ensure at least 1 contract but not more than reasonable limits
        return max(1, min(contracts, 10))

    def check_exit_conditions(
        self,
        position: Dict,
        current_price: float
    ) -> Optional[str]:
        """
        Check if position should be exited

        Args:
            position: Position details
            current_price: Current market price

        Returns:
            Exit reason if should exit, None otherwise
        """
        entry_price = position.get('avg_price', 0)
        if entry_price == 0:
            return None

        # Calculate current P&L percentage
        pnl_pct = ((current_price - entry_price) / entry_price) * 100

        # Check stop loss
        stop_loss_pct = self.config.get('stop_loss_percentage', 0.20) * 100
        if pnl_pct <= -stop_loss_pct:
            return f'Stop loss hit: {pnl_pct:.2f}%'

        # Check take profit
        take_profit_pct = self.config.get('take_profit_percentage', 0.50) * 100
        if pnl_pct >= take_profit_pct:
            return f'Take profit hit: {pnl_pct:.2f}%'

        # Check time-based exit (for options near expiration)
        days_to_expiry = position.get('option_data', {}).get('days_to_expiry', 100)
        if days_to_expiry <= 2:
            return 'Approaching expiration'

        return None

    def update_daily_pnl(self, pnl: float):
        """
        Update daily P&L

        Args:
            pnl: Profit or loss from trade
        """
        self._check_daily_reset()
        self.daily_pnl += pnl

    def _check_daily_reset(self):
        """Reset daily P&L if new day"""
        today = datetime.now().date()
        if today > self.daily_pnl_reset:
            self.daily_pnl = 0
            self.daily_pnl_reset = today

    def _calculate_symbol_exposure(
        self,
        symbol: str,
        positions: List[Dict]
    ) -> float:
        """
        Calculate current exposure to a symbol

        Args:
            symbol: Ticker symbol
            positions: Current positions

        Returns:
            Exposure as percentage
        """
        # Simplified calculation
        symbol_value = sum(
            pos.get('market_value', 0)
            for pos in positions
            if pos.get('symbol') == symbol
        )
        total_value = sum(pos.get('market_value', 0) for pos in positions)

        return symbol_value / total_value if total_value > 0 else 0

    def _check_portfolio_greeks(
        self,
        new_signal: Dict,
        current_positions: List[Dict]
    ) -> bool:
        """
        Check if adding position would exceed Greeks limits

        Args:
            new_signal: New trading signal
            current_positions: Current positions

        Returns:
            True if within limits
        """
        # Calculate current portfolio Greeks
        total_delta = sum(pos.get('option_data', {}).get('delta', 0) * pos.get('quantity', 0) * 100
                         for pos in current_positions)

        # Add new position's delta
        new_option = new_signal.get('option', {})
        new_delta = new_option.get('delta', 0) * 100  # 1 contract

        # For sold options, delta is negative
        if 'SELL' in new_signal.get('type', ''):
            new_delta = -new_delta

        projected_delta = total_delta + new_delta

        # Check delta limits (e.g., max +/- 500 delta)
        max_delta = 500
        if abs(projected_delta) > max_delta:
            return False

        return True

    def get_risk_metrics(
        self,
        portfolio_value: float,
        positions: List[Dict]
    ) -> Dict:
        """
        Calculate portfolio risk metrics

        Args:
            portfolio_value: Current portfolio value
            positions: Current positions

        Returns:
            Dictionary of risk metrics
        """
        total_exposure = sum(pos.get('market_value', 0) for pos in positions)
        total_delta = sum(
            pos.get('option_data', {}).get('delta', 0) * pos.get('quantity', 0) * 100
            for pos in positions
        )
        total_gamma = sum(
            pos.get('option_data', {}).get('gamma', 0) * pos.get('quantity', 0) * 100
            for pos in positions
        )
        total_theta = sum(
            pos.get('option_data', {}).get('theta', 0) * pos.get('quantity', 0) * 100
            for pos in positions
        )
        total_vega = sum(
            pos.get('option_data', {}).get('vega', 0) * pos.get('quantity', 0) * 100
            for pos in positions
        )

        # Calculate total risk (sum of max losses)
        total_risk = sum(
            pos.get('unrealized_pnl', 0)
            for pos in positions
            if pos.get('unrealized_pnl', 0) < 0
        )

        return {
            'portfolio_value': portfolio_value,
            'total_exposure': total_exposure,
            'exposure_percentage': (total_exposure / portfolio_value * 100) if portfolio_value > 0 else 0,
            'total_delta': total_delta,
            'total_gamma': total_gamma,
            'total_theta': total_theta,
            'total_vega': total_vega,
            'total_unrealized_risk': abs(total_risk),
            'risk_percentage': (abs(total_risk) / portfolio_value * 100) if portfolio_value > 0 else 0,
            'daily_pnl': self.daily_pnl,
            'positions_count': len(positions)
        }
