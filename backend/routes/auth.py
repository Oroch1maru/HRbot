from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import RedirectResponse, JSONResponse

from auth.microsoft_oauth import get_authorization_url, exchange_code_for_tokens
from auth.token_parser import parse_and_extract_user_data

router = APIRouter(prefix="/auth", tags=["authentication"])

@router.get("/login")
async def login():
    try:
        auth_url = get_authorization_url()
        return RedirectResponse(url=auth_url)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to initiate login: {str(e)}"
        )


@router.get("/callback")
async def callback(
    code: str = Query(..., description="Authorization code from Microsoft"),
    state: str = Query(None, description="State parameter for CSRF protection"),
    error: str = Query(None, description="Error from Microsoft"),
    error_description: str = Query(None, description="Error description")
):
    if error:
        raise HTTPException(
            status_code=400,
            detail=f"Authentication failed: {error}. {error_description or ''}"
        )
    
    if not code:
        raise HTTPException(
            status_code=400,
            detail="Missing authorization code"
        )
    
    try:
        token_response = await exchange_code_for_tokens(code)
        
        id_token = token_response.get("id_token")
        if not id_token:
            raise HTTPException(
                status_code=500,
                detail="ID token not found in response"
            )

        user_data = await parse_and_extract_user_data(id_token, verify=False)


        
        return JSONResponse(
            content={
                "success": True,
                "user": user_data,
                "message": "Authentication successful"
            },
            status_code=200
        )
    
    except HTTPException:
        raise
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process authentication: {str(e)}"
        )