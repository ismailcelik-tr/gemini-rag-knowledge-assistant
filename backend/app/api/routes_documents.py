from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.models.document import DocumentStatus, DocumentUploadResponse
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

    return DocumentUploadResponse(
        document_id=f"doc_{uuid4().hex[:12]}",
        filename=filename,
        chunks_created=0,
        status=DocumentStatus.ACCEPTED,
        message="Document accepted. Text extraction and indexing will be implemented next.",
    )
