"""
Schwab API Client
Handles authentication, market data, and order execution with Schwab
"""

import os
import json
import time
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import asyncio
import aiohttp
from schwab import auth, client
import schwab
from dotenv import load_dotenv

load_dotenv()


class SchwabClient:
    """Client for interacting with Schwab API"""

    def __init__(self, app_key: str, app_secret: str, callback_url: str, token_path: str = "tokens.json"):
        """
        Initialize Schwab client

        Args:
            app_key: Schwab application key
            app_secret: Schwab application secret
            callback_url: OAuth callback URL
            token_path: Path to store authentication tokens
        """
        self.app_key = app_key
        self.app_secret = app_secret
        self.callback_url = callback_url
        self.token_path = token_path
        self.client = None
        self._authenticated = False

    async def authenticate(self) -> bool:
        """
        Authenticate with Schwab API

        Returns:
            True if authentication successful
        """
        try:
            # Try to load existing tokens
            if os.path.exists(self.token_path):
                self.client = auth.client_from_token_file(
                    self.token_path,
                    self.app_key,
                    self.app_secret
                )
            else:
                # Manual authentication required
                self.client = auth.client_from_manual_flow(
                    self.app_key,
                    self.app_secret,
                    self.callback_url,
                    self.token_path
                )

            self._authenticated = True
            return True

        except Exception as e:
            print(f"Authentication failed: {e}")
            self._authenticated = False
            return False

    async def get_quotes(self, symbols: List[str]) -> Dict[str, Any]:
        """
        Get real-time quotes for symbols

        Args:
            symbols: List of ticker symbols

        Returns:
            Dictionary of symbol quotes
        """
        if not self._authenticated:
            raise RuntimeError("Client not authenticated")

        try:
            response = self.client.get_quotes(symbols)
            return response.json()
        except Exception as e:
            print(f"Error fetching quotes: {e}")
            return {}

    async def get_option_chain(
        self,
        symbol: str,
        contract_type: Optional[str] = None,
        strike_count: int = 10,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get options chain for a symbol

        Args:
            symbol: Underlying symbol
            contract_type: 'CALL', 'PUT', or None for both
            strike_count: Number of strikes to retrieve
            from_date: Start date for expiration filter
            to_date: End date for expiration filter

        Returns:
            Options chain data
        """
        if not self._authenticated:
            raise RuntimeError("Client not authenticated")

        try:
            response = self.client.get_option_chain(
                symbol,
                contract_type=contract_type,
                strike_count=strike_count,
                from_date=from_date,
                to_date=to_date
            )
            return response.json()
        except Exception as e:
            print(f"Error fetching option chain: {e}")
            return {}

    async def get_account_info(self, account_number: str) -> Dict[str, Any]:
        """
        Get account information

        Args:
            account_number: Account number

        Returns:
            Account information
        """
        if not self._authenticated:
            raise RuntimeError("Client not authenticated")

        try:
            response = self.client.get_account(account_number)
            return response.json()
        except Exception as e:
            print(f"Error fetching account info: {e}")
            return {}

    async def get_positions(self, account_number: str) -> List[Dict[str, Any]]:
        """
        Get current positions

        Args:
            account_number: Account number

        Returns:
            List of positions
        """
        account_info = await self.get_account_info(account_number)

        if 'securitiesAccount' in account_info:
            return account_info['securitiesAccount'].get('positions', [])
        return []

    async def place_option_order(
        self,
        account_number: str,
        symbol: str,
        option_symbol: str,
        quantity: int,
        order_type: str = "LIMIT",
        price: Optional[float] = None,
        instruction: str = "BUY_TO_OPEN"
    ) -> Dict[str, Any]:
        """
        Place an options order

        Args:
            account_number: Account number
            symbol: Underlying symbol
            option_symbol: Full option symbol
            quantity: Number of contracts
            order_type: MARKET, LIMIT, etc.
            price: Limit price (required for LIMIT orders)
            instruction: BUY_TO_OPEN, SELL_TO_CLOSE, etc.

        Returns:
            Order response
        """
        if not self._authenticated:
            raise RuntimeError("Client not authenticated")

        try:
            # Build order object
            order = {
                "orderType": order_type,
                "session": "NORMAL",
                "duration": "DAY",
                "orderStrategyType": "SINGLE",
                "orderLegCollection": [
                    {
                        "instruction": instruction,
                        "quantity": quantity,
                        "instrument": {
                            "symbol": option_symbol,
                            "assetType": "OPTION"
                        }
                    }
                ]
            }

            if order_type == "LIMIT" and price:
                order["price"] = price

            response = self.client.place_order(account_number, order)
            return {"status": "success", "order_id": response.headers.get('location', '')}

        except Exception as e:
            print(f"Error placing order: {e}")
            return {"status": "error", "message": str(e)}

    async def cancel_order(self, account_number: str, order_id: str) -> bool:
        """
        Cancel an order

        Args:
            account_number: Account number
            order_id: Order ID to cancel

        Returns:
            True if successful
        """
        if not self._authenticated:
            raise RuntimeError("Client not authenticated")

        try:
            self.client.cancel_order(order_id, account_number)
            return True
        except Exception as e:
            print(f"Error canceling order: {e}")
            return False

    async def get_orders(self, account_number: str, days_back: int = 7) -> List[Dict[str, Any]]:
        """
        Get recent orders

        Args:
            account_number: Account number
            days_back: Number of days to look back

        Returns:
            List of orders
        """
        if not self._authenticated:
            raise RuntimeError("Client not authenticated")

        try:
            from_date = datetime.now() - timedelta(days=days_back)
            to_date = datetime.now()

            response = self.client.get_orders_by_path(
                account_number,
                from_entered_datetime=from_date,
                to_entered_datetime=to_date
            )
            return response.json()
        except Exception as e:
            print(f"Error fetching orders: {e}")
            return []


def create_schwab_client() -> SchwabClient:
    """Create and return a Schwab client instance"""
    app_key = os.getenv('SCHWAB_APP_KEY')
    app_secret = os.getenv('SCHWAB_APP_SECRET')
    callback_url = os.getenv('SCHWAB_CALLBACK_URL', 'https://localhost:8080')

    if not app_key or not app_secret:
        raise ValueError("SCHWAB_APP_KEY and SCHWAB_APP_SECRET must be set in environment")

    return SchwabClient(app_key, app_secret, callback_url)
