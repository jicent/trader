"""
Market Data Streaming
Real-time market data streaming for stocks and options
"""

import asyncio
import time
from typing import Dict, List, Callable, Any, Optional
from datetime import datetime
from collections import defaultdict
import pandas as pd


class MarketDataStream:
    """Handles real-time market data streaming"""

    def __init__(self, schwab_client, symbols: List[str], options_enabled: bool = True):
        """
        Initialize market data stream

        Args:
            schwab_client: Authenticated Schwab client
            symbols: List of symbols to stream
            options_enabled: Whether to stream options data
        """
        self.client = schwab_client
        self.symbols = symbols
        self.options_enabled = options_enabled

        # Data storage
        self.quotes = {}
        self.options_chains = {}
        self.last_update = {}

        # Callbacks
        self.quote_callbacks = []
        self.options_callbacks = []

        # Streaming control
        self.is_streaming = False
        self.refresh_interval = 1  # seconds

    def subscribe_quotes(self, callback: Callable):
        """
        Subscribe to quote updates

        Args:
            callback: Function to call with quote updates
        """
        self.quote_callbacks.append(callback)

    def subscribe_options(self, callback: Callable):
        """
        Subscribe to options chain updates

        Args:
            callback: Function to call with options updates
        """
        self.options_callbacks.append(callback)

    async def start_streaming(self):
        """Start streaming market data"""
        self.is_streaming = True
        print(f"[{datetime.now()}] Starting market data stream for {len(self.symbols)} symbols...")

        # Start concurrent streaming tasks
        tasks = [
            self._stream_quotes(),
        ]

        if self.options_enabled:
            tasks.append(self._stream_options())

        await asyncio.gather(*tasks)

    async def stop_streaming(self):
        """Stop streaming market data"""
        self.is_streaming = False
        print(f"[{datetime.now()}] Stopped market data stream")

    async def _stream_quotes(self):
        """Stream real-time quotes"""
        while self.is_streaming:
            try:
                quotes_data = await self.client.get_quotes(self.symbols)

                for symbol, quote in quotes_data.items():
                    self.quotes[symbol] = self._parse_quote(quote)
                    self.last_update[symbol] = datetime.now()

                    # Trigger callbacks
                    for callback in self.quote_callbacks:
                        await callback(symbol, self.quotes[symbol])

            except Exception as e:
                print(f"Error streaming quotes: {e}")

            await asyncio.sleep(self.refresh_interval)

    async def _stream_options(self):
        """Stream options chain data"""
        options_refresh_interval = 60  # Refresh options every 60 seconds

        while self.is_streaming:
            try:
                for symbol in self.symbols:
                    chain_data = await self.client.get_option_chain(
                        symbol,
                        strike_count=20
                    )

                    self.options_chains[symbol] = self._parse_option_chain(chain_data)

                    # Trigger callbacks
                    for callback in self.options_callbacks:
                        await callback(symbol, self.options_chains[symbol])

            except Exception as e:
                print(f"Error streaming options: {e}")

            await asyncio.sleep(options_refresh_interval)

    def _parse_quote(self, quote_data: Dict) -> Dict[str, Any]:
        """
        Parse raw quote data into standardized format

        Args:
            quote_data: Raw quote from API

        Returns:
            Parsed quote dictionary
        """
        return {
            'symbol': quote_data.get('symbol', ''),
            'bid': quote_data.get('bidPrice', 0),
            'ask': quote_data.get('askPrice', 0),
            'last': quote_data.get('lastPrice', 0),
            'volume': quote_data.get('totalVolume', 0),
            'change': quote_data.get('netChange', 0),
            'change_percent': quote_data.get('netPercentChange', 0),
            'bid_size': quote_data.get('bidSize', 0),
            'ask_size': quote_data.get('askSize', 0),
            'high': quote_data.get('highPrice', 0),
            'low': quote_data.get('lowPrice', 0),
            'open': quote_data.get('openPrice', 0),
            'close': quote_data.get('closePrice', 0),
            'timestamp': datetime.now()
        }

    def _parse_option_chain(self, chain_data: Dict) -> Dict[str, Any]:
        """
        Parse options chain data

        Args:
            chain_data: Raw options chain from API

        Returns:
            Parsed options chain
        """
        parsed = {
            'symbol': chain_data.get('symbol', ''),
            'underlying_price': chain_data.get('underlyingPrice', 0),
            'calls': [],
            'puts': [],
            'expirations': []
        }

        # Parse call options
        if 'callExpDateMap' in chain_data:
            for exp_date, strikes in chain_data['callExpDateMap'].items():
                parsed['expirations'].append(exp_date)
                for strike, options_list in strikes.items():
                    for option in options_list:
                        parsed['calls'].append(self._parse_option_contract(option, 'CALL'))

        # Parse put options
        if 'putExpDateMap' in chain_data:
            for exp_date, strikes in chain_data['putExpDateMap'].items():
                if exp_date not in parsed['expirations']:
                    parsed['expirations'].append(exp_date)
                for strike, options_list in strikes.items():
                    for option in options_list:
                        parsed['puts'].append(self._parse_option_contract(option, 'PUT'))

        return parsed

    def _parse_option_contract(self, option_data: Dict, option_type: str) -> Dict[str, Any]:
        """
        Parse individual option contract

        Args:
            option_data: Raw option data
            option_type: CALL or PUT

        Returns:
            Parsed option contract
        """
        return {
            'symbol': option_data.get('symbol', ''),
            'type': option_type,
            'strike': option_data.get('strikePrice', 0),
            'expiration': option_data.get('expirationDate', ''),
            'days_to_expiry': option_data.get('daysToExpiration', 0),
            'bid': option_data.get('bid', 0),
            'ask': option_data.get('ask', 0),
            'last': option_data.get('last', 0),
            'volume': option_data.get('totalVolume', 0),
            'open_interest': option_data.get('openInterest', 0),
            'implied_volatility': option_data.get('volatility', 0),
            'delta': option_data.get('delta', 0),
            'gamma': option_data.get('gamma', 0),
            'theta': option_data.get('theta', 0),
            'vega': option_data.get('vega', 0),
            'rho': option_data.get('rho', 0),
            'in_the_money': option_data.get('inTheMoney', False),
            'intrinsic_value': option_data.get('intrinsicValue', 0),
            'extrinsic_value': option_data.get('extrinsicValue', 0),
            'theoretical_value': option_data.get('theoreticalOptionValue', 0),
            'timestamp': datetime.now()
        }

    def get_latest_quote(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get latest quote for symbol

        Args:
            symbol: Ticker symbol

        Returns:
            Latest quote or None
        """
        return self.quotes.get(symbol)

    def get_options_chain(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Get latest options chain for symbol

        Args:
            symbol: Ticker symbol

        Returns:
            Latest options chain or None
        """
        return self.options_chains.get(symbol)

    def get_all_quotes(self) -> Dict[str, Dict[str, Any]]:
        """Get all current quotes"""
        return self.quotes.copy()

    def get_all_options_chains(self) -> Dict[str, Dict[str, Any]]:
        """Get all current options chains"""
        return self.options_chains.copy()
