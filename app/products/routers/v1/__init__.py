from app.products.routers.v1.product import router as product_router
from app.products.routers.v1.product_media import router as product_media_router
from app.products.routers.v1.product_variant import router as product_variant_router
from app.products.routers.v1.product_variant_media import (
    router as product_variant_media_router,
)

__all__ = [
    "product_media_router",
    "product_router",
    "product_variant_media_router",
    "product_variant_router",
]
