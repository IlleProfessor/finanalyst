import { create } from "zustand";
import type { Watchlist } from "@/types";

interface WatchlistState {
  watchlists: Watchlist[];
  activeWatchlistId: string | null;
  setWatchlists: (wls: Watchlist[]) => void;
  setActive: (id: string) => void;
}

export const useWatchlistStore = create<WatchlistState>()((set) => ({
  watchlists: [],
  activeWatchlistId: null,
  setWatchlists: (watchlists) =>
    set((s) => ({
      watchlists,
      activeWatchlistId: s.activeWatchlistId ?? watchlists[0]?.id ?? null,
    })),
  setActive: (activeWatchlistId) => set({ activeWatchlistId }),
}));
