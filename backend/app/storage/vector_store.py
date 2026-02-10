import chromadb
from sentence_transformers import SentenceTransformer
from app.ingestion.chunker import Chunk

_client = chromadb.Client()
_collection = _client.get_or_create_collection(
    name="knowledge_chunks",
    metadata={"hnsw:space": "cosine"},
)
_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def add_chunks(chunks: list[Chunk]) -> int:
    if not chunks:
        return 0

    model = _get_model()
    texts = [c.text for c in chunks]
    embeddings = model.encode(texts).tolist()

    ids = [f"{c.doc_id}_{c.chunk_index}" for c in chunks]
    metadatas = [
        {
            "page_number": c.page_number,
            "chunk_type": c.chunk_type,
            "doc_id": c.doc_id,
            "filename": c.filename,
            "chunk_index": c.chunk_index,
        }
        for c in chunks
    ]

    _collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )
    return len(chunks)


def search(query: str, top_k: int = 5, doc_id: str | None = None) -> list[dict]:
    model = _get_model()
    query_embedding = model.encode([query]).tolist()

    where_filter = None
    if doc_id:
        where_filter = {"doc_id": doc_id}

    results = _collection.query(
        query_embeddings=query_embedding,
        n_results=top_k,
        where=where_filter,
        include=["documents", "metadatas", "distances"],
    )

    hits = []
    if results and results["documents"]:
        for i, doc in enumerate(results["documents"][0]):
            meta = results["metadatas"][0][i] if results["metadatas"] else {}
            distance = results["distances"][0][i] if results["distances"] else 1.0
            relevance = max(0.0, 1.0 - distance)
            hits.append({
                "text": doc,
                "page": meta.get("page_number", 0),
                "chunk_type": meta.get("chunk_type", "text"),
                "relevance_score": round(relevance, 4),
                "doc_id": meta.get("doc_id", ""),
                "filename": meta.get("filename", ""),
            })

    return hits


def delete_document(doc_id: str) -> int:
    try:
        existing = _collection.get(where={"doc_id": doc_id})
        if existing and existing["ids"]:
            _collection.delete(ids=existing["ids"])
            return len(existing["ids"])
    except Exception:
        pass
    return 0


def get_collection_count() -> int:
    return _collection.count()
