from fastapi import APIRouter

from app.products.routers.v1 import (
    product_media_router as product_media_v1_router,
)
from app.products.routers.v1 import (
    product_router as product_v1_router,
)
from app.products.routers.v1 import (
    product_variant_media_router as product_variant_media_v1_router,
)
from app.products.routers.v1 import (
    product_variant_router as product_variant_v1_router,
)

router = APIRouter()
router.include_router(product_v1_router, prefix="/v1")
router.include_router(product_media_v1_router, prefix="/v1")
router.include_router(product_variant_v1_router, prefix="/v1")
router.include_router(product_variant_media_v1_router, prefix="/v1")

__all__ = ["router"]
