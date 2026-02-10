import pdfplumber
import io
from dataclasses import dataclass, field


@dataclass
class ExtractedTable:
    data: list[list[str]]
    page_number: int
    bbox: tuple = ()

    def to_text(self) -> str:
        if not self.data:
            return ""
        header = self.data[0]
        rows = self.data[1:]
        lines = [" | ".join(str(c) if c else "" for c in header)]
        lines.append("-" * len(lines[0]))
        for row in rows:
            lines.append(" | ".join(str(c) if c else "" for c in row))
        return "\n".join(lines)


@dataclass
class ExtractedPage:
    page_number: int
    text: str
    tables: list[ExtractedTable] = field(default_factory=list)


@dataclass
class ParsedPDF:
    filename: str
    pages: list[ExtractedPage] = field(default_factory=list)
    total_tables: int = 0


def parse_pdf(file_bytes: bytes, filename: str) -> ParsedPDF:
    result = ParsedPDF(filename=filename)
    pdf_stream = io.BytesIO(file_bytes)

    with pdfplumber.open(pdf_stream) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text() or ""
            tables_raw = page.extract_tables() or []

            tables = []
            for tbl in tables_raw:
                if tbl and len(tbl) > 0:
                    et = ExtractedTable(data=tbl, page_number=page_num)
                    tables.append(et)
                    result.total_tables += 1

            extracted_page = ExtractedPage(
                page_number=page_num,
                text=text,
                tables=tables,
            )
            result.pages.append(extracted_page)

    return result
