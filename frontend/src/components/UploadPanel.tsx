import { useState, useCallback } from "react";
import { Upload, FileText, Trash2, Loader2 } from "lucide-react";
import { uploadPDF, deleteDocument, DocumentInfo } from "@/lib/api";

interface Props {
  documents: DocumentInfo[];
  onDocumentsChange: () => void;
  selectedDoc: string | undefined;
  onSelectDoc: (id: string | undefined) => void;
}

export default function UploadPanel({ documents, onDocumentsChange, selectedDoc, onSelectDoc }: Props) {
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);
  const [error, setError] = useState("");

  const handleUpload = useCallback(async (file: File) => {
    setUploading(true);
    setError("");
    try {
      await uploadPDF(file);
      onDocumentsChange();
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  }, [onDocumentsChange]);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    if (file?.name.toLowerCase().endsWith(".pdf")) {
      handleUpload(file);
    } else {
      setError("Only PDF files are supported");
    }
  }, [handleUpload]);

  const handleFileInput = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) handleUpload(file);
    e.target.value = "";
  }, [handleUpload]);

  const handleDelete = useCallback(async (docId: string) => {
    await deleteDocument(docId);
    if (selectedDoc === docId) onSelectDoc(undefined);
    onDocumentsChange();
  }, [selectedDoc, onSelectDoc, onDocumentsChange]);

  return (
    <div className="flex flex-col gap-4">
      <div
        onDragOver={(e) => { e.preventDefault(); setDragOver(true); }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        className={`border-2 border-dashed rounded-xl p-6 text-center transition-all cursor-pointer ${
          dragOver ? "border-blue-500 bg-blue-50" : "border-gray-300 hover:border-blue-400 hover:bg-gray-50"
        }`}
        onClick={() => document.getElementById("pdf-input")?.click()}
      >
        <input id="pdf-input" type="file" accept=".pdf" className="hidden" onChange={handleFileInput} />
        {uploading ? (
          <div className="flex flex-col items-center gap-2">
            <Loader2 className="w-8 h-8 text-blue-500 animate-spin" />
            <p className="text-sm text-gray-600">Processing PDF...</p>
          </div>
        ) : (
          <div className="flex flex-col items-center gap-2">
            <Upload className="w-8 h-8 text-gray-400" />
            <p className="text-sm text-gray-600">Drop a PDF here or click to upload</p>
          </div>
        )}
      </div>

      {error && (
        <div className="bg-red-50 text-red-700 text-sm px-3 py-2 rounded-lg">{error}</div>
      )}

      <div className="flex flex-col gap-2">
        <button
          onClick={() => onSelectDoc(undefined)}
          className={`text-left text-sm px-3 py-2 rounded-lg transition-colors ${
            !selectedDoc ? "bg-blue-100 text-blue-800 font-medium" : "hover:bg-gray-100 text-gray-600"
          }`}
        >
          All Documents
        </button>
        {documents.map((doc) => (
          <div
            key={doc.doc_id}
            className={`flex items-center justify-between px-3 py-2 rounded-lg text-sm transition-colors cursor-pointer group ${
              selectedDoc === doc.doc_id ? "bg-blue-100 text-blue-800" : "hover:bg-gray-100"
            }`}
            onClick={() => onSelectDoc(doc.doc_id)}
          >
            <div className="flex items-center gap-2 min-w-0">
              <FileText className="w-4 h-4 flex-shrink-0 text-gray-500" />
              <div className="min-w-0">
                <p className="truncate font-medium">{doc.filename}</p>
                <p className="text-xs text-gray-500">
                  {doc.num_pages} pages, {doc.num_chunks} chunks
                  {doc.num_tables > 0 && `, ${doc.num_tables} tables`}
                </p>
              </div>
            </div>
            <button
              onClick={(e) => { e.stopPropagation(); handleDelete(doc.doc_id); }}
              className="opacity-0 group-hover:opacity-100 p-1 hover:bg-red-100 rounded transition-all"
            >
              <Trash2 className="w-3.5 h-3.5 text-red-500" />
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
