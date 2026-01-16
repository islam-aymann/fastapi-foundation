from slugify import slugify


def slugify_text(text: str, allow_unicode: bool = True, lowercase: bool = True) -> str:
    return slugify(text, allow_unicode=allow_unicode, lowercase=lowercase)
