import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { LogOut } from "lucide-react";
import { useAuthStore } from "@/stores/authStore";
import { useWatchlistStore } from "@/stores/watchlistStore";
import { getWatchlists } from "@/api/watchlists";
import WatchlistPanel from "@/components/watchlist/WatchlistPanel";
import NewsFeed from "@/components/news/NewsFeed";

export default function Dashboard() {
  const logout = useAuthStore((s) => s.logout);
  const setWatchlists = useWatchlistStore((s) => s.setWatchlists);

  const { data: watchlists } = useQuery({
    queryKey: ["watchlists"],
    queryFn: getWatchlists,
  });

  useEffect(() => {
    if (watchlists) setWatchlists(watchlists);
  }, [watchlists, setWatchlists]);

  return (
    <div className="min-h-screen bg-gray-950 flex flex-col">
      {/* Top nav */}
      <header className="flex items-center justify-between px-6 py-3 bg-gray-900 border-b border-gray-800">
        <span className="text-white font-bold text-lg tracking-tight">FinAnalyst</span>
        <button
          onClick={logout}
          className="flex items-center gap-1 text-gray-400 hover:text-white text-sm transition"
        >
          <LogOut size={15} />
          Sign out
        </button>
      </header>

      {/* Body */}
      <div className="flex flex-1 overflow-hidden">
        {/* Sidebar: watchlists */}
        <aside className="w-64 bg-gray-900 border-r border-gray-800 overflow-y-auto p-4">
          <WatchlistPanel />
        </aside>

        {/* Main content */}
        <main className="flex-1 overflow-y-auto p-6">
          <h2 className="text-gray-400 text-sm font-medium uppercase tracking-widest mb-4">
            Market News
          </h2>
          <NewsFeed />
        </main>
      </div>
    </div>
  );
}
