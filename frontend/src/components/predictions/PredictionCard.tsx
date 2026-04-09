import { TrendingUp, TrendingDown, Minus } from "lucide-react";
import type { Prediction } from "@/types";

const DIRECTION_CONFIG = {
  up: { icon: TrendingUp, color: "text-green-400", bg: "bg-green-900/30", label: "Bullish" },
  down: { icon: TrendingDown, color: "text-red-400", bg: "bg-red-900/30", label: "Bearish" },
  neutral: { icon: Minus, color: "text-gray-400", bg: "bg-gray-800", label: "Neutral" },
};

interface Props {
  prediction: Prediction;
}

export default function PredictionCard({ prediction }: Props) {
  const dir = prediction.predicted_direction ?? "neutral";
  const config = DIRECTION_CONFIG[dir as keyof typeof DIRECTION_CONFIG] ?? DIRECTION_CONFIG.neutral;
  const Icon = config.icon;

  return (
    <div className="bg-gray-900 rounded-xl p-4">
      <h3 className="text-gray-400 text-xs uppercase tracking-widest mb-3">
        ML Prediction — {prediction.horizon} horizon
      </h3>
      <div className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg ${config.bg}`}>
        <Icon size={20} className={config.color} />
        <span className={`font-semibold ${config.color}`}>{config.label}</span>
      </div>

      <div className="mt-3 grid grid-cols-2 gap-3 text-sm">
        {prediction.predicted_price !== null && (
          <div>
            <p className="text-gray-500 text-xs">Price target</p>
            <p className="text-white font-medium">${prediction.predicted_price?.toFixed(2)}</p>
          </div>
        )}
        {prediction.confidence !== null && (
          <div>
            <p className="text-gray-500 text-xs">Confidence</p>
            <p className="text-white font-medium">{((prediction.confidence ?? 0) * 100).toFixed(1)}%</p>
          </div>
        )}
      </div>

      <p className="text-gray-600 text-xs mt-3">
        Model: {prediction.model_version} · {new Date(prediction.created_at).toLocaleString()}
      </p>
    </div>
  );
}
