from abc import ABC, abstractmethod
import pandas as pd


class BaseStrategy(ABC):
    """Base class for all trading strategies"""

    def __init__(self, name="BaseStrategy"):
        self.name = name
        self.positions = []
        self.signals = pd.DataFrame()

    @abstractmethod
    def generate_signals(self, df):
        """
        Generate trading signals based on the strategy logic

        Args:
            df: DataFrame with OHLCV data and indicators

        Returns:
            DataFrame with signals (1 for buy, -1 for sell, 0 for hold)
        """
        pass

    def calculate_position_size(self, capital, price, risk_percent=0.02):
        """
        Calculate position size based on available capital and risk

        Args:
            capital: Available capital
            price: Current price
            risk_percent: Risk percentage per trade (default: 2%)

        Returns:
            Number of units to trade
        """
        risk_amount = capital * risk_percent
        position_size = risk_amount / price
        return position_size

    def get_entry_signal(self, row):
        """
        Check if there's an entry signal

        Args:
            row: DataFrame row with current candle data

        Returns:
            1 for long, -1 for short, 0 for no signal
        """
        if 'signal' in row.index:
            return row['signal']
        return 0

    def get_exit_signal(self, row, position_type, entry_price, stop_loss_pct, take_profit_pct):
        """
        Check if there's an exit signal based on stop-loss or take-profit

        Args:
            row: DataFrame row with current candle data
            position_type: 1 for long, -1 for short
            entry_price: Entry price of the position
            stop_loss_pct: Stop-loss percentage
            take_profit_pct: Take-profit percentage

        Returns:
            True if should exit, False otherwise
        """
        current_price = row['close']

        if position_type == 1:  # Long position
            stop_loss = entry_price * (1 - stop_loss_pct / 100)
            take_profit = entry_price * (1 + take_profit_pct / 100)

            if current_price <= stop_loss or current_price >= take_profit:
                return True

        elif position_type == -1:  # Short position
            stop_loss = entry_price * (1 + stop_loss_pct / 100)
            take_profit = entry_price * (1 - take_profit_pct / 100)

            if current_price >= stop_loss or current_price <= take_profit:
                return True

        return False

    def __str__(self):
        return f"Strategy: {self.name}"

    def __repr__(self):
        return self.__str__()
