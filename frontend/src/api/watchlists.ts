import { apiClient } from "./client";
import type { Watchlist } from "@/types";

export const getWatchlists = () =>
  apiClient.get<Watchlist[]>("/watchlists/").then((r) => r.data);

export const createWatchlist = (name: string) =>
  apiClient.post<Watchlist>("/watchlists/", { name }).then((r) => r.data);

export const deleteWatchlist = (id: string) =>
  apiClient.delete(`/watchlists/${id}`);

export const addSymbol = (watchlistId: string, symbol: string) =>
  apiClient.post<Watchlist>(`/watchlists/${watchlistId}/symbols`, { symbol }).then((r) => r.data);

export const removeSymbol = (watchlistId: string, symbol: string) =>
  apiClient.delete(`/watchlists/${watchlistId}/symbols/${symbol}`);
