"""Trading strategies module"""
from .base_strategy import BaseStrategy
from .daily_range_breakout import DailyRangeBreakout

__all__ = ['BaseStrategy', 'DailyRangeBreakout']
