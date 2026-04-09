"""
Feature engineering pipeline.

This module defines the canonical feature vector used by all ML models.
Changing column names or order here breaks model compatibility — bump
MODEL_VERSION in price_predictor.py when you do.
"""
import pandas as pd
import pandas_ta as ta
import numpy as np


FEATURE_COLS = [
    "return_1d", "return_5d", "return_10d",
    "rsi_14",
    "macd_hist",
    "bb_position",       # (close - bb_lower) / (bb_upper - bb_lower), 0→1
    "volume_ratio_20",   # volume / 20-day avg volume
    "atr_norm",          # ATR / close (normalized volatility)
    "sma20_dist",        # (close - SMA20) / SMA20
    "sma50_dist",
]


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Input: OHLCV DataFrame indexed by datetime with columns:
        open, high, low, close, volume
    Returns: DataFrame with FEATURE_COLS columns, NaN rows dropped.
    """
    d = df.copy()
    d.columns = [c.lower() for c in d.columns]

    # Returns
    d["return_1d"] = d["close"].pct_change(1)
    d["return_5d"] = d["close"].pct_change(5)
    d["return_10d"] = d["close"].pct_change(10)

    # RSI
    d.ta.rsi(length=14, append=True)
    d.rename(columns={"RSI_14": "rsi_14"}, inplace=True)

    # MACD histogram
    d.ta.macd(fast=12, slow=26, signal=9, append=True)
    d.rename(columns={"MACDh_12_26_9": "macd_hist"}, inplace=True)

    # Bollinger Bands position
    d.ta.bbands(length=20, append=True)
    bb_range = d["BBU_20_2.0"] - d["BBL_20_2.0"]
    d["bb_position"] = (d["close"] - d["BBL_20_2.0"]) / bb_range.replace(0, np.nan)

    # Volume ratio
    d["vol_sma_20"] = d["volume"].rolling(20).mean()
    d["volume_ratio_20"] = d["volume"] / d["vol_sma_20"].replace(0, np.nan)

    # ATR normalized
    d.ta.atr(length=14, append=True)
    d["atr_norm"] = d["ATRr_14"] / d["close"]

    # SMA distances
    d.ta.sma(length=20, append=True)
    d.ta.sma(length=50, append=True)
    d["sma20_dist"] = (d["close"] - d["SMA_20"]) / d["SMA_20"]
    d["sma50_dist"] = (d["close"] - d["SMA_50"]) / d["SMA_50"]

    return d[FEATURE_COLS].dropna()


def build_labels(df: pd.DataFrame, horizon_days: int = 1) -> pd.Series:
    """
    Binary label: 1 if price is higher `horizon_days` periods ahead, else 0.
    Aligned to the feature DataFrame index.
    """
    future_return = df["close"].pct_change(horizon_days).shift(-horizon_days)
    return (future_return > 0).astype(int)
