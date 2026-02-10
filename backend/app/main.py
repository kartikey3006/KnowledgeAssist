import uuid
import time
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

from app.models.schemas import (
    QueryRequest, QueryResponse, ReasoningStep, FeedbackRequest,
    DocumentInfo, DocumentStatus,
)
from app.ingestion.pdf_parser import parse_pdf
from app.ingestion.chunker import chunk_document
from app.storage import vector_store, question_cache, document_store
from app.agents import rephrasing_agent, retrieval_agent, learning_agent, answer_agent


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield


app = FastAPI(title="Knowledge Agent API", lifespan=lifespan)

# Disable CORS. Do not remove this for full-stack development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)


@app.get("/healthz")
async def healthz():
    return {"status": "ok"}


@app.post("/api/upload", response_model=DocumentInfo)
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    doc_id = str(uuid.uuid4())[:8]
    doc = document_store.add_document(doc_id, file.filename)

    try:
        content = await file.read()
        parsed = parse_pdf(content, file.filename)
        chunks = chunk_document(parsed, doc_id)
        num_added = vector_store.add_chunks(chunks)

        document_store.update_document(
            doc_id,
            status=DocumentStatus.READY,
            num_chunks=num_added,
            num_pages=len(parsed.pages),
            num_tables=parsed.total_tables,
        )

        return document_store.get_document(doc_id)

    except Exception as e:
        document_store.update_document(doc_id, status=DocumentStatus.FAILED)
        raise HTTPException(status_code=500, detail=f"Failed to process PDF: {str(e)}")


@app.post("/api/query", response_model=QueryResponse)
async def query(request: QueryRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    total_start = time.time()
    query_id = str(uuid.uuid4())[:8]
    all_steps: list[ReasoningStep] = []

    cached, cache_steps = learning_agent.check_cache(request.query)
    all_steps.extend(cache_steps)

    if cached:
        return QueryResponse(
            query_id=cached.query_id,
            original_query=request.query,
            rephrased_query=None,
            answer=cached.answer,
            confidence=cached.confidence,
            sources=[],
            reasoning_steps=all_steps,
            from_cache=True,
        )

    rephrased, rephrase_steps = rephrasing_agent.rephrase_query(request.query)
    all_steps.extend(rephrase_steps)

    search_query = rephrased if rephrased != request.query else request.query

    sources, retrieval_steps = retrieval_agent.retrieve(
        search_query, top_k=request.top_k, doc_id=request.doc_id
    )
    all_steps.extend(retrieval_steps)

    answer, confidence, answer_steps = answer_agent.generate_answer(search_query, sources)
    all_steps.extend(answer_steps)

    learn_steps = learning_agent.learn_from_query(request.query, query_id, answer, confidence)
    all_steps.extend(learn_steps)

    total_time = (time.time() - total_start) * 1000
    all_steps.append(ReasoningStep(
        step="Complete",
        detail=f"Total pipeline time: {total_time:.0f}ms",
        duration_ms=round(total_time, 2),
    ))

    return QueryResponse(
        query_id=query_id,
        original_query=request.query,
        rephrased_query=rephrased if rephrased != request.query else None,
        answer=answer,
        confidence=confidence,
        sources=sources,
        reasoning_steps=all_steps,
        from_cache=False,
    )


@app.get("/api/documents")
async def list_documents():
    return document_store.get_all_documents()


@app.delete("/api/documents/{doc_id}")
async def delete_document(doc_id: str):
    doc = document_store.get_document(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    vector_store.delete_document(doc_id)
    document_store.delete_document(doc_id)
    return {"status": "deleted", "doc_id": doc_id}


@app.get("/api/cache")
async def get_cache():
    entries = question_cache.get_all()
    stats = question_cache.get_stats()
    return {"entries": entries, "stats": stats}


@app.post("/api/feedback")
async def submit_feedback(request: FeedbackRequest):
    success = learning_agent.record_feedback(
        request.query_id, request.score, request.comment
    )
    if not success:
        raise HTTPException(status_code=404, detail="Query not found in cache")
    return {"status": "feedback recorded", "query_id": request.query_id}


@app.get("/api/stats")
async def get_stats():
    learning_stats = learning_agent.get_learning_stats()
    return {
        **learning_stats,
        "total_chunks": vector_store.get_collection_count(),
        "total_documents": len(document_store.get_all_documents()),
        "llm_configured": bool(os.getenv("OPENAI_API_KEY")),
    }
