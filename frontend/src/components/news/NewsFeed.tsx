import { useQuery } from "@tanstack/react-query";
import { ExternalLink } from "lucide-react";
import { getNews } from "@/api/news";
import type { Article } from "@/types";

const SENTIMENT_STYLES = {
  positive: "bg-green-900/40 text-green-400",
  negative: "bg-red-900/40 text-red-400",
  neutral: "bg-gray-800 text-gray-400",
};

function SentimentBadge({ label }: { label: Article["sentiment_label"] }) {
  if (!label) return null;
  return (
    <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${SENTIMENT_STYLES[label]}`}>
      {label}
    </span>
  );
}

interface Props {
  symbol?: string;
}

export default function NewsFeed({ symbol }: Props) {
  const { data: articles, isLoading } = useQuery({
    queryKey: ["news", symbol ?? "all"],
    queryFn: () => getNews(symbol, 24),
    refetchInterval: 5 * 60_000,
  });

  if (isLoading) {
    return <div className="text-gray-600 text-sm">Loading news...</div>;
  }

  if (!articles?.length) {
    return <div className="text-gray-600 text-sm">No recent news.</div>;
  }

  return (
    <div className="space-y-3">
      {articles.map((article) => (
        <div key={article.id} className="bg-gray-900 rounded-xl p-4 space-y-1.5">
          <div className="flex items-start justify-between gap-3">
            <a
              href={article.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-sm text-white hover:text-brand-500 font-medium leading-snug flex-1"
            >
              {article.headline}
            </a>
            <a href={article.url} target="_blank" rel="noopener noreferrer" className="text-gray-600 hover:text-gray-400 shrink-0 mt-0.5">
              <ExternalLink size={14} />
            </a>
          </div>
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-gray-500 text-xs">{article.source}</span>
            <span className="text-gray-700 text-xs">·</span>
            <span className="text-gray-500 text-xs">
              {new Date(article.published_at).toLocaleString()}
            </span>
            <SentimentBadge label={article.sentiment_label} />
          </div>
          {article.summary && (
            <p className="text-gray-400 text-xs leading-relaxed line-clamp-2">{article.summary}</p>
          )}
        </div>
      ))}
    </div>
  );
}
