import { apiClient } from "./client";
import type { Candle, Indicator, Quote } from "@/types";

export const getCandles = (symbol: string, interval = "1d", days = 90) =>
  apiClient.get<Candle[]>(`/stocks/${symbol}/candles`, { params: { interval, days } }).then((r) => r.data);

export const getIndicators = (symbol: string, interval = "1d", days = 90) =>
  apiClient.get<Indicator[]>(`/stocks/${symbol}/indicators`, { params: { interval, days } }).then((r) => r.data);

export const getQuote = (symbol: string) =>
  apiClient.get<Quote>(`/stocks/${symbol}/quote`).then((r) => r.data);
