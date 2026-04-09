import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Plus, Trash2 } from "lucide-react";
import { getWatchlists, createWatchlist, addSymbol, removeSymbol } from "@/api/watchlists";
import { useWatchlistStore } from "@/stores/watchlistStore";

export default function WatchlistPanel() {
  const navigate = useNavigate();
  const qc = useQueryClient();
  const { activeWatchlistId, setActive } = useWatchlistStore();

  const { data: watchlists = [] } = useQuery({ queryKey: ["watchlists"], queryFn: getWatchlists });
  const active = watchlists.find((w) => w.id === activeWatchlistId);

  const [newListName, setNewListName] = useState("");
  const [newSymbol, setNewSymbol] = useState("");

  const createMut = useMutation({
    mutationFn: createWatchlist,
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["watchlists"] }); setNewListName(""); },
  });

  const addMut = useMutation({
    mutationFn: ({ wlId, symbol }: { wlId: string; symbol: string }) => addSymbol(wlId, symbol),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["watchlists"] }); setNewSymbol(""); },
  });

  const removeMut = useMutation({
    mutationFn: ({ wlId, symbol }: { wlId: string; symbol: string }) => removeSymbol(wlId, symbol),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["watchlists"] }),
  });

  return (
    <div className="space-y-4">
      <h2 className="text-gray-400 text-xs font-medium uppercase tracking-widest">Watchlists</h2>

      {/* List tabs */}
      <div className="space-y-1">
        {watchlists.map((wl) => (
          <button
            key={wl.id}
            onClick={() => setActive(wl.id)}
            className={`w-full text-left px-3 py-2 rounded-lg text-sm transition ${
              wl.id === activeWatchlistId
                ? "bg-gray-700 text-white"
                : "text-gray-400 hover:bg-gray-800 hover:text-white"
            }`}
          >
            {wl.name}
          </button>
        ))}
      </div>

      {/* Create new watchlist */}
      <form
        onSubmit={(e) => { e.preventDefault(); if (newListName) createMut.mutate(newListName); }}
        className="flex gap-2"
      >
        <input
          className="flex-1 bg-gray-800 rounded-lg px-3 py-1.5 text-sm text-white placeholder-gray-600 focus:outline-none focus:ring-1 focus:ring-brand-500"
          placeholder="New list..."
          value={newListName}
          onChange={(e) => setNewListName(e.target.value)}
        />
        <button type="submit" className="text-brand-500 hover:text-brand-600">
          <Plus size={18} />
        </button>
      </form>

      {/* Active watchlist symbols */}
      {active && (
        <div className="mt-2 space-y-1">
          <p className="text-gray-500 text-xs uppercase tracking-widest mb-1">{active.name}</p>
          {active.symbols.map(({ symbol }) => (
            <div
              key={symbol}
              className="flex items-center justify-between px-3 py-1.5 rounded-lg hover:bg-gray-800 group"
            >
              <button
                className="text-sm text-gray-200 hover:text-white font-medium"
                onClick={() => navigate(`/stock/${symbol}`)}
              >
                {symbol}
              </button>
              <button
                className="text-gray-600 hover:text-red-400 opacity-0 group-hover:opacity-100 transition"
                onClick={() => removeMut.mutate({ wlId: active.id, symbol })}
              >
                <Trash2 size={14} />
              </button>
            </div>
          ))}

          {/* Add symbol */}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (newSymbol && active) addMut.mutate({ wlId: active.id, symbol: newSymbol.toUpperCase() });
            }}
            className="flex gap-2 mt-2"
          >
            <input
              className="flex-1 bg-gray-800 rounded-lg px-3 py-1.5 text-sm text-white placeholder-gray-600 uppercase focus:outline-none focus:ring-1 focus:ring-brand-500"
              placeholder="Add symbol..."
              value={newSymbol}
              onChange={(e) => setNewSymbol(e.target.value)}
            />
            <button type="submit" className="text-brand-500 hover:text-brand-600">
              <Plus size={18} />
            </button>
          </form>
        </div>
      )}
    </div>
  );
}
