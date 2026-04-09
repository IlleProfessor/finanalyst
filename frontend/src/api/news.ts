import { apiClient } from "./client";
import type { Article, SentimentSummary } from "@/types";

export const getNews = (symbol?: string, hours = 24) =>
  apiClient.get<Article[]>("/news/", { params: { symbol, hours } }).then((r) => r.data);

export const getSentiment = (symbol: string, hours = 24) =>
  apiClient.get<SentimentSummary>(`/news/sentiment/${symbol}`, { params: { hours } }).then((r) => r.data);
