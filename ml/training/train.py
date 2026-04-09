"""
Training script for the XGBoost price direction model.

Usage:
    python -m ml.training.train --symbols AAPL MSFT GOOGL AMZN --horizon 1d

Saves model artifact to ml/artifacts/xgb-v1.joblib and logs to MLflow.
"""
import argparse
import logging
from pathlib import Path

import joblib
import mlflow
import numpy as np
import pandas as pd
import xgboost as xgb
import yfinance as yf
from sklearn.metrics import roc_auc_score, accuracy_score
from sklearn.model_selection import TimeSeriesSplit

from ml.data.feature_engineering import build_features, build_labels, FEATURE_COLS
from ml.models.price_predictor import MODEL_VERSION

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ARTIFACT_DIR = Path(__file__).parent.parent / "artifacts"
ARTIFACT_DIR.mkdir(exist_ok=True)

DEFAULT_SYMBOLS = [
    "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "TSLA",
    "META", "JPM", "V", "NFLX", "AMD", "INTC",
]


def load_dataset(symbols: list[str], horizon_days: int) -> tuple[pd.DataFrame, pd.Series]:
    X_parts, y_parts = [], []
    for symbol in symbols:
        try:
            df = yf.Ticker(symbol).history(period="5y", interval="1d", auto_adjust=True)
            if len(df) < 200:
                continue
            X = build_features(df)
            y = build_labels(df, horizon_days).reindex(X.index).dropna()
            X = X.loc[y.index]
            X_parts.append(X)
            y_parts.append(y)
            logger.info("%s: %d samples", symbol, len(X))
        except Exception as e:
            logger.warning("Skipping %s: %s", symbol, e)

    return pd.concat(X_parts), pd.concat(y_parts)


def train(symbols: list[str], horizon: str):
    horizon_days = {"1d": 1, "1w": 5}[horizon]

    mlflow.set_experiment("finanalyst-price-predictor")
    with mlflow.start_run(run_name=f"{MODEL_VERSION}-{horizon}"):
        mlflow.log_params({"horizon": horizon, "symbols": len(symbols), "feature_count": len(FEATURE_COLS)})

        logger.info("Loading dataset...")
        X, y = load_dataset(symbols, horizon_days)
        logger.info("Total samples: %d  |  Up: %.1f%%", len(X), y.mean() * 100)

        # Time-series cross-validation (no data leakage)
        tscv = TimeSeriesSplit(n_splits=5)
        auc_scores = []

        for fold, (train_idx, val_idx) in enumerate(tscv.split(X)):
            X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
            y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]

            model = xgb.XGBClassifier(
                n_estimators=300,
                max_depth=4,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                use_label_encoder=False,
                eval_metric="logloss",
                random_state=42,
            )
            model.fit(X_train, y_train, eval_set=[(X_val, y_val)], verbose=False)
            preds = model.predict_proba(X_val)[:, 1]
            auc = roc_auc_score(y_val, preds)
            acc = accuracy_score(y_val, (preds > 0.5).astype(int))
            auc_scores.append(auc)
            logger.info("Fold %d — AUC: %.4f  Accuracy: %.4f", fold + 1, auc, acc)

        mean_auc = float(np.mean(auc_scores))
        mlflow.log_metric("cv_mean_auc", mean_auc)
        logger.info("CV Mean AUC: %.4f", mean_auc)

        # Final model on full dataset
        final_model = xgb.XGBClassifier(
            n_estimators=300, max_depth=4, learning_rate=0.05,
            subsample=0.8, colsample_bytree=0.8,
            use_label_encoder=False, eval_metric="logloss", random_state=42,
        )
        final_model.fit(X, y)

        model_path = ARTIFACT_DIR / f"{MODEL_VERSION}.joblib"
        joblib.dump(final_model, model_path)
        mlflow.log_artifact(str(model_path))
        logger.info("Model saved to %s", model_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--symbols", nargs="+", default=DEFAULT_SYMBOLS)
    parser.add_argument("--horizon", choices=["1d", "1w"], default="1d")
    args = parser.parse_args()
    train(args.symbols, args.horizon)
