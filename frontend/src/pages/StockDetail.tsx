import { useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft } from "lucide-react";
import { Link } from "react-router-dom";
import { getQuote } from "@/api/stocks";
import { getPredictions } from "@/api/predictions";
import { getSentiment } from "@/api/news";
import { useStockPrice } from "@/hooks/useStockPrice";
import PriceChart from "@/components/charts/PriceChart";
import PredictionCard from "@/components/predictions/PredictionCard";
import NewsFeed from "@/components/news/NewsFeed";

export default function StockDetail() {
  const { symbol } = useParams<{ symbol: string }>();
  const sym = symbol?.toUpperCase() ?? "";

  const { price: livePrice } = useStockPrice(sym);

  const { data: quote } = useQuery({
    queryKey: ["quote", sym],
    queryFn: () => getQuote(sym),
    refetchInterval: 15_000,
  });

  const { data: predictions } = useQuery({
    queryKey: ["predictions", sym],
    queryFn: () => getPredictions(sym, "1d"),
  });

  const { data: sentiment } = useQuery({
    queryKey: ["sentiment", sym],
    queryFn: () => getSentiment(sym, 24),
  });

  const displayPrice = livePrice ?? quote?.price ?? null;
  const isPositive = (quote?.change ?? 0) >= 0;

  return (
    <div className="min-h-screen bg-gray-950 text-white">
      <header className="flex items-center gap-4 px-6 py-3 bg-gray-900 border-b border-gray-800">
        <Link to="/" className="text-gray-400 hover:text-white transition">
          <ArrowLeft size={18} />
        </Link>
        <div className="flex items-baseline gap-3">
          <span className="text-xl font-bold">{sym}</span>
          {displayPrice !== null && (
            <span className="text-2xl font-semibold">${displayPrice.toFixed(2)}</span>
          )}
          {quote && (
            <span className={`text-sm font-medium ${isPositive ? "text-green-400" : "text-red-400"}`}>
              {isPositive ? "+" : ""}{quote.change.toFixed(2)} ({quote.change_pct.toFixed(2)}%)
            </span>
          )}
        </div>
      </header>

      <div className="p-6 grid grid-cols-1 xl:grid-cols-3 gap-6">
        {/* Chart — takes 2/3 width on large screens */}
        <div className="xl:col-span-2 space-y-6">
          <PriceChart symbol={sym} />
          {predictions && predictions.length > 0 && (
            <PredictionCard prediction={predictions[0]} />
          )}
        </div>

        {/* Sidebar: sentiment + news */}
        <div className="space-y-4">
          {sentiment && (
            <div className="bg-gray-900 rounded-xl p-4">
              <h3 className="text-gray-400 text-xs uppercase tracking-widest mb-3">
                24h Sentiment
              </h3>
              <div className="flex gap-3 text-sm">
                <span className="text-green-400">{sentiment.positive_count} positive</span>
                <span className="text-red-400">{sentiment.negative_count} negative</span>
                <span className="text-gray-400">{sentiment.neutral_count} neutral</span>
              </div>
              {sentiment.sentiment_avg !== null && (
                <div className="mt-2 text-gray-300 text-sm">
                  Avg score: <span className="font-medium">{sentiment.sentiment_avg.toFixed(3)}</span>
                </div>
              )}
            </div>
          )}
          <NewsFeed symbol={sym} />
        </div>
      </div>
    </div>
  );
}
