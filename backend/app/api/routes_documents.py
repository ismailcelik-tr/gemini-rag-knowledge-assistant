from __future__ import annotations

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.models.document import DocumentUploadResponse
from app.services.document_ingestion import DocumentIngestionService, DocumentIngestionError
from app.utils.file_utils import (
    allowed_document_types,
    is_supported_document,
    sanitize_filename,
)

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def upload_document(file: UploadFile = File(...)) -> DocumentUploadResponse:
    filename = sanitize_filename(file.filename)

    if not is_supported_document(filename):
        allowed = ", ".join(allowed_document_types())
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed extensions: {allowed}",
        )

    file_content = await file.read()
    ingestion_service = DocumentIngestionService()

    try:
        return ingestion_service.ingest(filename=filename, file_content=file_content)
    except DocumentIngestionError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
