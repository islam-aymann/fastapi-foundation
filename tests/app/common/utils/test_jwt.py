from datetime import timedelta
from uuid import uuid4

import jwt

from app.common.utils import create_access_token, decode_access_token, hash_token, now
from config import settings


def test_create_access_token_default_expiry() -> None:
    user_id = uuid4()
    token = create_access_token(user_id)

    assert token is not None
    assert isinstance(token, str)
    assert len(token) > 0


def test_create_access_token_custom_expiry() -> None:
    user_id = uuid4()
    token = create_access_token(
        user_id=user_id,
        expires_delta=timedelta(minutes=5),
    )

    assert token is not None


def test_create_access_token_with_extra_claims() -> None:
    user_id = uuid4()
    token = create_access_token(
        user_id=user_id,
        extra_claims={"custom": "value"},
    )

    assert token is not None


def test_decode_access_token_success() -> None:
    user_id = uuid4()
    token = create_access_token(user_id)

    payload = decode_access_token(token)

    assert payload is not None
    assert payload.user_id == user_id


def test_decode_access_token_invalid_token_returns_none() -> None:
    payload = decode_access_token("invalid_token_12345")

    assert payload is None


def test_decode_access_token_wrong_type_returns_none() -> None:
    user_id = uuid4()
    wrong_type_token = jwt.encode(
        payload={
            "sub": str(user_id),
            "exp": now() + timedelta(minutes=15),
            "iat": now(),
            "type": "refresh",
        },
        key=settings.secret_key.get_secret_value(),
        algorithm=settings.jwt.algorithm,
    )

    payload = decode_access_token(wrong_type_token)

    assert payload is None


def test_decode_access_token_missing_sub_returns_none() -> None:
    token_without_sub = jwt.encode(
        payload={
            "exp": now() + timedelta(minutes=15),
            "iat": now(),
            "type": "access",
        },
        key=settings.secret_key.get_secret_value(),
        algorithm=settings.jwt.algorithm,
    )

    payload = decode_access_token(token_without_sub)

    assert payload is None


def test_decode_access_token_invalid_uuid_returns_none() -> None:
    token_with_bad_uuid = jwt.encode(
        payload={
            "sub": "not-a-valid-uuid",
            "exp": now() + timedelta(minutes=15),
            "iat": now(),
            "type": "access",
        },
        key=settings.secret_key.get_secret_value(),
        algorithm=settings.jwt.algorithm,
    )

    payload = decode_access_token(token_with_bad_uuid)

    assert payload is None


def test_hash_token_consistent() -> None:
    token = "test_token_12345"

    hash1 = hash_token(token)
    hash2 = hash_token(token)

    assert hash1 == hash2
    assert len(hash1) == 64


def test_hash_token_different_for_different_inputs() -> None:
    token1 = "test_token_1"
    token2 = "test_token_2"

    hash1 = hash_token(token1)
    hash2 = hash_token(token2)

    assert hash1 != hash2
