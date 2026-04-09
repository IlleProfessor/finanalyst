import { useEffect, useRef, useCallback } from "react";

type MessageHandler = (event: MessageEvent) => void;

export function useWebSocket(url: string | null, onMessage: MessageHandler) {
  const wsRef = useRef<WebSocket | null>(null);
  const onMessageRef = useRef(onMessage);
  onMessageRef.current = onMessage;

  const connect = useCallback(() => {
    if (!url) return;
    const ws = new WebSocket(url);
    wsRef.current = ws;

    ws.onmessage = (e) => onMessageRef.current(e);
    ws.onclose = () => {
      // Reconnect after 3s on unexpected close
      setTimeout(connect, 3000);
    };

    return () => ws.close();
  }, [url]);

  useEffect(() => {
    const cleanup = connect();
    return cleanup;
  }, [connect]);

  return wsRef;
}
