from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status

from quickchat.api.v1.auth.models import (
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserResponse,
)
from quickchat.api.v1.auth.token import TokenManager
from quickchat.db.auth.passwd import hash_password, verify_password
from quickchat.db.auth.service import get_user_from_id
from quickchat.db.auth.user import (
    db_create_user,
    db_get_user_by_email,
    db_set_last_active,
)
from quickchat.db.base import AsyncSessionLocal

router = APIRouter(prefix="/v1/auth")
tokenManager = TokenManager()


def setTokensCookie(response: Response, tokens: TokenResponse):
    response.set_cookie(
        key="tokens",
        value=tokens.model_dump_json(),
        httponly=True,
        secure=False,  # True in production (HTTPS)
        samesite="lax",
        max_age=3600,
    )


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
            id=user.id, email=user.email, full_name=user.full_name, last_active=user.last_active
        )


@router.post(
    "/login",
)
async def login(payload: LoginRequest, response: Response):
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

    tokens = TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )

    response.set_cookie(
        key="tokens",
        value=tokens.model_dump_json(),
        httponly=True,
        secure=False,
        samesite="lax",
        max_age=3600,
    )

    async with AsyncSessionLocal() as session:
        await db_set_last_active(session, user.id)

    return {
        "result": "success",
        "user_id": user.id,
    }


async def refresh_token(response: Response, tokens: str = Cookie(None)):
    if not tokens:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    try:
        refresh_token = TokenResponse.model_validate(tokens).refresh_token
        access_token, refresh_token_new = tokenManager.renew_token(refresh_token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=e.args,
        )

    new_tokens = TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token_new,
    )

    setTokensCookie(response, new_tokens)
    return new_tokens


async def get_user_from_token(access_token):
    if tokenManager.validate_token(access_token):
        token_dict = tokenManager.decode_token(access_token)

        return await get_user_from_id(token_dict["sub"])


async def get_current_user_for_ws(tokens: str):
    if not tokens:
        raise ValueError("NO TOKEN")

    tokenResponse = TokenResponse.model_validate_json(tokens)

    user = await get_user_from_token(tokenResponse.access_token)
    if not user:
        raise ValueError("Invalid User")

    return user


async def get_current_user(
    response: Response,
    tokens: str = Cookie(None),
):
    if not tokens:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED)
    tokenResponse = TokenResponse.model_validate_json(tokens)

    try:
        user = await get_user_from_token(tokenResponse.access_token)
        if user:
            return user

        await refresh_token(response)

        user = await get_user_from_token(tokenResponse.access_token)
        if user:
            return user

        raise HTTPException(status.HTTP_401_UNAUTHORIZED)

    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, e.args)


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
        last_active=current_user.last_active,
    )


@router.get("/users/{userId}")
async def getUserInfo(userId: str):
    user = await get_user_from_id(userId)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)

    return UserResponse.model_validate(
        {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "last_active": user.last_active,
        }
    )


async def revoke_current_token(
    tokens: str = Cookie(None),
):
    if not tokens:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED)
    token = TokenResponse.model_validate_json(tokens).access_token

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
