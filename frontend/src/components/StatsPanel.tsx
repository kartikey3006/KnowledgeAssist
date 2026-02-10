import { useEffect, useState } from "react";
import { BarChart3, Database, Brain, MessageSquare, TrendingUp } from "lucide-react";
import { getStats, getCache, Stats, CacheEntry } from "@/lib/api";

export default function StatsPanel() {
  const [stats, setStats] = useState<Stats | null>(null);
  const [cache, setCache] = useState<CacheEntry[]>([]);

  useEffect(() => {
    const load = async () => {
      try {
        const [s, c] = await Promise.all([getStats(), getCache()]);
        setStats(s);
        setCache(c.entries);
      } catch {
        // silent
      }
    };
    load();
    const interval = setInterval(load, 5000);
    return () => clearInterval(interval);
  }, []);

  if (!stats) return null;

  const statCards = [
    { label: "Documents", value: stats.total_documents, icon: Database, color: "text-blue-600 bg-blue-50" },
    { label: "Chunks", value: stats.total_chunks, icon: BarChart3, color: "text-purple-600 bg-purple-50" },
    { label: "Queries", value: stats.total_queries, icon: MessageSquare, color: "text-green-600 bg-green-50" },
    { label: "Cache Hits", value: stats.cache_hits, icon: TrendingUp, color: "text-amber-600 bg-amber-50" },
  ];

  return (
    <div className="flex flex-col gap-4">
      <div className="grid grid-cols-2 gap-3">
        {statCards.map((s) => (
          <div key={s.label} className="bg-white rounded-xl border border-gray-200 p-3 flex items-center gap-3">
            <div className={`w-9 h-9 rounded-lg flex items-center justify-center ${s.color}`}>
              <s.icon className="w-4 h-4" />
            </div>
            <div>
              <p className="text-lg font-bold text-gray-800">{s.value}</p>
              <p className="text-xs text-gray-500">{s.label}</p>
            </div>
          </div>
        ))}
      </div>

      {stats.avg_confidence > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <div className="flex items-center gap-2 mb-3">
            <Brain className="w-4 h-4 text-purple-600" />
            <h3 className="text-sm font-semibold text-gray-700">Agent Performance</h3>
          </div>
          <div className="flex flex-col gap-2">
            <div className="flex justify-between items-center">
              <span className="text-xs text-gray-500">Avg. Confidence</span>
              <span className="text-sm font-medium">{(stats.avg_confidence * 100).toFixed(0)}%</span>
            </div>
            <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
              <div className="h-full bg-blue-500 rounded-full" style={{ width: `${stats.avg_confidence * 100}%` }} />
            </div>
            {stats.avg_feedback > 0 && (
              <>
                <div className="flex justify-between items-center mt-2">
                  <span className="text-xs text-gray-500">Avg. Feedback</span>
                  <span className="text-sm font-medium">{(stats.avg_feedback * 100).toFixed(0)}%</span>
                </div>
                <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
                  <div className="h-full bg-green-500 rounded-full" style={{ width: `${stats.avg_feedback * 100}%` }} />
                </div>
              </>
            )}
          </div>
        </div>
      )}

      {stats.popular_terms.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-2">Popular Search Terms</h3>
          <div className="flex flex-wrap gap-1.5">
            {stats.popular_terms.map(([term, count]) => (
              <span key={term} className="text-xs bg-blue-50 text-blue-700 px-2 py-1 rounded-full">
                {term} ({count})
              </span>
            ))}
          </div>
        </div>
      )}

      {cache.length > 0 && (
        <div className="bg-white rounded-xl border border-gray-200 p-4">
          <h3 className="text-sm font-semibold text-gray-700 mb-3">Question Bank</h3>
          <div className="flex flex-col gap-2 max-h-64 overflow-y-auto">
            {cache.map((entry) => (
              <div key={entry.query_id} className="bg-gray-50 rounded-lg p-2.5 text-xs">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium text-gray-700 truncate">{entry.query}</span>
                  <div className="flex items-center gap-2 flex-shrink-0 ml-2">
                    <span className="text-gray-400">x{entry.hit_count}</span>
                    <span className={`px-1.5 py-0.5 rounded ${
                      entry.confidence >= 0.7 ? "bg-green-100 text-green-700" :
                      entry.confidence >= 0.4 ? "bg-amber-100 text-amber-700" :
                      "bg-red-100 text-red-700"
                    }`}>
                      {(entry.confidence * 100).toFixed(0)}%
                    </span>
                  </div>
                </div>
                <p className="text-gray-500 line-clamp-2">{entry.answer}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="bg-white rounded-xl border border-gray-200 p-3 text-center">
        <span className={`text-xs ${stats.llm_configured ? "text-green-600" : "text-amber-600"}`}>
          {stats.llm_configured ? "LLM Connected (GPT-4o-mini)" : "Extractive Mode (No API key)"}
        </span>
      </div>
    </div>
  );
}
