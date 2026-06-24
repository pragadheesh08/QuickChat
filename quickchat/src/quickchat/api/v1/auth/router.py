from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from quickchat.api.v1.auth.models import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from quickchat.api.v1.auth.token import TokenManager
from quickchat.db.auth.passwd import hash_password, verify_password
from quickchat.db.auth.user import db_create_user, db_get_user_by_email, db_get_user_by_id
from quickchat.db.base import AsyncSessionLocal

router = APIRouter(prefix="/v1/auth")
tokenManager = TokenManager()
security = HTTPBearer()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(payload: RegisterRequest):
    async with AsyncSessionLocal() as session:
        existing_user = await db_get_user_by_email(session, payload.email)

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="User already exists",
            )

        password_hash = hash_password(payload.password)

        user = await db_create_user(
            session,
            email=payload.email,
            password_hash=password_hash,
            full_name=payload.full_name,
        )

        return UserResponse(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
        )


@router.post(
    "/login",
    response_model=TokenResponse,
)
async def login(payload: LoginRequest):
    async with AsyncSessionLocal() as session:
        user = await db_get_user_by_email(session, payload.email)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    tokenManager.remove_refresh_tokens(user.id)

    if not verify_password(
        payload.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials",
        )

    access_token, refresh_token = tokenManager.create_token_pair(user.id)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.post(
    "/refresh",
    response_model=TokenResponse,
)
async def refresh_token(refresh_token: str):
    try:
        access_token, refresh_token_new = tokenManager.renew_token(refresh_token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=e.args,
        )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_new,
    )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    token = credentials.credentials

    try:
        if tokenManager.validate_token(token):
            token_dict = tokenManager.decode_token(token)

            async with AsyncSessionLocal() as session:
                user = await db_get_user_by_id(session, token_dict["sub"])

            return user
        else:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED)
    except ValueError as e:
        raise HTTPException(status.HTTP_403_FORBIDDEN, e.args)


@router.get(
    "/me",
    response_model=UserResponse,
)
async def me(
    current_user=Depends(get_current_user),
):
    return UserResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
    )


async def revoke_current_token(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    token = credentials.credentials
    try:
        tokenManager.revoke_token(token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=e.args,
        )


@router.post("/logout")
async def logout(
    current_user=Depends(revoke_current_token),
) -> dict[str, str]:
    return {"message": "Logged out"}
