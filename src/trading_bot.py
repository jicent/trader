"""
Main Trading Bot
Orchestrates all components for live options trading
"""

import asyncio
import yaml
import os
from datetime import datetime
from typing import Dict, List
from dotenv import load_dotenv

from api.schwab_client import create_schwab_client
from data.market_data_stream import MarketDataStream
from strategy.options_analyzer import OptionsAnalyzer
from strategy.options_strategy import OptionsMaximizingStrategy
from execution.paper_trading import PaperTradingEngine
from risk.risk_manager import RiskManager
from portfolio.portfolio_manager import PortfolioManager
from utils.logger import setup_logger, TradingLogger


class OptionsTradinBot:
    """Main trading bot orchestrator"""

    def __init__(self, config_path: str = 'config.yaml'):
        """
        Initialize trading bot

        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Load environment variables
        load_dotenv()

        # Setup logging
        log_config = self.config.get('logging', {})
        logger = setup_logger(
            level=log_config.get('level', 'INFO'),
            log_file=log_config.get('file_path') if log_config.get('file_output') else None
        )
        self.logger = TradingLogger(logger)
        self.base_logger = logger

        # Initialize components
        self.trading_mode = os.getenv('TRADING_MODE', self.config['trading']['mode'])
        self.symbols = self.config['trading']['symbols']

        self.base_logger.info(f"Initializing Options Trading Bot in {self.trading_mode} mode")

        # API Client
        self.schwab_client = None
        self.authenticated = False

        # Market Data
        self.market_stream = None

        # Strategy
        self.analyzer = OptionsAnalyzer(risk_free_rate=0.05)
        self.strategy = OptionsMaximizingStrategy(
            self.config['options_strategy'],
            self.analyzer
        )

        # Execution
        sim_config = self.config.get('simulation', {})
        self.paper_trader = PaperTradingEngine(
            initial_capital=sim_config.get('initial_capital', 100000),
            commission_per_contract=sim_config.get('commission_per_contract', 0.65),
            slippage=sim_config.get('slippage_percentage', 0.001)
        )

        # Risk Management
        self.risk_manager = RiskManager(self.config['risk_management'])

        # Portfolio
        self.portfolio = PortfolioManager(
            sim_config.get('initial_capital', 100000)
        )

        # Control flags
        self.is_running = False
        self.trading_enabled = True

    async def start(self):
        """Start the trading bot"""
        self.base_logger.info("=" * 60)
        self.base_logger.info("Starting Options Trading Bot")
        self.base_logger.info("=" * 60)

        # Authenticate with Schwab
        self.schwab_client = create_schwab_client()
        self.authenticated = await self.schwab_client.authenticate()

        if not self.authenticated:
            self.base_logger.error("Failed to authenticate with Schwab API")
            return

        self.base_logger.info("✓ Authenticated with Schwab API")

        # Initialize market data stream
        self.market_stream = MarketDataStream(
            self.schwab_client,
            self.symbols,
            options_enabled=True
        )

        # Subscribe to market data updates
        self.market_stream.subscribe_quotes(self.on_quote_update)
        self.market_stream.subscribe_options(self.on_options_update)

        self.base_logger.info(f"✓ Market data stream initialized for {len(self.symbols)} symbols")

        # Start main loop
        self.is_running = True

        try:
            # Run market data streaming and trading loop concurrently
            await asyncio.gather(
                self.market_stream.start_streaming(),
                self.trading_loop(),
                self.monitoring_loop()
            )
        except KeyboardInterrupt:
            self.base_logger.info("Received shutdown signal")
        finally:
            await self.shutdown()

    async def trading_loop(self):
        """Main trading logic loop"""
        self.base_logger.info("✓ Trading loop started")

        while self.is_running:
            try:
                if not self.trading_enabled:
                    await asyncio.sleep(10)
                    continue

                # Get current market data
                all_quotes = self.market_stream.get_all_quotes()
                all_options = self.market_stream.get_all_options_chains()

                # Generate signals for each symbol
                all_signals = []
                for symbol in self.symbols:
                    quote = all_quotes.get(symbol)
                    options_chain = all_options.get(symbol)

                    if not quote or not options_chain:
                        continue

                    signals = await self.strategy.generate_signals(
                        symbol,
                        quote,
                        options_chain
                    )

                    all_signals.extend(signals)

                # Filter signals by risk
                portfolio_value = self.paper_trader.get_portfolio_value()
                current_positions = self.paper_trader.get_open_positions()

                filtered_signals = self.strategy.filter_signals_by_risk(
                    all_signals,
                    portfolio_value,
                    current_positions,
                    self.config['risk_management']
                )

                # Execute top signals
                for signal in filtered_signals[:3]:  # Limit to top 3 signals
                    await self.execute_signal(signal)

                # Check exit conditions for existing positions
                await self.manage_positions()

                # Wait before next iteration
                await asyncio.sleep(60)  # Run every minute

            except Exception as e:
                self.logger.log_error(e, "in trading loop")
                await asyncio.sleep(10)

    async def execute_signal(self, signal: Dict):
        """
        Execute a trading signal

        Args:
            signal: Trading signal
        """
        try:
            self.logger.log_signal(signal)

            # Risk check
            portfolio_value = self.paper_trader.get_portfolio_value()
            current_positions = self.paper_trader.get_open_positions()
            cash = self.paper_trader.cash

            risk_check = self.risk_manager.check_order(
                signal,
                portfolio_value,
                current_positions,
                cash
            )

            if not risk_check['approved']:
                self.logger.log_risk_rejection(risk_check['reason'])
                return

            # Calculate position size
            position_size = self.risk_manager.calculate_position_size(
                signal,
                portfolio_value,
                risk_per_trade=0.02
            )

            # Execute order based on strategy
            if signal['strategy'] in ['covered_call', 'cash_secured_put']:
                await self.execute_single_leg_order(signal, position_size)
            elif signal['strategy'] in ['bull_call_spread', 'iron_condor']:
                await self.execute_multi_leg_order(signal, position_size)

        except Exception as e:
            self.logger.log_error(e, "executing signal")

    async def execute_single_leg_order(self, signal: Dict, quantity: int):
        """Execute single-leg option order"""
        option = signal['option']
        action = signal['type']

        order_result = self.paper_trader.place_order(
            symbol=signal['symbol'],
            option_symbol=option['symbol'],
            quantity=quantity,
            action=action,
            order_type="LIMIT",
            limit_price=option['bid'] if 'SELL' in action else option['ask'],
            option_data=option
        )

        if order_result['status'] == 'FILLED':
            self.logger.log_fill(order_result)

            # Add to portfolio
            position = self.paper_trader.positions.get(option['symbol'])
            if position:
                self.portfolio.add_position(position)
                self.logger.log_position_opened(position)

    async def execute_multi_leg_order(self, signal: Dict, quantity: int):
        """Execute multi-leg option spread"""
        for leg in signal.get('legs', []):
            if leg['asset'] != 'OPTION':
                continue

            action = f"{leg['action']}_TO_OPEN"
            option_data = {
                'symbol': leg['symbol'],
                'strike': leg['strike'],
                'type': leg['type'],
                'expiration': leg['expiration'],
                'bid': leg.get('price', 0) - 0.05,
                'ask': leg.get('price', 0) + 0.05,
            }

            order_result = self.paper_trader.place_order(
                symbol=signal['symbol'],
                option_symbol=leg['symbol'],
                quantity=quantity,
                action=action,
                order_type="LIMIT",
                limit_price=leg.get('price'),
                option_data=option_data
            )

            if order_result['status'] == 'FILLED':
                self.logger.log_fill(order_result)

    async def manage_positions(self):
        """Manage existing positions and check exit conditions"""
        current_positions = self.paper_trader.get_open_positions()

        for position in current_positions:
            option_symbol = position['option_symbol']
            current_price = position.get('current_price', position['avg_price'])

            # Check exit conditions
            exit_reason = self.risk_manager.check_exit_conditions(
                position,
                current_price
            )

            if exit_reason:
                await self.close_position(position, exit_reason)

    async def close_position(self, position: Dict, reason: str):
        """Close a position"""
        try:
            option_symbol = position['option_symbol']
            quantity = abs(position['quantity'])

            # Determine closing action
            if position['quantity'] > 0:
                action = "SELL_TO_CLOSE"
            else:
                action = "BUY_TO_CLOSE"

            order_result = self.paper_trader.place_order(
                symbol=position['symbol'],
                option_symbol=option_symbol,
                quantity=quantity,
                action=action,
                order_type="MARKET",
                option_data=position['option_data']
            )

            if order_result['status'] == 'FILLED':
                pnl = position.get('unrealized_pnl', 0)
                self.logger.log_position_closed(position, pnl)
                self.base_logger.info(f"Close reason: {reason}")

                # Update risk manager
                self.risk_manager.update_daily_pnl(pnl)

                # Remove from portfolio
                self.portfolio.remove_position(option_symbol)

        except Exception as e:
            self.logger.log_error(e, f"closing position {option_symbol}")

    async def on_quote_update(self, symbol: str, quote: Dict):
        """Handle quote updates"""
        # Update paper trading positions
        pass

    async def on_options_update(self, symbol: str, options_chain: Dict):
        """Handle options chain updates"""
        # Options data is updated in the stream
        pass

    async def monitoring_loop(self):
        """Monitor and log performance"""
        self.base_logger.info("✓ Monitoring loop started")

        while self.is_running:
            try:
                await asyncio.sleep(300)  # Every 5 minutes

                # Get statistics
                stats = self.paper_trader.get_statistics()
                self.logger.log_performance(stats)

                # Record performance
                self.portfolio.record_performance(stats['portfolio_value'])

                # Get risk metrics
                risk_metrics = self.risk_manager.get_risk_metrics(
                    stats['portfolio_value'],
                    self.paper_trader.get_open_positions()
                )

                self.base_logger.info(
                    f"Risk Metrics - Delta: {risk_metrics['total_delta']:.2f}, "
                    f"Theta: {risk_metrics['total_theta']:.2f}, "
                    f"Positions: {risk_metrics['positions_count']}"
                )

            except Exception as e:
                self.logger.log_error(e, "in monitoring loop")

    async def shutdown(self):
        """Shutdown the bot gracefully"""
        self.base_logger.info("Shutting down trading bot...")

        self.is_running = False

        # Stop market data stream
        if self.market_stream:
            await self.market_stream.stop_streaming()

        # Export results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        results_file = f"logs/trading_results_{timestamp}.json"
        self.paper_trader.export_results(results_file)

        # Final statistics
        final_stats = self.paper_trader.get_statistics()
        self.logger.log_performance(final_stats)

        self.base_logger.info("=" * 60)
        self.base_logger.info("Trading Bot Shutdown Complete")
        self.base_logger.info("=" * 60)


async def main():
    """Main entry point"""
    bot = OptionsTradinBot()
    await bot.start()


if __name__ == "__main__":
    asyncio.run(main())
