from dataclasses import dataclass
from app.ingestion.pdf_parser import ParsedPDF


@dataclass
class Chunk:
    text: str
    page_number: int
    chunk_type: str
    chunk_index: int
    doc_id: str
    filename: str


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 100) -> list[str]:
    if not text.strip():
        return []

    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])
        if chunk.strip():
            chunks.append(chunk)
        start = end - overlap
        if start >= len(words):
            break

    return chunks


def chunk_document(parsed_pdf: ParsedPDF, doc_id: str, chunk_size: int = 500, overlap: int = 100) -> list[Chunk]:
    all_chunks: list[Chunk] = []
    chunk_index = 0

    for page in parsed_pdf.pages:
        text_chunks = chunk_text(page.text, chunk_size, overlap)
        for tc in text_chunks:
            all_chunks.append(Chunk(
                text=tc,
                page_number=page.page_number,
                chunk_type="text",
                chunk_index=chunk_index,
                doc_id=doc_id,
                filename=parsed_pdf.filename,
            ))
            chunk_index += 1

        for table in page.tables:
            table_text = table.to_text()
            if table_text.strip():
                all_chunks.append(Chunk(
                    text=f"[TABLE from page {page.page_number}]\n{table_text}",
                    page_number=page.page_number,
                    chunk_type="table",
                    chunk_index=chunk_index,
                    doc_id=doc_id,
                    filename=parsed_pdf.filename,
                ))
                chunk_index += 1

    return all_chunks
