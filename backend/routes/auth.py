from fastapi import APIRouter, HTTPException,Request, Query
from fastapi.responses import RedirectResponse, JSONResponse

from auth.microsoft_oauth import get_authorization_url, exchange_code_for_tokens
from auth.token_parser import parse_and_extract_user_data
from sessions.session_manager import session_manager

import os
from dotenv import load_dotenv

load_dotenv()

SESSION_TTL = int(os.getenv("SESSION_TTL", "3600"))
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
        print("========================Check")
        session_id = await session_manager.create_session(user_data)


        
        # return JSONResponse(
        #     content={
        #         "success": True,
        #         "user": user_data,
        #         "message": "Authentication successful"
        #     },
        #     status_code=200
        # )

        response = RedirectResponse(url="http://localhost:3000")
        response.set_cookie(
            "session_id",
            session_id,
            httponly=True,
            secure=False,
            samesite="lax",
            max_age=SESSION_TTL,
        )
        print(response)
        return response
    
    except HTTPException:
        raise
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process authentication: {str(e)}"
        )

@router.get("/logout")
async def logout(request: Request):
    session_id = request.cookies.get("session_id")

    if session_id:
        await session_manager.delete_session(session_id)

    response = RedirectResponse(url="http://localhost:3000")
    response.delete_cookie("session_id")

    return response