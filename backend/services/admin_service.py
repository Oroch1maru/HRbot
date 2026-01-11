from fastapi import HTTPException, File, UploadFile
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from datetime import datetime
import logging
import re
from pathlib import Path

from services.parser import extract_text_from_file, PDFParserError
from services.chunker import generate_chunk_text
from services.embeddings import generate_embeddings
import database.repositories.document_repository as document_repo
import database.repositories.chunk_repository as chunk_repo
import database.repositories.user_session_repository as user_session_repo

logger = logging.getLogger(__name__)


def get_admin_stats(db: Session) -> Dict[str, int]:
    now = datetime.now()
    start_of_month = datetime(now.year, now.month, 1)
    
    total_documents = len(document_repo.list_docs(session=db, limit=10000))
    active_sessions = user_session_repo.count_active_users(session=db)
    total_users_all_time = user_session_repo.count_total_users(session=db)
    total_users_this_month = user_session_repo.count_users_with_login_since(
        session=db, 
        since=start_of_month
    )
    
    return {
        "total_users": total_users_this_month,
        "total_documents": total_documents,
        "total_queries": 0,  # TODO: Implement query logging table
        "active_sessions": active_sessions,
        "total_users_all_time": total_users_all_time
    }


def get_all_documents(db: Session) -> List[Dict[str, Any]]:
    documents = document_repo.list_docs(session=db)
    
    return [
        {
            "id": doc.id,
            "name": doc.name,
            "file_size": doc.file_size,
            "created_at": doc.created_at.isoformat() if doc.created_at else None,
            "updated_at": doc.updated_at.isoformat() if doc.updated_at else None
        }
        for doc in documents
    ]


def delete_document(db: Session, doc_id: int) -> Dict[str, Any]:
    document = document_repo.get_by_id(session=db, doc_id=doc_id)
    if not document:
        raise HTTPException(status_code=404, detail=f"Document with ID {doc_id} not found")
    
    try:
        chunk_repo.delete_chunks_by_doc_id(session=db, doc_id=doc_id)
        document_repo.delete(session=db, doc=document)
        db.commit()
        
        return {
            "success": True,
            "message": f"File '{document.name}' deleted successfully"
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")


async def upload_file(file: UploadFile, db: Session) -> Dict[str, Any]:
    try:
        filename = Path(file.filename).name
        filename = re.sub(r'[^\w\s.-]', '', filename)
        
        if not filename:
            raise HTTPException(status_code=400, detail="Invalid filename")
        
        logger.info(f"Processing file upload: {filename}")
        
        existing_doc = document_repo.get_by_name(session=db, name=filename)
        document_exists = existing_doc is not None
        
        try:
            logger.info(f"Parsing PDF file: {filename}")
            text = extract_text_from_file(file.file)
            logger.info(f"Extracted {len(text)} characters from {filename}")
        except PDFParserError as e:
            logger.error(f"Failed to parse PDF {filename}: {e}")
            raise HTTPException(status_code=400, detail=f"Failed to parse PDF: {str(e)}")
        
        if not text or not text.strip():
            raise HTTPException(status_code=400, detail="No text could be extracted from the PDF")
        
        logger.info(f"Chunking text from {filename}")
        chunks = generate_chunk_text(text, chunk_size=400, chunk_overlap=120)
        logger.info(f"Generated {len(chunks)} chunks from {filename}")
        
        if not chunks:
            raise HTTPException(status_code=400, detail="No chunks generated from the document")
        
        logger.info(f"Generating embeddings for {len(chunks)} chunks")
        chunks_with_content = [{"content": chunk} for chunk in chunks]
        embeddings = generate_embeddings(chunks_with_content)
        logger.info(f"Generated {len(embeddings)} embeddings")
        
        try:
            if document_exists:
                logger.info(f"Document {filename} already exists, updating...")
                chunk_repo.delete_chunks_by_doc_id(session=db, doc_id=existing_doc.id)
                existing_doc.file_size = len(text)
                existing_doc.updated_at = datetime.now()
                chunks_data = [(chunk, embedding) for chunk, embedding in zip(chunks, embeddings)]
                chunk_repo.bulk_create_chunks(session=db, doc_id=existing_doc.id, chunks=chunks_data)
                document_id = existing_doc.id
            else:
                logger.info(f"Creating new document {filename}")
                document = document_repo.create(session=db, name=filename, file_size=len(text))
                chunks_data = [(chunk, embedding) for chunk, embedding in zip(chunks, embeddings)]
                chunk_repo.bulk_create_chunks(session=db, doc_id=document.id, chunks=chunks_data)
                document_id = document.id
            
            db.commit()
            logger.info(f"Successfully processed file {filename}")
            
            return {
                "success": True,
                "filename": filename,
                "document_id": document_id,
                "chunks_count": len(chunks),
                "text_length": len(text),
                "updated": document_exists
            }
        except Exception as e:
            db.rollback()
            raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error processing file {file.filename}: {e}")
        raise HTTPException(status_code=500, detail=f"Internal error: {str(e)}")