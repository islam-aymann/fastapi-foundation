from app.auth.schemas import UserRead


def test_model_dump_for_db_removes_aliases() -> None:
    user_data = {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "email": "test@example.com",
        "phone_number": "+201012345678",
        "first_name": "John",
        "last_name": "Doe",
        "name": "John Doe",
        "is_active": True,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
    }

    schema = UserRead.model_validate(user_data)

    regular_dump = schema.model_dump(by_alias=True)
    assert "firstName" in regular_dump
    assert "lastName" in regular_dump

    db_dump = schema.model_dump_for_db()
    assert "first_name" in db_dump
    assert "last_name" in db_dump
    assert "firstName" not in db_dump
    assert "lastName" not in db_dump


def test_model_dump_for_db_preserves_kwargs() -> None:
    user_data = {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "email": "test@example.com",
        "phone_number": None,
        "first_name": "John",
        "last_name": "Doe",
        "name": "John Doe",
        "is_active": True,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
    }

    schema = UserRead.model_validate(user_data)

    db_dump = schema.model_dump_for_db(exclude_none=True)
    assert "phone_number" not in db_dump
    assert "first_name" in db_dump

    db_dump_with_none = schema.model_dump_for_db(exclude_none=False)
    assert "phone_number" in db_dump_with_none
    assert db_dump_with_none["phone_number"] is None
