from fastapi import APIRouter, Request, HTTPException, UploadFile, File, Depends
from sqlalchemy.orm import Session
from database.session import get_session
import services.admin_service as admin_service
from database.repositories.chunk_repository import list_chunks_by_doc_id

router = APIRouter(prefix="/api/admin", tags=["admin"])


def require_admin(request: Request):
    if not request.state.user:
        raise HTTPException(401, "Not authenticated")
    
    roles = request.state.user.get("roles", [])
    if "admin" not in roles:
        raise HTTPException(403, "Admin role required")
    
    return True


@router.get("/stats")
async def get_admin_stats(request: Request, db: Session = Depends(get_session)):
    require_admin(request)
    return admin_service.get_admin_stats(db)


@router.get("/files")
async def get_files(request: Request, db: Session = Depends(get_session)):
    require_admin(request)
    return admin_service.get_all_documents(db)


@router.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...), db: Session = Depends(get_session)):
    require_admin(request)
    
    if not file.filename or file.filename.strip() == "":
        raise HTTPException(status_code=400, detail="Filename is required")

    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    if file.content_type not in ["application/pdf", "application/x-pdf"]:
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF files are allowed")

    file_content = await file.read()
    file_size = len(file_content)
 
    if file_size == 0:
        raise HTTPException(status_code=400, detail="File is empty")
    
    await file.seek(0)
    
    result = await admin_service.upload_file(file, db)
    
    return {
        "success": result["success"],
        "filename": result["filename"],
        "chunks_count": result["chunks_count"]
    }


@router.delete("/files/{file_id}")
async def delete_file(request: Request, file_id: int, db: Session = Depends(get_session)):
    require_admin(request)
    return admin_service.delete_document(db, file_id)


@router.get("/files/{file_id}/chunks")
async def get_file_chunks(request: Request, file_id: int, db: Session = Depends(get_session)):
    """Get all chunks for a specific document"""
    require_admin(request)
    
    chunks = list_chunks_by_doc_id(db, doc_id=file_id)
    
    return {
        "document_id": file_id,
        "chunks_count": len(chunks),
        "chunks": [
            {
                "id": chunk.id,
                "text": chunk.text,
                "has_embedding": chunk.embedding is not None
            }
            for chunk in chunks
        ]
    }
