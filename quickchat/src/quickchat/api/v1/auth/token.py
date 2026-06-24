import uuid
from datetime import datetime, timedelta, timezone

import jwt
from jwt import ExpiredSignatureError, InvalidTokenError

from quickchat.config import settings


def encodeJWT(payload):
    return jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def decodeJWT(token):
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )


class TokenManager:
    def __init__(self) -> None:
        self.revoked_tokens: set[str] = set()
        self.refresh_tokens: set[str] = set()

    def create_access_token(self, user_id: str) -> str:
        now = datetime.now(timezone.utc)

        payload = {
            "sub": user_id,
            "type": "access",
            "jti": str(uuid.uuid4()),
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)).timestamp()),
        }

        return encodeJWT(payload)

    def create_refresh_token(self, user_id: str) -> str:
        now = datetime.now(timezone.utc)

        payload = {
            "sub": user_id,
            "type": "refresh",
            "jti": str(uuid.uuid4()),
            "iat": int(now.timestamp()),
            "exp": int((now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)).timestamp()),
        }

        token = encodeJWT(payload)

        self.refresh_tokens.add(token)
        return token

    def decode_token(self, token: str) -> dict:
        try:
            return decodeJWT(token)
        except ExpiredSignatureError:
            raise ValueError("Token expired")
        except InvalidTokenError:
            raise ValueError("Invalid token")

    def create_token_pair(self, user_id: str) -> tuple[str, str]:
        return self.create_access_token(user_id), self.create_refresh_token(user_id)

    def _remove_expired_refresh_tokens(self):
        tokens_to_remove = []

        for token in self.refresh_tokens:
            try:
                decodeJWT(token)
            except ExpiredSignatureError:
                tokens_to_remove.append(token)

            for token in tokens_to_remove:
                self.refresh_tokens.remove(token)

    def renew_token(self, token: str) -> tuple[str, str]:
        self._remove_expired_refresh_tokens()
        if token not in self.refresh_tokens:
            raise ValueError("Revoked token")
        token_dict = self.decode_token(token)

        if not token_dict["type"] == "refresh":
            raise ValueError("Invalid token type")

        self.refresh_tokens.remove(token)

        user_id = token_dict["sub"]

        return self.create_token_pair(user_id)

    def validate_token(self, token: str):
        try:
            token_dict = self.decode_token(token)
        except ValueError as e:
            print("Token not valid:", e.args)
            return False

        if token_dict["type"] != "access":
            raise ValueError("Invalid Token type to be validated")
        if token in self.revoked_tokens:
            return False
        return True

    def _remove_expired_access_tokens(self):
        tokens_to_remove = []
        for token in self.revoked_tokens:
            try:
                decodeJWT(token)
            except ExpiredSignatureError:
                tokens_to_remove.append(token)

        for token in tokens_to_remove:
            self.refresh_tokens.remove(token)

    def revoke_token(self, token: str):
        try:
            token_dict = decodeJWT(token)
        except ExpiredSignatureError:
            return
        except InvalidTokenError:
            raise ValueError("Invalid token")

        if token_dict["type"] != "access":
            raise ValueError("Invalid Token type to be revoked")

        self._remove_expired_access_tokens()
        self.revoked_tokens.add(token)

    def remove_refresh_tokens(self, user_id):
        self._remove_expired_refresh_tokens()
        tokens_to_remove = []
        for token, token_decoded in map(
            lambda token: (token, decodeJWT(token)), self.refresh_tokens
        ):
            if token_decoded["sub"] == user_id:
                tokens_to_remove.append(token)

        for token in tokens_to_remove:
            self.refresh_tokens.remove(token)
