from fastapi import APIRouter, Request, HTTPException, UploadFile, File, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from database.session import get_session, _create_session
import services.admin_service as admin_service
from database.repositories.chunk_repository import list_chunks_by_doc_id
from services.job_manager import job_manager, JobStatus
import io
import asyncio
from concurrent.futures import ThreadPoolExecutor

router = APIRouter(prefix="/api/admin", tags=["admin"])

# Thread pool for CPU-bound background tasks
executor = ThreadPoolExecutor(max_workers=3)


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
async def upload_file(
    request: Request, 
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """Async upload - returns job_id immediately"""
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
    
    # Create job
    job_id = job_manager.create_job(file.filename)
    
    # Start background processing
    background_tasks.add_task(
        process_upload_task,
        file_content,
        file.filename,
        job_id
    )
    
    return {
        "job_id": job_id,
        "filename": file.filename,
        "status": "accepted"
    }


@router.get("/upload/status/{job_id}")
async def get_upload_status(request: Request, job_id: str):
    """Get upload job status"""
    require_admin(request)
    
    job = job_manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return job.to_dict()


async def process_upload_task(file_content: bytes, filename: str, job_id: str):
    """Background task for file processing - runs in separate thread"""
    loop = asyncio.get_event_loop()
    
    def sync_process():
        db = _create_session()
        try:
            job_manager.update_status(job_id, JobStatus.PROCESSING, progress=10)
            
            # Create mock UploadFile
            class MockUploadFile:
                def __init__(self, content, fname):
                    self.file = io.BytesIO(content)
                    self.filename = fname
            
            mock_file = MockUploadFile(file_content, filename)
            
            # Process file synchronously in thread
            # Convert async function to sync by creating new event loop
            import asyncio as inner_asyncio
            result = inner_asyncio.run(admin_service.upload_file(mock_file, db))
            
            job_manager.complete_job(job_id, result)
            
        except Exception as e:
            job_manager.update_status(job_id, JobStatus.FAILED, error=str(e))
        finally:
            db.close()
    
    # Run in thread pool to avoid blocking event loop
    await loop.run_in_executor(executor, sync_process)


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
