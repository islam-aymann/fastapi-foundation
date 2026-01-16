from enum import StrEnum

from app.common.types.query_params import ExpandIncludeParams


class ProductExpandOption(StrEnum):
    VARIANTS = "variants"
    MEDIA = "media"
    CATEGORY = "category"


class ProductIncludeOption(StrEnum):
    VARIANTS_COUNT = "variants_count"
    MEDIA_COUNT = "media_count"

    @property
    def is_variants_count(self) -> bool:
        return self == ProductIncludeOption.VARIANTS_COUNT

    @property
    def is_media_count(self) -> bool:
        return self == ProductIncludeOption.MEDIA_COUNT


ProductExpandIncludeParams = ExpandIncludeParams[
    ProductExpandOption,
    ProductIncludeOption,
]


class ProductVariantExpandOption(StrEnum):
    MEDIA = "media"


ProductVariantExpandIncludeParams = ExpandIncludeParams[
    ProductVariantExpandOption,
    None,
]
