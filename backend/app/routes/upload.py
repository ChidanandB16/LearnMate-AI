import hashlib
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.core.config import SERVERLESS, settings
from app.services.pdf_service import extract_pdf_pages
from app.services.rag_service import index_document

router = APIRouter(tags=["documents"])

MAX_UPLOAD_MB = 4 if SERVERLESS else 15
MAX_UPLOAD_BYTES = MAX_UPLOAD_MB * 1024 * 1024

@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Please upload a PDF file.")

    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"PDF must be {MAX_UPLOAD_MB} MB or smaller.")
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty.")

    try:
        pages, page_count = extract_pdf_pages(data)
        if not pages:
            raise HTTPException(
                status_code=422,
                detail="No selectable text found. Scanned PDFs need OCR, which this MVP does not yet support."
            )
        result = index_document(file.filename, pages)
        if not SERVERLESS:
            stored_name = f"{hashlib.sha256(data).hexdigest()[:12]}-{Path(file.filename).name}"
            (Path(settings.upload_dir) / stored_name).write_bytes(data)
        return {
            "document_id": result["document_id"],
            "filename": file.filename,
            "pages": page_count,
            "index_token": result["index_token"],
            "chunks_indexed": result["chunks_indexed"],
            "message": "PDF uploaded and indexed successfully."
        }
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=500, detail="Could not process PDF.")
