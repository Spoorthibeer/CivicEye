from fastapi import APIRouter, HTTPException

from app.core.supabase_client import supabase
from app.schemas.auth import AuthResponse, LoginRequest, SignupRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=AuthResponse)
def signup(payload: SignupRequest):
    try:
        result = supabase.auth.sign_up(
            {
                "email": payload.email,
                "password": payload.password,
                "options": {"data": {"full_name": payload.full_name}},
            }
        )
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    return AuthResponse(
        access_token=result.session.access_token if result.session else None,
        refresh_token=result.session.refresh_token if result.session else None,
        user_id=result.user.id if result.user else None,
        email=result.user.email if result.user else None,
    )


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest):
    try:
        result = supabase.auth.sign_in_with_password(
            {"email": payload.email, "password": payload.password}
        )
    except Exception as exc:
        raise HTTPException(status_code=401, detail=str(exc))

    return AuthResponse(
        access_token=result.session.access_token if result.session else None,
        refresh_token=result.session.refresh_token if result.session else None,
        user_id=result.user.id if result.user else None,
        email=result.user.email if result.user else None,
    )
