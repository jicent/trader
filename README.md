# Options Trading Bot - Live Trading System

A sophisticated Python-based options trading bot with Schwab API integration, featuring market data streaming, advanced options analysis with Greeks calculation, and multiple trading strategies with comprehensive risk management.

## Features

🚀 **Core Capabilities**
- Real-time market data streaming for stocks and options
- Advanced options analysis with Black-Scholes Greeks calculation
- Multiple options strategies: Covered Calls, Cash-Secured Puts, Vertical Spreads, Iron Condors
- Options maximizing strategy to find highest probability/return trades
- Paper trading simulation mode for risk-free strategy testing
- Comprehensive risk management with position sizing and portfolio limits

📊 **Analytics & Risk Management**
- Real-time Greeks calculation (Delta, Gamma, Theta, Vega, Rho)
- Implied volatility calculation
- Expected return and probability of profit analysis
- Portfolio-level Greeks aggregation
- Stop-loss and take-profit automation
- Daily loss limits and position size limits
- Diversification controls

🔒 **Safety Features**
- Paper trading mode (default)
- Multiple risk checks before order execution
- Automatic position monitoring and exit conditions
- Comprehensive logging of all operations
- Commission and slippage simulation

## Project Structure

```
trader/
├── src/
│   ├── api/
│   │   └── schwab_client.py         # Schwab API integration
│   ├── data/
│   │   └── market_data_stream.py    # Real-time data streaming
│   ├── strategy/
│   │   ├── options_analyzer.py      # Options analysis & Greeks
│   │   └── options_strategy.py      # Trading strategies
│   ├── execution/
│   │   └── paper_trading.py         # Paper trading engine
│   ├── risk/
│   │   └── risk_manager.py          # Risk management
│   ├── portfolio/
│   │   └── portfolio_manager.py     # Portfolio tracking
│   ├── utils/
│   │   └── logger.py                # Logging utilities
│   └── trading_bot.py               # Main orchestrator
├── config.yaml                      # Configuration
├── .env.example                     # Environment variables template
├── requirements.txt                 # Dependencies
├── run.py                          # Run script
└── README.md                       # This file
```

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd trader
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your credentials
nano .env
```

Required environment variables:
```bash
SCHWAB_APP_KEY=your_app_key_here
SCHWAB_APP_SECRET=your_app_secret_here
SCHWAB_CALLBACK_URL=https://localhost:8080
TRADING_MODE=PAPER  # Start with PAPER mode
ACCOUNT_NUMBER=your_account_number
```

### 5. Get Schwab API Credentials

1. Go to [Schwab Developer Portal](https://developer.schwab.com/)
2. Create a new app
3. Get your App Key and App Secret
4. Set callback URL to `https://localhost:8080`

## Configuration

Edit `config.yaml` to customize:

### Trading Symbols
```yaml
trading:
  symbols:
    - SPY
    - QQQ
    - AAPL
    - MSFT
    - TSLA
```

### Risk Management
```yaml
risk_management:
  max_position_size: 10000        # Max $ per position
  max_daily_loss: 5000           # Max daily loss
  max_portfolio_risk: 0.05       # Max 5% portfolio risk
  max_open_positions: 10         # Max concurrent positions
  stop_loss_percentage: 0.20     # 20% stop loss
  take_profit_percentage: 0.50   # 50% take profit
```

### Strategy Parameters
```yaml
options_strategy:
  strategy_type: "maximize_premium"
  min_days_to_expiry: 7
  max_days_to_expiry: 45
  min_option_volume: 100
  min_open_interest: 500
  min_delta: 0.30
  max_delta: 0.70
  preferred_strategies:
    - "covered_call"
    - "cash_secured_put"
    - "vertical_spread"
    - "iron_condor"
```

## Usage

### Start the Bot

```bash
# Make run script executable
chmod +x run.py

# Start trading bot
python run.py
```

### First Run - Authentication

On first run, you'll need to authenticate with Schwab:

1. Bot will open a browser window
2. Log in to your Schwab account
3. Authorize the application
4. You'll be redirected to localhost (this is expected)
5. Copy the full redirect URL
6. Paste it into the terminal

Your authentication token will be saved for future use.

### Monitor the Bot

The bot will:
1. Stream real-time market data for configured symbols
2. Analyze options chains every 60 seconds
3. Generate trading signals based on your strategies
4. Execute trades in paper trading mode (simulated)
5. Monitor positions and apply stop-loss/take-profit
6. Log all activities to console and log files

### View Results

```bash
# Check logs
tail -f logs/trading_bot.log

# Results are exported on shutdown
# Located in: logs/trading_results_TIMESTAMP.json
```

## Trading Strategies

### 1. Covered Call
- **Setup**: Own 100 shares + Sell 1 OTM call
- **Goal**: Generate income from premium
- **Risk**: Limited upside if stock rallies past strike

### 2. Cash-Secured Put
- **Setup**: Sell 1 OTM put with cash reserved
- **Goal**: Get paid to potentially buy stock at lower price
- **Risk**: Must buy stock if assigned

### 3. Vertical Spread (Bull Call)
- **Setup**: Buy 1 call + Sell 1 higher strike call
- **Goal**: Limited risk bullish play
- **Risk**: Limited profit potential

### 4. Iron Condor
- **Setup**: OTM put spread + OTM call spread
- **Goal**: Profit from low volatility
- **Risk**: Defined max loss if stock moves significantly

## Options Analysis

The bot calculates:

### Greeks
- **Delta**: Price sensitivity to underlying movement
- **Gamma**: Rate of delta change
- **Theta**: Time decay per day
- **Vega**: Sensitivity to volatility changes
- **Rho**: Sensitivity to interest rate changes

### Scoring Factors
- Expected ROI (30% weight)
- Probability of profit (25% weight)
- Liquidity - volume and open interest (20% weight)
- Greeks in preferred range (15% weight)
- Bid-ask spread tightness (10% weight)

## Risk Management

### Pre-Trade Checks
✓ Daily loss limit not exceeded
✓ Position size within limits
✓ Sufficient cash available
✓ Maximum positions not exceeded
✓ Portfolio risk limits respected
✓ Symbol diversification maintained
✓ Portfolio Greeks within bounds

### Position Management
- Automatic stop-loss at 20% (configurable)
- Automatic take-profit at 50% (configurable)
- Exit 2 days before option expiration
- Continuous position monitoring

## Paper Trading vs Live Trading

### Paper Trading (Default)
- No real money at risk
- Simulates order fills with slippage
- Includes commission costs
- Perfect for testing strategies

### Live Trading (Use with Caution)
```bash
# In .env file
TRADING_MODE=LIVE
```

⚠️ **WARNING**: Only switch to LIVE mode after:
1. Thoroughly testing in PAPER mode
2. Understanding all strategies
3. Reviewing risk parameters
4. Starting with small position sizes

## Performance Monitoring

### Real-Time Statistics
- Portfolio value and returns
- Win rate and P&L
- Open positions count
- Portfolio Greeks (Delta, Theta, etc.)
- Daily P&L tracking

### Export Results
On shutdown, the bot exports:
- Complete trade history
- Final statistics
- Equity curve data
- Position details

Located in: `logs/trading_results_TIMESTAMP.json`

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-mock

# Run tests
pytest tests/

# Run with coverage
pytest --cov=src tests/
```

### Adding New Strategies

1. Edit `src/strategy/options_strategy.py`
2. Add new strategy method (e.g., `_analyze_butterfly_spread`)
3. Update config.yaml to include new strategy
4. Test in paper mode

## Troubleshooting

### Authentication Issues
```bash
# Delete token file and re-authenticate
rm tokens.json
python run.py
```

### API Rate Limits
- Schwab has rate limits on API calls
- Bot is configured to respect these limits
- Adjust refresh intervals in config if needed

### No Signals Generated
- Check if options chains are loading (log output)
- Verify strategy parameters aren't too restrictive
- Ensure symbols have active options markets

### Import Errors
```bash
# Ensure you're in virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

## Best Practices

### For Testing
1. Start with paper trading mode
2. Use small simulated capital ($10,000)
3. Test with 1-2 symbols first
4. Monitor for a full trading day
5. Review results before expanding

### For Live Trading
1. Start with minimal position sizes
2. Trade liquid underlyings (SPY, QQQ, etc.)
3. Focus on high-probability strategies
4. Monitor positions actively
5. Keep stop-losses tight initially
6. Review and adjust parameters regularly

### Risk Management
- Never risk more than 2% per trade
- Keep portfolio risk under 10%
- Maintain diversification across symbols
- Set realistic profit targets
- Use stop-losses religiously

## Logging

Logs include:
- All trading signals generated
- Orders placed and filled
- Positions opened and closed
- Risk management decisions
- Performance statistics
- Errors and exceptions

Log levels:
- **INFO**: Normal operations
- **WARNING**: Risk rejections
- **ERROR**: Exceptions and failures

## License

This project is for educational purposes. Use at your own risk.

## Disclaimer

⚠️ **IMPORTANT DISCLAIMERS**:

1. This software is provided for educational purposes only
2. Options trading carries significant risk of loss
3. Past performance does not guarantee future results
4. Always test thoroughly in paper trading mode first
5. Never trade with money you cannot afford to lose
6. The authors are not responsible for any trading losses
7. Consult with a financial advisor before live trading

## Support

For issues or questions:
1. Check the logs in `logs/trading_bot.log`
2. Review configuration in `config.yaml`
3. Ensure API credentials are correct
4. Verify internet connection for API access

## Roadmap

Future enhancements:
- [ ] Web dashboard for monitoring
- [ ] Backtesting engine with historical data
- [ ] Machine learning for signal optimization
- [ ] Additional strategy types (Butterflies, Calendars)
- [ ] Alert system (email, SMS, Slack)
- [ ] Multi-account support
- [ ] Advanced portfolio analytics

## Contributing

Contributions are welcome! Please:
1. Test thoroughly in paper mode
2. Follow existing code style
3. Add tests for new features
4. Update documentation

---

**Happy Trading! 📈**
