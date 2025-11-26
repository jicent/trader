"""
Options Analyzer
Advanced options analysis including Greeks, pricing, and profitability
"""

import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from scipy.stats import norm
import math


class OptionsAnalyzer:
    """Analyzes options for trading opportunities"""

    def __init__(self, risk_free_rate: float = 0.05):
        """
        Initialize options analyzer

        Args:
            risk_free_rate: Annual risk-free interest rate
        """
        self.risk_free_rate = risk_free_rate

    def calculate_greeks(
        self,
        S: float,
        K: float,
        T: float,
        r: float,
        sigma: float,
        option_type: str
    ) -> Dict[str, float]:
        """
        Calculate option Greeks using Black-Scholes

        Args:
            S: Current stock price
            K: Strike price
            T: Time to expiration (in years)
            r: Risk-free rate
            sigma: Implied volatility
            option_type: 'CALL' or 'PUT'

        Returns:
            Dictionary of Greeks
        """
        if T <= 0:
            return {
                'delta': 0, 'gamma': 0, 'theta': 0,
                'vega': 0, 'rho': 0, 'price': 0
            }

        # Calculate d1 and d2
        d1 = (np.log(S / K) + (r + 0.5 * sigma ** 2) * T) / (sigma * np.sqrt(T))
        d2 = d1 - sigma * np.sqrt(T)

        # Calculate price
        if option_type.upper() == 'CALL':
            price = S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
            delta = norm.cdf(d1)
            rho = K * T * np.exp(-r * T) * norm.cdf(d2) / 100
        else:  # PUT
            price = K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
            delta = -norm.cdf(-d1)
            rho = -K * T * np.exp(-r * T) * norm.cdf(-d2) / 100

        # Greeks common to both calls and puts
        gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))
        vega = S * norm.pdf(d1) * np.sqrt(T) / 100
        theta_daily = (
            -(S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T))
            - r * K * np.exp(-r * T) * norm.cdf(d2 if option_type.upper() == 'CALL' else -d2)
        ) / 365

        return {
            'price': price,
            'delta': delta,
            'gamma': gamma,
            'theta': theta_daily,
            'vega': vega,
            'rho': rho
        }

    def calculate_implied_volatility(
        self,
        S: float,
        K: float,
        T: float,
        r: float,
        market_price: float,
        option_type: str,
        max_iterations: int = 100,
        precision: float = 0.0001
    ) -> float:
        """
        Calculate implied volatility using Newton-Raphson method

        Args:
            S: Current stock price
            K: Strike price
            T: Time to expiration (in years)
            r: Risk-free rate
            market_price: Market price of option
            option_type: 'CALL' or 'PUT'
            max_iterations: Maximum iterations
            precision: Convergence precision

        Returns:
            Implied volatility
        """
        # Initial guess
        sigma = 0.5

        for i in range(max_iterations):
            greeks = self.calculate_greeks(S, K, T, r, sigma, option_type)
            price = greeks['price']
            vega = greeks['vega']

            price_diff = market_price - price

            if abs(price_diff) < precision:
                return sigma

            if vega == 0:
                break

            # Newton-Raphson update
            sigma = sigma + price_diff / (vega * 100)

            # Keep sigma positive and reasonable
            sigma = max(0.01, min(sigma, 3.0))

        return sigma

    def calculate_expected_return(
        self,
        option: Dict,
        underlying_price: float,
        days_to_hold: int = None
    ) -> Dict[str, float]:
        """
        Calculate expected return for an option trade

        Args:
            option: Option contract data
            underlying_price: Current underlying price
            days_to_hold: Days to hold position (None = until expiry)

        Returns:
            Expected return metrics
        """
        if days_to_hold is None:
            days_to_hold = option.get('days_to_expiry', 30)

        strike = option['strike']
        premium = (option['bid'] + option['ask']) / 2
        option_type = option['type']

        # Calculate probability of profit
        T = days_to_hold / 365.0
        sigma = option.get('implied_volatility', 0.3)

        if option_type == 'CALL':
            breakeven = strike + premium
            prob_profit = 1 - norm.cdf(
                (np.log(breakeven / underlying_price)) / (sigma * np.sqrt(T))
            )
        else:  # PUT
            breakeven = strike - premium
            prob_profit = norm.cdf(
                (np.log(breakeven / underlying_price)) / (sigma * np.sqrt(T))
            )

        # Calculate expected move
        expected_move = underlying_price * sigma * np.sqrt(T)

        # Calculate max profit and loss
        if option_type == 'CALL':
            max_loss = premium
            max_profit = float('inf')  # Theoretical unlimited
            # Use expected move for practical max profit
            expected_profit = max(0, underlying_price + expected_move - strike) - premium
        else:  # PUT
            max_loss = premium
            max_profit = strike - premium
            expected_profit = max(0, strike - (underlying_price - expected_move)) - premium

        # ROI calculations
        roi = (expected_profit / premium) * 100 if premium > 0 else 0
        max_roi = (max_profit / premium) * 100 if premium > 0 and max_profit != float('inf') else 0

        return {
            'expected_return': expected_profit,
            'roi': roi,
            'max_profit': max_profit,
            'max_loss': max_loss,
            'max_roi': max_roi,
            'probability_profit': prob_profit,
            'breakeven_price': breakeven,
            'expected_move': expected_move
        }

    def score_option(
        self,
        option: Dict,
        underlying_price: float,
        strategy_params: Dict
    ) -> float:
        """
        Score an option for trading based on multiple factors

        Args:
            option: Option contract data
            underlying_price: Current underlying price
            strategy_params: Strategy parameters

        Returns:
            Score (0-100, higher is better)
        """
        score = 0.0
        weights = {
            'roi': 0.30,
            'probability': 0.25,
            'liquidity': 0.20,
            'greeks': 0.15,
            'spread': 0.10
        }

        # 1. ROI Score
        returns = self.calculate_expected_return(option, underlying_price)
        roi = returns['roi']
        roi_score = min(100, max(0, roi)) if roi > 0 else 0
        score += roi_score * weights['roi']

        # 2. Probability Score
        prob_score = returns['probability_profit'] * 100
        score += prob_score * weights['probability']

        # 3. Liquidity Score
        volume = option.get('volume', 0)
        open_interest = option.get('open_interest', 0)
        liquidity_score = min(100, (volume + open_interest) / 20)
        score += liquidity_score * weights['liquidity']

        # 4. Greeks Score (delta in preferred range)
        delta = abs(option.get('delta', 0))
        min_delta = strategy_params.get('min_delta', 0.30)
        max_delta = strategy_params.get('max_delta', 0.70)

        if min_delta <= delta <= max_delta:
            greeks_score = 100
        else:
            greeks_score = max(0, 100 - abs(delta - (min_delta + max_delta) / 2) * 200)
        score += greeks_score * weights['greeks']

        # 5. Bid-Ask Spread Score
        bid = option.get('bid', 0)
        ask = option.get('ask', 0)
        mid = (bid + ask) / 2
        spread_pct = ((ask - bid) / mid * 100) if mid > 0 else 100
        spread_score = max(0, 100 - spread_pct * 10)
        score += spread_score * weights['spread']

        return score

    def find_best_options(
        self,
        options_chain: Dict,
        underlying_price: float,
        strategy_params: Dict,
        top_n: int = 5
    ) -> List[Tuple[Dict, float]]:
        """
        Find best options from chain based on scoring

        Args:
            options_chain: Full options chain
            underlying_price: Current underlying price
            strategy_params: Strategy parameters
            top_n: Number of top options to return

        Returns:
            List of (option, score) tuples
        """
        scored_options = []

        # Filter and score options
        for option_type in ['calls', 'puts']:
            if option_type not in options_chain:
                continue

            for option in options_chain[option_type]:
                # Apply filters
                if not self._meets_criteria(option, strategy_params):
                    continue

                score = self.score_option(option, underlying_price, strategy_params)
                scored_options.append((option, score))

        # Sort by score and return top N
        scored_options.sort(key=lambda x: x[1], reverse=True)
        return scored_options[:top_n]

    def _meets_criteria(self, option: Dict, params: Dict) -> bool:
        """
        Check if option meets minimum criteria

        Args:
            option: Option contract
            params: Strategy parameters

        Returns:
            True if option meets criteria
        """
        # Days to expiry
        days = option.get('days_to_expiry', 0)
        if days < params.get('min_days_to_expiry', 7):
            return False
        if days > params.get('max_days_to_expiry', 45):
            return False

        # Volume and open interest
        if option.get('volume', 0) < params.get('min_option_volume', 100):
            return False
        if option.get('open_interest', 0) < params.get('min_open_interest', 500):
            return False

        # Delta range
        delta = abs(option.get('delta', 0))
        if delta < params.get('min_delta', 0.30):
            return False
        if delta > params.get('max_delta', 0.70):
            return False

        # Bid-ask spread check
        bid = option.get('bid', 0)
        ask = option.get('ask', 0)
        if bid <= 0 or ask <= 0:
            return False

        return True

    def calculate_position_greeks(self, positions: List[Dict]) -> Dict[str, float]:
        """
        Calculate portfolio-level Greeks

        Args:
            positions: List of option positions

        Returns:
            Aggregated Greeks
        """
        total_greeks = {
            'delta': 0,
            'gamma': 0,
            'theta': 0,
            'vega': 0,
            'rho': 0
        }

        for position in positions:
            quantity = position.get('quantity', 0)
            for greek in total_greeks.keys():
                total_greeks[greek] += position.get(greek, 0) * quantity * 100  # Per contract

        return total_greeks
