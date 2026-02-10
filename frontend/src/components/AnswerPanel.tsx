import { useState } from "react";
import { ThumbsUp, ThumbsDown, Copy, Check, RefreshCw, Zap, FileText, ChevronDown, ChevronUp } from "lucide-react";
import { QueryResponse, submitFeedback } from "@/lib/api";

interface Props {
  result: QueryResponse;
}

export default function AnswerPanel({ result }: Props) {
  const [feedbackGiven, setFeedbackGiven] = useState<"up" | "down" | null>(null);
  const [copied, setCopied] = useState(false);
  const [showSources, setShowSources] = useState(false);

  const handleFeedback = async (type: "up" | "down") => {
    const score = type === "up" ? 1.0 : 0.0;
    try {
      await submitFeedback(result.query_id, score);
      setFeedbackGiven(type);
    } catch {
      // silent fail
    }
  };

  const handleCopy = () => {
    navigator.clipboard.writeText(result.answer);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const confidenceColor =
    result.confidence >= 0.7 ? "text-green-600 bg-green-50" :
    result.confidence >= 0.4 ? "text-amber-600 bg-amber-50" :
    "text-red-600 bg-red-50";

  const confidenceBarColor =
    result.confidence >= 0.7 ? "bg-green-500" :
    result.confidence >= 0.4 ? "bg-amber-500" :
    "bg-red-500";

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 bg-gray-50 border-b border-gray-200">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <span className="text-sm text-gray-500">Query:</span>
            <span className="text-sm font-medium text-gray-800">{result.original_query}</span>
          </div>
          <div className="flex items-center gap-2">
            {result.from_cache && (
              <span className="flex items-center gap-1 text-xs bg-green-100 text-green-700 px-2 py-0.5 rounded-full">
                <Zap className="w-3 h-3" /> Cached
              </span>
            )}
            {result.rephrased_query && (
              <span className="flex items-center gap-1 text-xs bg-orange-100 text-orange-700 px-2 py-0.5 rounded-full">
                <RefreshCw className="w-3 h-3" /> Rephrased
              </span>
            )}
          </div>
        </div>
        {result.rephrased_query && (
          <div className="mt-1.5 flex items-center gap-2">
            <RefreshCw className="w-3 h-3 text-orange-500" />
            <span className="text-xs text-orange-600">Rephrased to: "{result.rephrased_query}"</span>
          </div>
        )}
      </div>

      <div className="p-4">
        <div className="flex items-center gap-3 mb-3">
          <span className="text-xs font-medium text-gray-500 uppercase tracking-wide">Confidence</span>
          <div className="flex-1 h-2 bg-gray-100 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all ${confidenceBarColor}`}
              style={{ width: `${result.confidence * 100}%` }}
            />
          </div>
          <span className={`text-xs font-bold px-2 py-0.5 rounded-full ${confidenceColor}`}>
            {(result.confidence * 100).toFixed(0)}%
          </span>
        </div>

        <div className="prose prose-sm max-w-none text-gray-700 leading-relaxed whitespace-pre-wrap">
          {result.answer}
        </div>

        <div className="flex items-center gap-2 mt-4 pt-3 border-t border-gray-100">
          <button
            onClick={handleCopy}
            className="flex items-center gap-1 text-xs text-gray-500 hover:text-gray-700 px-2 py-1 rounded hover:bg-gray-100 transition-colors"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-green-500" /> : <Copy className="w-3.5 h-3.5" />}
            {copied ? "Copied" : "Copy"}
          </button>
          <div className="flex-1" />
          <span className="text-xs text-gray-400 mr-2">Was this helpful?</span>
          <button
            onClick={() => handleFeedback("up")}
            disabled={feedbackGiven !== null}
            className={`p-1.5 rounded transition-colors ${
              feedbackGiven === "up" ? "bg-green-100 text-green-600" : "hover:bg-gray-100 text-gray-400"
            }`}
          >
            <ThumbsUp className="w-4 h-4" />
          </button>
          <button
            onClick={() => handleFeedback("down")}
            disabled={feedbackGiven !== null}
            className={`p-1.5 rounded transition-colors ${
              feedbackGiven === "down" ? "bg-red-100 text-red-600" : "hover:bg-gray-100 text-gray-400"
            }`}
          >
            <ThumbsDown className="w-4 h-4" />
          </button>
        </div>
      </div>

      {result.sources.length > 0 && (
        <div className="border-t border-gray-200">
          <button
            onClick={() => setShowSources(!showSources)}
            className="w-full px-4 py-2.5 flex items-center justify-between text-sm text-gray-600 hover:bg-gray-50 transition-colors"
          >
            <span className="flex items-center gap-2">
              <FileText className="w-4 h-4" />
              {result.sources.length} Sources
            </span>
            {showSources ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
          </button>
          {showSources && (
            <div className="px-4 pb-4 flex flex-col gap-2">
              {result.sources.map((src, i) => (
                <div key={i} className="bg-gray-50 rounded-lg p-3 text-xs">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-medium text-gray-700">{src.filename}</span>
                    <span className="text-gray-400">Page {src.page}</span>
                    <span className={`px-1.5 py-0.5 rounded text-xs ${
                      src.chunk_type === "table" ? "bg-blue-100 text-blue-700" : "bg-gray-200 text-gray-600"
                    }`}>{src.chunk_type}</span>
                    <span className="ml-auto text-gray-500">
                      Relevance: {(src.relevance_score * 100).toFixed(0)}%
                    </span>
                  </div>
                  <p className="text-gray-600 line-clamp-3">{src.text}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
