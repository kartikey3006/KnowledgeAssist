import { ReasoningStep } from "@/lib/api";
import { Brain, Search, RefreshCw, Zap, CheckCircle2, AlertTriangle, Database, BookOpen } from "lucide-react";

interface Props {
  steps: ReasoningStep[];
}

const STEP_ICONS: Record<string, typeof Brain> = {
  "Query Analysis": Brain,
  "Query Rephrasing": RefreshCw,
  "Cache Hit": Zap,
  "Cache Miss": Database,
  "Vector Search": Search,
  "Result Ranking": BookOpen,
  "Low Confidence Warning": AlertTriangle,
  "Extractive Answer Generation": Brain,
  "LLM Answer Generation": Brain,
  "LLM Error - Fallback to Extractive": AlertTriangle,
  "Learning": Database,
  "Complete": CheckCircle2,
};

const STEP_COLORS: Record<string, string> = {
  "Query Analysis": "text-purple-600 bg-purple-50 border-purple-200",
  "Query Rephrasing": "text-orange-600 bg-orange-50 border-orange-200",
  "Cache Hit": "text-green-600 bg-green-50 border-green-200",
  "Cache Miss": "text-gray-600 bg-gray-50 border-gray-200",
  "Vector Search": "text-blue-600 bg-blue-50 border-blue-200",
  "Result Ranking": "text-indigo-600 bg-indigo-50 border-indigo-200",
  "Low Confidence Warning": "text-amber-600 bg-amber-50 border-amber-200",
  "Extractive Answer Generation": "text-teal-600 bg-teal-50 border-teal-200",
  "LLM Answer Generation": "text-teal-600 bg-teal-50 border-teal-200",
  "Learning": "text-violet-600 bg-violet-50 border-violet-200",
  "Complete": "text-green-600 bg-green-50 border-green-200",
};

export default function ReasoningPanel({ steps }: Props) {
  if (steps.length === 0) return null;

  return (
    <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
      <div className="px-4 py-3 bg-gray-50 border-b border-gray-200 flex items-center gap-2">
        <Brain className="w-4 h-4 text-purple-600" />
        <h3 className="text-sm font-semibold text-gray-700">Agent Reasoning Trace</h3>
        <span className="text-xs text-gray-500 ml-auto">{steps.length} steps</span>
      </div>
      <div className="p-4">
        <div className="relative">
          <div className="absolute left-4 top-0 bottom-0 w-px bg-gray-200" />
          <div className="flex flex-col gap-3">
            {steps.map((step, i) => {
              const Icon = STEP_ICONS[step.step] || Brain;
              const colors = STEP_COLORS[step.step] || "text-gray-600 bg-gray-50 border-gray-200";
              return (
                <div key={i} className="flex gap-3 relative">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 border z-10 ${colors}`}>
                    <Icon className="w-4 h-4" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-medium text-gray-800">{step.step}</span>
                      {step.duration_ms > 0 && (
                        <span className="text-xs text-gray-400">{step.duration_ms.toFixed(0)}ms</span>
                      )}
                    </div>
                    <p className="text-xs text-gray-600 mt-0.5 leading-relaxed">{step.detail}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}
