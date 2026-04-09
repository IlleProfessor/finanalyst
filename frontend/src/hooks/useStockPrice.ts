import { useState, useEffect } from "react";
import { useWebSocket } from "./useWebSocket";
import type { PriceTickMessage } from "@/types";

export function useStockPrice(symbol: string | null) {
  const [price, setPrice] = useState<number | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);

  const wsUrl = symbol
    ? `${window.location.protocol === "https:" ? "wss" : "ws"}://${window.location.host}/ws/prices/${symbol}`
    : null;

  useWebSocket(wsUrl, (event) => {
    try {
      const msg: PriceTickMessage = JSON.parse(event.data);
      setPrice(msg.price);
      setLastUpdated(msg.ts);
    } catch {
      // ignore malformed messages
    }
  });

  // Reset when symbol changes
  useEffect(() => {
    setPrice(null);
    setLastUpdated(null);
  }, [symbol]);

  return { price, lastUpdated };
}
