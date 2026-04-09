import { useEffect, useRef } from "react";
import { useQuery } from "@tanstack/react-query";
import { createChart, ColorType, type IChartApi, type ISeriesApi, type CandlestickData, type Time } from "lightweight-charts";
import { getCandles } from "@/api/stocks";

interface Props {
  symbol: string;
}

export default function PriceChart({ symbol }: Props) {
  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);
  const seriesRef = useRef<ISeriesApi<"Candlestick"> | null>(null);

  const { data: candles } = useQuery({
    queryKey: ["candles", symbol, "1d"],
    queryFn: () => getCandles(symbol, "1d", 180),
    enabled: !!symbol,
  });

  // Init chart
  useEffect(() => {
    if (!chartContainerRef.current) return;

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: "#111827" },
        textColor: "#9ca3af",
      },
      grid: {
        vertLines: { color: "#1f2937" },
        horzLines: { color: "#1f2937" },
      },
      width: chartContainerRef.current.clientWidth,
      height: 380,
    });

    const series = chart.addCandlestickSeries({
      upColor: "#22c55e",
      downColor: "#ef4444",
      borderUpColor: "#22c55e",
      borderDownColor: "#ef4444",
      wickUpColor: "#22c55e",
      wickDownColor: "#ef4444",
    });

    chartRef.current = chart;
    seriesRef.current = series;

    const ro = new ResizeObserver(() => {
      chart.applyOptions({ width: chartContainerRef.current!.clientWidth });
    });
    ro.observe(chartContainerRef.current);

    return () => {
      ro.disconnect();
      chart.remove();
    };
  }, []);

  // Feed data
  useEffect(() => {
    if (!seriesRef.current || !candles) return;
    const data: CandlestickData[] = candles
      .filter((c) => c.open && c.high && c.low && c.close)
      .map((c) => ({
        time: (new Date(c.time).getTime() / 1000) as Time,
        open: c.open!,
        high: c.high!,
        low: c.low!,
        close: c.close!,
      }));
    seriesRef.current.setData(data);
    chartRef.current?.timeScale().fitContent();
  }, [candles]);

  return (
    <div className="bg-gray-900 rounded-xl p-4">
      <h3 className="text-gray-400 text-xs uppercase tracking-widest mb-3">{symbol} — Daily</h3>
      <div ref={chartContainerRef} className="w-full" />
    </div>
  );
}
