export interface Candle {
  time: string;
  symbol: string;
  interval: string;
  open: number | null;
  high: number | null;
  low: number | null;
  close: number | null;
  volume: number | null;
}

export interface Indicator {
  time: string;
  symbol: string;
  interval: string;
  sma_20: number | null;
  sma_50: number | null;
  ema_12: number | null;
  ema_26: number | null;
  rsi_14: number | null;
  macd: number | null;
  macd_signal: number | null;
  macd_hist: number | null;
  bb_upper: number | null;
  bb_mid: number | null;
  bb_lower: number | null;
  atr_14: number | null;
}

export interface Quote {
  symbol: string;
  price: number;
  change: number;
  change_pct: number;
  volume: number | null;
  timestamp: string;
}

export interface WatchlistSymbol {
  symbol: string;
  added_at: string;
}

export interface Watchlist {
  id: string;
  name: string;
  created_at: string;
  symbols: WatchlistSymbol[];
}

export interface Article {
  id: string;
  published_at: string;
  source: string;
  headline: string;
  summary: string | null;
  url: string;
  sentiment_label: "positive" | "negative" | "neutral" | null;
  sentiment_score: number | null;
  related_symbols: string[] | null;
}

export interface SentimentSummary {
  symbol: string;
  sentiment_avg: number | null;
  article_count: number;
  positive_count: number;
  negative_count: number;
  neutral_count: number;
}

export interface Prediction {
  id: string;
  created_at: string;
  symbol: string;
  interval: string;
  horizon: string;
  model_version: string;
  predicted_price: number | null;
  predicted_direction: "up" | "down" | "neutral" | null;
  confidence: number | null;
}

export interface PriceTickMessage {
  symbol: string;
  price: number;
  ts: string;
}
