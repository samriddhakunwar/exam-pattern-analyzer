"""PDF -> raw text, saved per file so papers are never re-read (or re-OCRed)."""
import sys
from pathlib import Path

import pdfplumber

from src import config

MIN_PAGE_CHARS = 30  # fewer characters than this means the page is probably a scan


def ocr_page(page: pdfplumber.page.Page) -> str:
    """OCR one page. Optional extra: needs `pytesseract` and the Tesseract program."""
    try:
        import pytesseract

        return pytesseract.image_to_string(page.to_image(resolution=300).original)
    except (ImportError, OSError) as err:  # TesseractNotFoundError is an OSError
        print(f"WARNING: page {page.page_number} looks scanned but OCR is unavailable: {err}",
              file=sys.stderr)
        return ""


def list_pdfs(folder: Path) -> list[Path]:
    """PDFs to extract. Sealed holdout papers (HOLDOUT in the name) are never opened here."""
    pdfs = sorted(folder.glob("*.pdf"))
    for path in pdfs:
        if "holdout" in path.name.lower():
            print(f"{path.name}: sealed holdout, skipped")
    return [path for path in pdfs if "holdout" not in path.name.lower()]


def run(subject: str) -> None:
    """Extract every PDF of a subject to data/processed/<subject>/raw_text/<name>.txt."""
    pdfs = list_pdfs(config.raw_dir(subject))
    if not pdfs:
        raise FileNotFoundError(f"No PDF files in {config.raw_dir(subject)}")
    out_dir = config.processed_dir(subject) / "raw_text"
    out_dir.mkdir(parents=True, exist_ok=True)
    for path in pdfs:
        out = out_dir / f"{path.stem}.txt"
        if out.exists() and out.stat().st_mtime >= path.stat().st_mtime:
            print(f"{path.name}: already extracted")
            continue
        pages, complete = [], True
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                text = page.extract_text() or ""
                if len(text.strip()) < MIN_PAGE_CHARS:
                    text = ocr_page(page) or text
                    complete = complete and len(text.strip()) >= MIN_PAGE_CHARS
                pages.append(text)
        out.write_text("\n\f\n".join(pages), encoding="utf-8")
        note = "" if complete else " (some pages have almost no text)"
        print(f"{path.name}: {len(pages)} pages -> {out.name}{note}")
