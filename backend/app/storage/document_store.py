import time
from app.models.schemas import DocumentInfo, DocumentStatus

_documents: dict[str, DocumentInfo] = {}


def add_document(doc_id: str, filename: str, status: DocumentStatus = DocumentStatus.PROCESSING) -> DocumentInfo:
    doc = DocumentInfo(
        doc_id=doc_id,
        filename=filename,
        status=status,
        created_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    )
    _documents[doc_id] = doc
    return doc


def update_document(doc_id: str, **kwargs) -> DocumentInfo | None:
    if doc_id not in _documents:
        return None
    doc = _documents[doc_id]
    for key, value in kwargs.items():
        if hasattr(doc, key):
            setattr(doc, key, value)
    return doc


def get_document(doc_id: str) -> DocumentInfo | None:
    return _documents.get(doc_id)


def get_all_documents() -> list[DocumentInfo]:
    return sorted(_documents.values(), key=lambda d: d.created_at, reverse=True)


def delete_document(doc_id: str) -> bool:
    if doc_id in _documents:
        del _documents[doc_id]
        return True
    return False
