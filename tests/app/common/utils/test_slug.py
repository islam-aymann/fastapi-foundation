from app.common.utils import slugify_text


def test_slugify_text_basic() -> None:
    assert slugify_text("MacBook Pro") == "macbook-pro"


def test_slugify_text_with_special_characters() -> None:
    assert slugify_text('MacBook Pro 16"') == "macbook-pro-16"
    assert slugify_text("Product @ $299.99!") == "product-299-99"


def test_slugify_text_with_unicode() -> None:
    assert slugify_text("Café Münchën") == "café-münchën"
    assert slugify_text("日本語") == "日本語"


def test_slugify_text_with_arabic() -> None:
    assert slugify_text("منتج رائع") == "منتج-رائع"
    assert slugify_text("Product منتج 123") == "product-منتج-123"


def test_slugify_text_with_multiple_spaces() -> None:
    assert slugify_text("MacBook   Pro    16") == "macbook-pro-16"


def test_slugify_text_with_leading_trailing_hyphens() -> None:
    assert slugify_text("-MacBook Pro-") == "macbook-pro"
    assert slugify_text("---Product---") == "product"


def test_slugify_text_empty_string() -> None:
    assert slugify_text("") == ""


def test_slugify_text_only_special_characters() -> None:
    assert slugify_text("@#$%^&*()") == ""


def test_slugify_text_numbers() -> None:
    assert slugify_text("iPhone 15 Pro Max") == "iphone-15-pro-max"


def test_slugify_text_mixed_case() -> None:
    assert slugify_text("MaCbOoK pRo") == "macbook-pro"


def test_slugify_text_without_unicode() -> None:
    assert slugify_text("منتج رائع", allow_unicode=False) == "mntj-ry"
    assert slugify_text("Café", allow_unicode=False) == "cafe"


def test_slugify_text_uppercase() -> None:
    assert slugify_text("MacBook Pro", lowercase=False) == "MacBook-Pro"
