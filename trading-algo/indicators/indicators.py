import pandas as pd
import numpy as np
from ta.momentum import RSIIndicator
from ta.trend import MACD, EMAIndicator, SMAIndicator
from ta.volatility import BollingerBands


class TechnicalIndicators:
    """Calculate various technical indicators for trading"""

    @staticmethod
    def calculate_rsi(df, period=14, column='close'):
        """
        Calculate Relative Strength Index (RSI)

        Args:
            df: DataFrame with price data
            period: RSI period (default: 14)
            column: Price column to use (default: 'close')

        Returns:
            Series with RSI values
        """
        rsi = RSIIndicator(close=df[column], window=period)
        return rsi.rsi()

    @staticmethod
    def calculate_macd(df, fast=12, slow=26, signal=9, column='close'):
        """
        Calculate MACD (Moving Average Convergence Divergence)

        Args:
            df: DataFrame with price data
            fast: Fast period (default: 12)
            slow: Slow period (default: 26)
            signal: Signal period (default: 9)
            column: Price column to use (default: 'close')

        Returns:
            DataFrame with MACD, signal, and histogram
        """
        macd = MACD(close=df[column], window_fast=fast, window_slow=slow, window_sign=signal)

        result = pd.DataFrame()
        result['macd'] = macd.macd()
        result['macd_signal'] = macd.macd_signal()
        result['macd_histogram'] = macd.macd_diff()

        return result

    @staticmethod
    def calculate_moving_averages(df, short_period=20, long_period=50, column='close'):
        """
        Calculate Simple and Exponential Moving Averages

        Args:
            df: DataFrame with price data
            short_period: Short MA period (default: 20)
            long_period: Long MA period (default: 50)
            column: Price column to use (default: 'close')

        Returns:
            DataFrame with SMA and EMA values
        """
        result = pd.DataFrame()

        # Simple Moving Averages
        result[f'sma_{short_period}'] = SMAIndicator(close=df[column], window=short_period).sma_indicator()
        result[f'sma_{long_period}'] = SMAIndicator(close=df[column], window=long_period).sma_indicator()

        # Exponential Moving Averages
        result[f'ema_{short_period}'] = EMAIndicator(close=df[column], window=short_period).ema_indicator()
        result[f'ema_{long_period}'] = EMAIndicator(close=df[column], window=long_period).ema_indicator()

        return result

    @staticmethod
    def calculate_bollinger_bands(df, period=20, std=2, column='close'):
        """
        Calculate Bollinger Bands

        Args:
            df: DataFrame with price data
            period: BB period (default: 20)
            std: Standard deviation multiplier (default: 2)
            column: Price column to use (default: 'close')

        Returns:
            DataFrame with upper, middle, and lower bands
        """
        bb = BollingerBands(close=df[column], window=period, window_dev=std)

        result = pd.DataFrame()
        result['bb_upper'] = bb.bollinger_hband()
        result['bb_middle'] = bb.bollinger_mavg()
        result['bb_lower'] = bb.bollinger_lband()
        result['bb_width'] = bb.bollinger_wband()

        return result

    @staticmethod
    def calculate_atr(df, period=14):
        """
        Calculate Average True Range (ATR)

        Args:
            df: DataFrame with OHLC data
            period: ATR period (default: 14)

        Returns:
            Series with ATR values
        """
        high = df['high']
        low = df['low']
        close = df['close']

        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())

        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()

        return atr

    @staticmethod
    def calculate_volume_indicators(df, period=20):
        """
        Calculate volume-based indicators

        Args:
            df: DataFrame with volume data
            period: Period for calculations (default: 20)

        Returns:
            DataFrame with volume indicators
        """
        result = pd.DataFrame()

        # Volume Moving Average
        result['volume_sma'] = df['volume'].rolling(window=period).mean()

        # Volume Ratio
        result['volume_ratio'] = df['volume'] / result['volume_sma']

        # On Balance Volume (OBV)
        obv = [0]
        for i in range(1, len(df)):
            if df['close'].iloc[i] > df['close'].iloc[i-1]:
                obv.append(obv[-1] + df['volume'].iloc[i])
            elif df['close'].iloc[i] < df['close'].iloc[i-1]:
                obv.append(obv[-1] - df['volume'].iloc[i])
            else:
                obv.append(obv[-1])

        result['obv'] = obv

        return result

    @staticmethod
    def add_all_indicators(df, config=None):
        """
        Add all technical indicators to DataFrame

        Args:
            df: DataFrame with OHLC data
            config: Configuration object (optional)

        Returns:
            DataFrame with all indicators added
        """
        from config import Config
        cfg = config or Config

        # Make a copy to avoid modifying original
        df_copy = df.copy()

        # RSI
        df_copy['rsi'] = TechnicalIndicators.calculate_rsi(
            df_copy, period=cfg.RSI_PERIOD
        )

        # MACD
        macd_df = TechnicalIndicators.calculate_macd(
            df_copy,
            fast=cfg.MACD_FAST,
            slow=cfg.MACD_SLOW,
            signal=cfg.MACD_SIGNAL
        )
        df_copy = pd.concat([df_copy, macd_df], axis=1)

        # Moving Averages
        ma_df = TechnicalIndicators.calculate_moving_averages(
            df_copy,
            short_period=cfg.MA_SHORT,
            long_period=cfg.MA_LONG
        )
        df_copy = pd.concat([df_copy, ma_df], axis=1)

        # Bollinger Bands
        bb_df = TechnicalIndicators.calculate_bollinger_bands(
            df_copy,
            period=cfg.BOLLINGER_PERIOD,
            std=cfg.BOLLINGER_STD
        )
        df_copy = pd.concat([df_copy, bb_df], axis=1)

        # ATR
        df_copy['atr'] = TechnicalIndicators.calculate_atr(df_copy)

        # Volume Indicators
        if 'volume' in df_copy.columns:
            vol_df = TechnicalIndicators.calculate_volume_indicators(df_copy)
            df_copy = pd.concat([df_copy, vol_df], axis=1)

        return df_copy
