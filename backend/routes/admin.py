from fastapi import APIRouter, Request, HTTPException, UploadFile, File

router = APIRouter(prefix="/api/admin", tags=["admin"])


def require_admin(request: Request):
    if not request.state.user:
        raise HTTPException(401, "Not authenticated")
    
    roles = request.state.user.get("roles", [])
    if "admin" not in roles:
        raise HTTPException(403, "Admin role required")
    
    return True


@router.get("/stats")
async def get_admin_stats(request: Request):
    require_admin(request)
    
    # TODO: Implement real stats from database
    # For now returning mock data - frontend will display this
    return {
        "total_users": 0,  # Users this month
        "total_documents": 0,
        "total_queries": 0,
        "active_sessions": 0,  # Active users now
        "total_users_all_time": 0  # Total users ever (all time)
    }


@router.get("/files")
async def get_files(request: Request):
    require_admin(request)
    
    # TODO: Implement real file list from database
    # For now returning empty array - frontend will display this
    return []


@router.post("/upload")
async def upload_file(request: Request, file: UploadFile = File(...)):
    require_admin(request)
    
    # TODO: Implement file upload and processing
    # For now just returning success - frontend expects this format
    return {
        "success": True,
        "file_id": "temp_id",
        "message": f"File {file.filename} uploaded successfully (not implemented yet)"
    }


@router.delete("/files/{file_id}")
async def delete_file(request: Request, file_id: str):
    require_admin(request)
    
    # TODO: Implement file deletion
    # For now just returning success - frontend expects this
    return {
        "success": True,
        "message": f"File {file_id} deleted successfully (not implemented yet)"
    }
