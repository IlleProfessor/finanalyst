import { apiClient } from "./client";
import type { Prediction } from "@/types";

export const getPredictions = (symbol: string, horizon = "1d") =>
  apiClient.get<Prediction[]>(`/predictions/${symbol}`, { params: { horizon } }).then((r) => r.data);
