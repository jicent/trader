"""
Options Maximizing Strategy
Implements strategies to maximize returns from options trading
"""

from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import asyncio
from .options_analyzer import OptionsAnalyzer


class OptionsMaximizingStrategy:
    """Strategy for maximizing options returns"""

    def __init__(self, config: Dict, analyzer: OptionsAnalyzer):
        """
        Initialize options maximizing strategy

        Args:
            config: Strategy configuration
            analyzer: Options analyzer instance
        """
        self.config = config
        self.analyzer = analyzer
        self.active_signals = []

    async def generate_signals(
        self,
        symbol: str,
        quote: Dict,
        options_chain: Dict
    ) -> List[Dict]:
        """
        Generate trading signals for options

        Args:
            symbol: Ticker symbol
            quote: Current quote data
            options_chain: Options chain data

        Returns:
            List of trading signals
        """
        signals = []
        underlying_price = quote['last']

        # Get strategy parameters
        strategy_type = self.config.get('strategy_type', 'maximize_premium')
        preferred_strategies = self.config.get('preferred_strategies', [])

        # Analyze each preferred strategy
        if 'covered_call' in preferred_strategies:
            signals.extend(
                await self._analyze_covered_call(symbol, underlying_price, options_chain)
            )

        if 'cash_secured_put' in preferred_strategies:
            signals.extend(
                await self._analyze_cash_secured_put(symbol, underlying_price, options_chain)
            )

        if 'vertical_spread' in preferred_strategies:
            signals.extend(
                await self._analyze_vertical_spread(symbol, underlying_price, options_chain)
            )

        if 'iron_condor' in preferred_strategies:
            signals.extend(
                await self._analyze_iron_condor(symbol, underlying_price, options_chain)
            )

        # Sort signals by expected return
        signals.sort(key=lambda x: x.get('expected_return', 0), reverse=True)

        return signals

    async def _analyze_covered_call(
        self,
        symbol: str,
        underlying_price: float,
        options_chain: Dict
    ) -> List[Dict]:
        """
        Analyze covered call opportunities

        A covered call involves:
        1. Owning 100 shares of stock
        2. Selling 1 call option (out-of-the-money)

        Args:
            symbol: Ticker symbol
            underlying_price: Current stock price
            options_chain: Options chain data

        Returns:
            List of covered call signals
        """
        signals = []

        # Find calls with strike > current price (OTM)
        otm_calls = [
            opt for opt in options_chain.get('calls', [])
            if opt['strike'] > underlying_price
        ]

        # Score and rank options
        best_options = self.analyzer.find_best_options(
            {'calls': otm_calls},
            underlying_price,
            self.config,
            top_n=3
        )

        for option, score in best_options:
            returns = self.analyzer.calculate_expected_return(option, underlying_price)

            signal = {
                'symbol': symbol,
                'strategy': 'covered_call',
                'type': 'SELL_TO_OPEN',
                'option': option,
                'score': score,
                'expected_return': returns['expected_return'],
                'roi': returns['roi'],
                'probability_profit': returns['probability_profit'],
                'max_profit': option['bid'] * 100,  # Premium received
                'max_loss': 'Unlimited' if underlying_price drops,
                'capital_required': underlying_price * 100,  # Cost of 100 shares
                'legs': [
                    {
                        'action': 'BUY',
                        'asset': 'STOCK',
                        'symbol': symbol,
                        'quantity': 100
                    },
                    {
                        'action': 'SELL',
                        'asset': 'OPTION',
                        'symbol': option['symbol'],
                        'quantity': 1,
                        'strike': option['strike'],
                        'expiration': option['expiration'],
                        'type': 'CALL'
                    }
                ],
                'timestamp': datetime.now()
            }
            signals.append(signal)

        return signals

    async def _analyze_cash_secured_put(
        self,
        symbol: str,
        underlying_price: float,
        options_chain: Dict
    ) -> List[Dict]:
        """
        Analyze cash-secured put opportunities

        A cash-secured put involves:
        1. Selling 1 put option (out-of-the-money)
        2. Keeping cash to buy shares if assigned

        Args:
            symbol: Ticker symbol
            underlying_price: Current stock price
            options_chain: Options chain data

        Returns:
            List of cash-secured put signals
        """
        signals = []

        # Find puts with strike < current price (OTM)
        otm_puts = [
            opt for opt in options_chain.get('puts', [])
            if opt['strike'] < underlying_price
        ]

        # Score and rank options
        best_options = self.analyzer.find_best_options(
            {'puts': otm_puts},
            underlying_price,
            self.config,
            top_n=3
        )

        for option, score in best_options:
            returns = self.analyzer.calculate_expected_return(option, underlying_price)
            strike = option['strike']
            premium = option['bid']

            signal = {
                'symbol': symbol,
                'strategy': 'cash_secured_put',
                'type': 'SELL_TO_OPEN',
                'option': option,
                'score': score,
                'expected_return': returns['expected_return'],
                'roi': returns['roi'],
                'probability_profit': returns['probability_profit'],
                'max_profit': premium * 100,  # Premium received
                'max_loss': (strike - premium) * 100,  # If stock goes to 0
                'capital_required': strike * 100,  # Cash needed to buy shares
                'legs': [
                    {
                        'action': 'SELL',
                        'asset': 'OPTION',
                        'symbol': option['symbol'],
                        'quantity': 1,
                        'strike': strike,
                        'expiration': option['expiration'],
                        'type': 'PUT'
                    }
                ],
                'timestamp': datetime.now()
            }
            signals.append(signal)

        return signals

    async def _analyze_vertical_spread(
        self,
        symbol: str,
        underlying_price: float,
        options_chain: Dict
    ) -> List[Dict]:
        """
        Analyze vertical spread opportunities (bull call or bear put)

        A bull call spread:
        1. Buy 1 call at lower strike (long)
        2. Sell 1 call at higher strike (short)

        Args:
            symbol: Ticker symbol
            underlying_price: Current stock price
            options_chain: Options chain data

        Returns:
            List of vertical spread signals
        """
        signals = []

        # Analyze bull call spreads
        calls = sorted(
            [opt for opt in options_chain.get('calls', [])],
            key=lambda x: x['strike']
        )

        for i in range(len(calls) - 1):
            long_call = calls[i]
            short_call = calls[i + 1]

            # Check if strikes are appropriate distance apart
            strike_diff = short_call['strike'] - long_call['strike']
            if strike_diff < 2.5 or strike_diff > 10:
                continue

            # Calculate spread metrics
            debit = (long_call['ask'] - short_call['bid'])
            max_profit = (strike_diff - debit) * 100
            max_loss = debit * 100
            roi = (max_profit / max_loss * 100) if max_loss > 0 else 0

            # Calculate probability of profit
            prob_profit = 1 - (long_call['strike'] - underlying_price) / (underlying_price * long_call.get('implied_volatility', 0.3))
            prob_profit = max(0, min(1, prob_profit))

            if roi > 20 and prob_profit > 0.4:  # Minimum thresholds
                signal = {
                    'symbol': symbol,
                    'strategy': 'bull_call_spread',
                    'type': 'SPREAD',
                    'score': roi * prob_profit,
                    'expected_return': max_profit * prob_profit,
                    'roi': roi,
                    'probability_profit': prob_profit,
                    'max_profit': max_profit,
                    'max_loss': max_loss,
                    'capital_required': max_loss,
                    'legs': [
                        {
                            'action': 'BUY',
                            'asset': 'OPTION',
                            'symbol': long_call['symbol'],
                            'quantity': 1,
                            'strike': long_call['strike'],
                            'expiration': long_call['expiration'],
                            'type': 'CALL',
                            'price': long_call['ask']
                        },
                        {
                            'action': 'SELL',
                            'asset': 'OPTION',
                            'symbol': short_call['symbol'],
                            'quantity': 1,
                            'strike': short_call['strike'],
                            'expiration': short_call['expiration'],
                            'type': 'CALL',
                            'price': short_call['bid']
                        }
                    ],
                    'timestamp': datetime.now()
                }
                signals.append(signal)

        return signals

    async def _analyze_iron_condor(
        self,
        symbol: str,
        underlying_price: float,
        options_chain: Dict
    ) -> List[Dict]:
        """
        Analyze iron condor opportunities

        An iron condor involves:
        1. Sell OTM put (lower strike)
        2. Buy further OTM put (even lower strike)
        3. Sell OTM call (higher strike)
        4. Buy further OTM call (even higher strike)

        Args:
            symbol: Ticker symbol
            underlying_price: Current stock price
            options_chain: Options chain data

        Returns:
            List of iron condor signals
        """
        signals = []

        calls = sorted([opt for opt in options_chain.get('calls', [])], key=lambda x: x['strike'])
        puts = sorted([opt for opt in options_chain.get('puts', [])], key=lambda x: x['strike'], reverse=True)

        # Find appropriate strikes
        # Put spread: sell higher strike, buy lower strike
        put_spreads = []
        for i in range(len(puts) - 1):
            if puts[i]['strike'] < underlying_price * 0.95:  # OTM put
                put_spreads.append((puts[i+1], puts[i]))

        # Call spread: sell lower strike, buy higher strike
        call_spreads = []
        for i in range(len(calls) - 1):
            if calls[i]['strike'] > underlying_price * 1.05:  # OTM call
                call_spreads.append((calls[i], calls[i+1]))

        # Combine put and call spreads
        for put_spread in put_spreads[:3]:
            for call_spread in call_spreads[:3]:
                short_put, long_put = put_spread
                short_call, long_call = call_spread

                # Calculate net credit
                credit = (
                    short_put['bid'] - long_put['ask'] +
                    short_call['bid'] - long_call['ask']
                )

                if credit <= 0:
                    continue

                # Calculate max profit/loss
                put_width = short_put['strike'] - long_put['strike']
                call_width = long_call['strike'] - short_call['strike']
                max_loss = max(put_width, call_width) * 100 - credit * 100
                max_profit = credit * 100

                roi = (max_profit / max_loss * 100) if max_loss > 0 else 0

                if roi > 15:  # Minimum ROI threshold
                    signal = {
                        'symbol': symbol,
                        'strategy': 'iron_condor',
                        'type': 'SPREAD',
                        'score': roi,
                        'expected_return': max_profit * 0.7,  # Conservative estimate
                        'roi': roi,
                        'probability_profit': 0.7,  # Typically high for iron condors
                        'max_profit': max_profit,
                        'max_loss': max_loss,
                        'capital_required': max_loss,
                        'legs': [
                            {'action': 'SELL', 'asset': 'OPTION', 'symbol': short_put['symbol'],
                             'quantity': 1, 'strike': short_put['strike'], 'type': 'PUT'},
                            {'action': 'BUY', 'asset': 'OPTION', 'symbol': long_put['symbol'],
                             'quantity': 1, 'strike': long_put['strike'], 'type': 'PUT'},
                            {'action': 'SELL', 'asset': 'OPTION', 'symbol': short_call['symbol'],
                             'quantity': 1, 'strike': short_call['strike'], 'type': 'CALL'},
                            {'action': 'BUY', 'asset': 'OPTION', 'symbol': long_call['symbol'],
                             'quantity': 1, 'strike': long_call['strike'], 'type': 'CALL'},
                        ],
                        'timestamp': datetime.now()
                    }
                    signals.append(signal)

        return signals

    def filter_signals_by_risk(
        self,
        signals: List[Dict],
        portfolio_value: float,
        current_positions: List[Dict],
        risk_params: Dict
    ) -> List[Dict]:
        """
        Filter signals based on risk management parameters

        Args:
            signals: List of trading signals
            portfolio_value: Current portfolio value
            current_positions: Current open positions
            risk_params: Risk management parameters

        Returns:
            Filtered signals
        """
        filtered = []
        max_position_size = risk_params.get('max_position_size', 10000)
        max_portfolio_risk = risk_params.get('max_portfolio_risk', 0.05)

        for signal in signals:
            # Check position size
            capital_required = signal.get('capital_required', 0)
            if capital_required > max_position_size:
                continue

            # Check portfolio risk
            max_loss = signal.get('max_loss', 0)
            if isinstance(max_loss, (int, float)):
                risk_pct = max_loss / portfolio_value if portfolio_value > 0 else 1
                if risk_pct > max_portfolio_risk:
                    continue

            filtered.append(signal)

        return filtered
