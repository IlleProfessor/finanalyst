"""
XGBoost-based next-day price direction predictor.

Outputs:
  direction: "up" | "down"
  confidence: float 0–1
  predicted_price: float (naive: close * (1 ± avg_move))
"""
import os
import joblib
import logging
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import yfinance as yf
import xgboost as xgb

from ml.data.feature_engineering import build_features, FEATURE_COLS

logger = logging.getLogger(__name__)

MODEL_VERSION = "xgb-v1"
MODEL_DIR = Path(__file__).parent.parent / "artifacts"


class PricePredictor:
    def __init__(self):
        self._model: xgb.XGBClassifier | None = None

    def _load_model(self) -> xgb.XGBClassifier:
        if self._model is None:
            model_path = MODEL_DIR / f"{MODEL_VERSION}.joblib"
            if not model_path.exists():
                logger.warning("No trained model found at %s — using untrained stub", model_path)
                self._model = xgb.XGBClassifier(n_estimators=100, max_depth=4, use_label_encoder=False, eval_metric="logloss")
            else:
                self._model = joblib.load(model_path)
        return self._model

    def predict(self, symbol: str, horizon: str = "1d") -> dict:
        horizon_days = {"1d": 1, "1w": 5}.get(horizon, 1)

        # Fetch recent history
        ticker = yf.Ticker(symbol)
        df = ticker.history(period="6mo", interval="1d", auto_adjust=True)
        if df.empty or len(df) < 60:
            raise ValueError(f"Insufficient history for {symbol}")

        features_df = build_features(df)
        if features_df.empty:
            raise ValueError(f"Feature engineering produced no rows for {symbol}")

        latest_features = features_df.iloc[[-1]][FEATURE_COLS].values
        latest_close = float(df["Close"].iloc[-1])

        model = self._load_model()
        try:
            proba = model.predict_proba(latest_features)[0]
            direction = "up" if proba[1] > 0.5 else "down"
            confidence = round(float(max(proba)), 4)
        except Exception:
            # Model not trained yet — return neutral stub
            direction = "neutral"
            confidence = 0.5
            proba = [0.5, 0.5]

        # Naive price target: close ± average daily move
        avg_move = float(df["Close"].pct_change().abs().tail(20).mean())
        sign = 1 if direction == "up" else -1
        predicted_price = round(latest_close * (1 + sign * avg_move * horizon_days), 4)

        return {
            "model_version": MODEL_VERSION,
            "direction": direction,
            "confidence": confidence,
            "predicted_price": predicted_price,
            "features": {col: round(float(v), 6) for col, v in zip(FEATURE_COLS, latest_features[0])},
        }
