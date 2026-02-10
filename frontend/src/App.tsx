import { useState, useEffect, useCallback } from "react";
import { Brain, BookOpen, BarChart3 } from "lucide-react";
import { getDocuments, DocumentInfo, QueryResponse } from "@/lib/api";
import UploadPanel from "@/components/UploadPanel";
import QueryPanel from "@/components/QueryPanel";
import AnswerPanel from "@/components/AnswerPanel";
import ReasoningPanel from "@/components/ReasoningPanel";
import StatsPanel from "@/components/StatsPanel";

type Tab = "query" | "stats";

function App() {
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [selectedDoc, setSelectedDoc] = useState<string | undefined>(undefined);
  const [results, setResults] = useState<QueryResponse[]>([]);
  const [activeTab, setActiveTab] = useState<Tab>("query");

  const loadDocuments = useCallback(async () => {
    try {
      const docs = await getDocuments();
      setDocuments(docs);
    } catch {
      // silent
    }
  }, []);

  useEffect(() => {
    loadDocuments();
  }, [loadDocuments]);

  const handleResult = (result: QueryResponse) => {
    setResults((prev) => [result, ...prev]);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-blue-600 to-purple-600 flex items-center justify-center">
              <Brain className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-gray-900">Knowledge Agent</h1>
              <p className="text-xs text-gray-500">Agentic PDF Q&A with reasoning trace</p>
            </div>
          </div>
          <div className="flex items-center gap-1 bg-gray-100 rounded-lg p-1">
            <button
              onClick={() => setActiveTab("query")}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                activeTab === "query" ? "bg-white text-gray-900 shadow-sm" : "text-gray-500 hover:text-gray-700"
              }`}
            >
              <BookOpen className="w-4 h-4" /> Query
            </button>
            <button
              onClick={() => setActiveTab("stats")}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
                activeTab === "stats" ? "bg-white text-gray-900 shadow-sm" : "text-gray-500 hover:text-gray-700"
              }`}
            >
              <BarChart3 className="w-4 h-4" /> Stats
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 py-6">
        <div className="flex gap-6">
          <aside className="w-72 flex-shrink-0">
            <div className="bg-white rounded-xl border border-gray-200 p-4 sticky top-20">
              <h2 className="text-sm font-semibold text-gray-700 mb-3">Documents</h2>
              <UploadPanel
                documents={documents}
                onDocumentsChange={loadDocuments}
                selectedDoc={selectedDoc}
                onSelectDoc={setSelectedDoc}
              />
            </div>
          </aside>

          <div className="flex-1 min-w-0">
            {activeTab === "query" ? (
              <div className="flex flex-col gap-4">
                <QueryPanel selectedDoc={selectedDoc} onResult={handleResult} />

                {results.length === 0 && (
                  <div className="text-center py-16">
                    <Brain className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                    <h3 className="text-lg font-medium text-gray-500">Ask a question</h3>
                    <p className="text-sm text-gray-400 mt-1">
                      Upload a PDF and ask questions about its content.
                      <br />
                      The agent will show its reasoning process step by step.
                    </p>
                  </div>
                )}

                {results.map((result, i) => (
                  <div key={`${result.query_id}-${i}`} className="flex flex-col gap-3">
                    <AnswerPanel result={result} />
                    <ReasoningPanel steps={result.reasoning_steps} />
                  </div>
                ))}
              </div>
            ) : (
              <StatsPanel />
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

export default App
