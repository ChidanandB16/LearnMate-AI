import hashlib
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.core.config import settings
from app.services.pdf_service import extract_pdf_pages
from app.services.rag_service import index_document

router = APIRouter(tags=["documents"])

MAX_UPLOAD_BYTES = 15 * 1024 * 1024

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    data = await file.read()
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="PDF must be 15 MB or smaller.")
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    try:
        # Keep the PDF on disk so it can be re-indexed later; .name drops any path in the filename.
        stored_name = f"{hashlib.sha256(data).hexdigest()[:12]}-{Path(file.filename).name}"
        (Path(settings.upload_dir) / stored_name).write_bytes(data)
        pages, page_count = extract_pdf_pages(data)
        if not pages:
            raise HTTPException(
                status_code=422,
                detail="No selectable text found. Scanned PDFs need OCR, which this MVP does not yet support."
            )
        result = index_document(file.filename, pages)
        return {
            "document_id": result["document_id"],
            "filename": file.filename,
            "pages": page_count,
            "chunks_indexed": result["chunks_indexed"],
            "message": "PDF uploaded and indexed successfully."
        }
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Could not process PDF: {str(exc)}")
