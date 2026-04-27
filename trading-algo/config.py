import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for trading algorithm"""

    # Exchange Configuration
    EXCHANGE = os.getenv('EXCHANGE', 'binance')
    API_KEY = os.getenv('API_KEY', '')
    API_SECRET = os.getenv('API_SECRET', '')

    # Trading Pair Configuration
    SYMBOL = os.getenv('SYMBOL', 'BTC/USDT')
    TIMEFRAME = os.getenv('TIMEFRAME', '1h')

    # Capital Management
    INITIAL_CAPITAL = float(os.getenv('INITIAL_CAPITAL', 10000))

    # Risk Management
    MAX_POSITION_SIZE = float(os.getenv('MAX_POSITION_SIZE', 0.1))  # 10% of capital per trade
    STOP_LOSS_PERCENT = float(os.getenv('STOP_LOSS_PERCENT', 2.0))
    TAKE_PROFIT_PERCENT = float(os.getenv('TAKE_PROFIT_PERCENT', 5.0))

    # Backtesting Configuration
    BACKTEST_START_DATE = '2023-01-01'
    BACKTEST_END_DATE = '2024-12-31'

    # Technical Indicators Parameters
    RSI_PERIOD = 14
    RSI_OVERBOUGHT = 70
    RSI_OVERSOLD = 30

    MACD_FAST = 12
    MACD_SLOW = 26
    MACD_SIGNAL = 9

    MA_SHORT = 20
    MA_LONG = 50

    BOLLINGER_PERIOD = 20
    BOLLINGER_STD = 2

    # Trading Fees
    MAKER_FEE = 0.001  # 0.1%
    TAKER_FEE = 0.001  # 0.1%
