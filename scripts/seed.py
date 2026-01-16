import asyncio
import random
from decimal import Decimal
from uuid import UUID

import httpx
from faker import Faker

from app.categories.schemas import CategoryCreate
from app.categories.services import CategoryService
from app.common.database import SessionLocal
from app.common.services import StorageService
from app.common.types import MediaType
from app.products.models import ProductMedia, ProductVariantMedia
from app.products.schemas import ProductCreate, ProductVariantCreate
from app.products.services import ProductService, ProductVariantService

fake = Faker()


PLACEHOLDER_COLORS = [
    ("EEE", "31343C"),
    ("FFE5E5", "D63031"),
    ("E8F5E9", "4CAF50"),
    ("E3F2FD", "2196F3"),
    ("FFF3E0", "FF9800"),
    ("F3E5F5", "9C27B0"),
    ("E0F2F1", "009688"),
    ("FFF9C4", "FBC02D"),
    ("FCE4EC", "E91E63"),
    ("E1F5FE", "00BCD4"),
]

PLACEHOLDER_FONTS = [
    "roboto",
    "montserrat",
    "opensans",
    "lato",
    "raleway",
    "oswald",
]

PLACEHOLDER_SIZES = [
    (600, 400),
    (800, 600),
    (1200, 800),
    (400, 400),
    (500, 500),
]


CATEGORIES_DATA = [
    {
        "name": "Electronics",
        "description": "Electronic devices and accessories",
        "children": [
            {"name": "Smartphones", "description": "Mobile phones and accessories"},
            {"name": "Laptops", "description": "Portable computers"},
            {
                "name": "Audio",
                "description": "Headphones, speakers, and audio equipment",
            },
        ],
    },
    {
        "name": "Clothing",
        "description": "Apparel and fashion items",
        "children": [
            {"name": "Men's Wear", "description": "Clothing for men"},
            {"name": "Women's Wear", "description": "Clothing for women"},
            {"name": "Kids' Wear", "description": "Clothing for children"},
        ],
    },
    {
        "name": "Home & Garden",
        "description": "Home improvement and garden supplies",
        "children": [
            {"name": "Furniture", "description": "Indoor and outdoor furniture"},
            {"name": "Decor", "description": "Home decoration items"},
            {"name": "Garden Tools", "description": "Tools for gardening"},
        ],
    },
    {
        "name": "Books",
        "description": "Physical and digital books",
        "children": [
            {"name": "Fiction", "description": "Fiction books and novels"},
            {
                "name": "Non-Fiction",
                "description": "Educational and informational books",
            },
            {"name": "Comics", "description": "Comic books and graphic novels"},
        ],
    },
    {
        "name": "Sports & Outdoors",
        "description": "Sports equipment and outdoor gear",
        "children": [
            {
                "name": "Fitness Equipment",
                "description": "Gym and workout equipment",
            },
            {"name": "Camping", "description": "Camping and hiking gear"},
            {"name": "Team Sports", "description": "Equipment for team sports"},
        ],
    },
]

PRODUCT_TEMPLATES = {
    "Smartphones": [
        ("Galaxy S Series", "Latest Samsung flagship smartphone"),
        ("iPhone Pro", "Apple's premium smartphone"),
        ("Pixel Phone", "Google's flagship smartphone"),
    ],
    "Laptops": [
        ("ThinkPad Series", "Professional business laptop"),
        ("MacBook Pro", "Apple's professional laptop"),
        ("Gaming Laptop", "High-performance gaming laptop"),
    ],
    "Audio": [
        ("Wireless Headphones", "Premium wireless headphones"),
        ("Smart Speaker", "Voice-controlled smart speaker"),
        ("Studio Monitor", "Professional audio monitor"),
    ],
    "Men's Wear": [
        ("Classic Shirt", "Cotton dress shirt"),
        ("Denim Jeans", "Classic fit jeans"),
        ("Wool Blazer", "Formal blazer"),
    ],
    "Women's Wear": [
        ("Summer Dress", "Light cotton dress"),
        ("Leather Jacket", "Genuine leather jacket"),
        ("Yoga Pants", "Comfortable athletic wear"),
    ],
    "Kids' Wear": [
        ("T-Shirt Set", "Colorful cotton t-shirts"),
        ("School Uniform", "Complete school uniform set"),
        ("Winter Coat", "Warm winter jacket"),
    ],
    "Furniture": [
        ("Dining Table", "Solid wood dining table"),
        ("Office Chair", "Ergonomic office chair"),
        ("Bookshelf", "Modern bookshelf unit"),
    ],
    "Decor": [
        ("Wall Art", "Contemporary wall decoration"),
        ("Table Lamp", "Modern table lamp"),
        ("Throw Pillows", "Decorative cushions set"),
    ],
    "Garden Tools": [
        ("Lawn Mower", "Electric lawn mower"),
        ("Garden Hose", "Heavy-duty garden hose"),
        ("Tool Set", "Complete gardening tool set"),
    ],
    "Fiction": [
        ("Mystery Novel", "Thrilling mystery story"),
        ("Fantasy Series", "Epic fantasy adventure"),
        ("Romance Book", "Contemporary romance novel"),
    ],
    "Non-Fiction": [
        ("Business Guide", "Entrepreneurship handbook"),
        ("Cookbook", "International cuisine recipes"),
        ("Biography", "Inspiring life story"),
    ],
    "Comics": [
        ("Superhero Comic", "Action-packed superhero story"),
        ("Manga Volume", "Japanese manga series"),
        ("Graphic Novel", "Illustrated novel"),
    ],
    "Fitness Equipment": [
        ("Dumbbells Set", "Adjustable weight dumbbells"),
        ("Yoga Mat", "Non-slip exercise mat"),
        ("Resistance Bands", "Fitness resistance bands set"),
    ],
    "Camping": [
        ("Camping Tent", "Weatherproof camping tent"),
        ("Sleeping Bag", "All-season sleeping bag"),
        ("Portable Stove", "Compact camping stove"),
    ],
    "Team Sports": [
        ("Soccer Ball", "Official size soccer ball"),
        ("Basketball", "Professional basketball"),
        ("Volleyball Set", "Complete volleyball set"),
    ],
}


def generate_placeholder_url(text: str) -> tuple[str, int, int]:
    width, height = random.choice(PLACEHOLDER_SIZES)
    bg_color, text_color = random.choice(PLACEHOLDER_COLORS)
    font = random.choice(PLACEHOLDER_FONTS)
    encoded_text = text.replace(" ", "+")

    url = f"https://placehold.co/{width}x{height}/{bg_color}/{text_color}/png?font={font}&text={encoded_text}"
    return url, width, height


async def create_categories(service: CategoryService) -> dict:
    print("Creating categories...")
    category_map = {}

    for parent_data in CATEGORIES_DATA:
        parent = await service.create(
            CategoryCreate(
                name=parent_data["name"],
                description=parent_data["description"],
            )
        )
        category_map[parent.name] = parent
        print(f"  ✓ Created parent category: {parent.name}")

        for child_data in parent_data.get("children", []):
            child = await service.create(
                CategoryCreate(
                    name=child_data["name"],
                    description=child_data["description"],
                    parent_id=parent.id,
                )
            )
            category_map[child.name] = child
            print(f"    ✓ Created child category: {child.name}")

    return category_map


async def download_and_upload_image(
    product_id: UUID,
    product_name: str,
    image_num: int,
    semaphore: asyncio.Semaphore,
    client: httpx.AsyncClient,
) -> tuple[str, int, int]:
    url, width, height = generate_placeholder_url(product_name)

    async with semaphore:
        response = await client.get(url, timeout=30.0)
        response.raise_for_status()
        content = response.content

    storage_key = await StorageService.upload_product_media(
        product_id=product_id,
        filename=f"{product_name.replace(' ', '_')}_{image_num}.png",
        content=content,
        content_type="image/png",
    )

    return storage_key, width, height


async def create_media_for_product(
    session,
    product_id: UUID,
    product_name: str,
    variants: list,
    semaphore: asyncio.Semaphore,
    client: httpx.AsyncClient,
) -> int:
    media_count = random.randint(2, 4)

    download_tasks = [
        download_and_upload_image(product_id, product_name, i + 1, semaphore, client)
        for i in range(media_count)
    ]

    results = await asyncio.gather(*download_tasks)

    media_items = []
    for i, (storage_key, width, height) in enumerate(results):
        media = ProductMedia(
            product_id=product_id,
            media_type=MediaType.IMAGE,
            storage_key=storage_key,
            alt_text=f"{product_name} - Image {i + 1}",
            display_order=i,
            width=width,
            height=height,
            is_featured=(i == 0),
        )
        session.add(media)
        await session.flush()
        media_items.append(media)

    print(f"    ✓ Created {len(media_items)} media items")

    for variant in variants:
        associated_media = random.sample(
            media_items,
            min(random.randint(1, 2), len(media_items)),
        )

        for idx, media in enumerate(associated_media):
            association = ProductVariantMedia(
                variant_id=variant.id,
                media_id=media.id,
                display_order=idx,
                is_primary=(idx == 0),
            )
            session.add(association)

        await session.flush()

    return len(media_items)


async def create_products_and_variants(
    product_service: ProductService,
    variant_service: ProductVariantService,
    category_map: dict,
    session,
    semaphore: asyncio.Semaphore,
    client: httpx.AsyncClient,
) -> tuple[int, int, int]:
    print("\nCreating products and variants...")

    total_products = 0
    total_variants = 0
    total_media = 0

    for category_name, products in PRODUCT_TEMPLATES.items():
        category = category_map.get(category_name)
        if not category:
            continue

        for product_name, product_desc in products:
            product = await product_service.create(
                ProductCreate(
                    name=product_name,
                    description=product_desc,
                    category_id=category.id,
                )
            )
            print(f"  ✓ Created product: {product.name}")
            total_products += 1

            variants = []
            variants_count = random.randint(2, 5)
            for i in range(variants_count):
                base_price = Decimal(random.uniform(10, 500)).quantize(Decimal("0.01"))
                variant_price = base_price * Decimal(random.uniform(0.8, 1.5))

                variant = await variant_service.create(
                    ProductVariantCreate(
                        product_id=product.id,
                        name=f"{product_name} - Variant {i + 1}",
                        sku=f"{fake.unique.bothify(text='???-####').upper()}",
                        price=variant_price.quantize(Decimal("0.01")),
                        stock_quantity=random.randint(0, 100),
                    )
                )
                variants.append(variant)
                total_variants += 1
                print(f"    ✓ Created variant: {variant.name} (SKU: {variant.sku})")

            media_count = await create_media_for_product(
                session,
                product.id,
                product_name,
                variants,
                semaphore,
                client,
            )
            total_media += media_count

    return total_products, total_variants, total_media


async def seed() -> None:
    print("=" * 50)
    print("Starting database seeding...")
    print("=" * 50)

    await StorageService.initialize()

    semaphore = asyncio.Semaphore(10)

    try:
        async with (
            httpx.AsyncClient(timeout=httpx.Timeout(30.0)) as client,
            SessionLocal() as session,
        ):
            try:
                category_service = CategoryService(session)
                product_service = ProductService(session)
                variant_service = ProductVariantService(session)

                category_map = await create_categories(category_service)
                (
                    total_products,
                    total_variants,
                    total_media,
                ) = await create_products_and_variants(
                    product_service,
                    variant_service,
                    category_map,
                    session,
                    semaphore,
                    client,
                )

                await session.commit()

                leaf_categories_count = len(
                    [c for c in category_map.values() if c.parent_id is not None]
                )

                print("\n" + "=" * 50)
                print("Seeding completed successfully!")
                print("=" * 50)
                print(f"  - Categories: {len(category_map)} total")
                print(f"  - Leaf categories: {leaf_categories_count}")
                print(f"  - Products: {total_products}")
                print(f"  - Variants: {total_variants}")
                print(f"  - Media items: {total_media}")

            except Exception as e:
                await session.rollback()
                print(f"\n❌ Error during seeding: {e}")
                raise
    finally:
        await StorageService.cleanup()


if __name__ == "__main__":
    asyncio.run(seed())
