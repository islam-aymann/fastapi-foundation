from typing import Annotated

from fastapi import Depends

from app.common.database import SessionDep
from app.products.services import (
    ProductMediaService,
    ProductService,
    ProductVariantService,
)


def get_product_service(db: SessionDep) -> ProductService:
    return ProductService(db)


def get_product_media_service(db: SessionDep) -> ProductMediaService:
    return ProductMediaService(db)


def get_product_variant_service(db: SessionDep) -> ProductVariantService:
    return ProductVariantService(db)


ProductServiceDep = Annotated[ProductService, Depends(get_product_service)]
ProductMediaServiceDep = Annotated[
    ProductMediaService,
    Depends(get_product_media_service),
]
ProductVariantServiceDep = Annotated[
    ProductVariantService,
    Depends(get_product_variant_service),
]
