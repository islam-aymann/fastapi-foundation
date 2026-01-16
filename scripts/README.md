# Database Seeding

This directory contains scripts for populating the database with sample data.

## Seed Script

The `seed.py` script populates the database with realistic sample data for development and testing purposes.

### What Gets Seeded

- **Categories**: 5 parent categories with 3 child categories each (20 total, 15 leaf categories)
  - Electronics (Smartphones, Laptops, Audio)
  - Clothing (Men's Wear, Women's Wear, Kids' Wear)
  - Home & Garden (Furniture, Decor, Garden Tools)
  - Books (Fiction, Non-Fiction, Comics)
  - Sports & Outdoors (Fitness Equipment, Camping, Team Sports)

- **Products**: 3 products per leaf category (45 total)
  - Each product has a unique name, description, and category assignment
  - Each product is assigned to a leaf category only

- **Variants**: 2-5 variants per product (varies randomly)
  - Each variant has a unique SKU, name, price, and stock quantity
  - Prices are randomized based on a product's base price (±20-50%)
  - Stock quantities range from 0 to 100

- **Media**: 2-4 placeholder images per product
  - Uses placehold.co with random colors, fonts, and dimensions
  - Each image has proper width, height, and alt text metadata
  - First image is marked as featured
  - 1-2 images are randomly associated with each variant
  - First associated image is marked as primary for the variant

### Usage

Run the seed script after setting up your database:

```bash
# Seed the database with sample data
make seed

# Reset database and seed with fresh data
make seed-fresh
```

The `make seed-fresh` command will:
1. Drop and recreate the database (removes all data)
2. Run all migrations
3. Seed with fresh sample data

### Sample Output

```
==================================================
Starting database seeding...
==================================================
Creating categories...
  ✓ Created parent category: Electronics
    ✓ Created child category: Smartphones
    ...

Creating products and variants...
  ✓ Created product: Galaxy S Series
    ✓ Created variant: Galaxy S Series - Variant 1 (SKU: PZZ-8294)
    ✓ Created variant: Galaxy S Series - Variant 2 (SKU: RBD-3125)
    ✓ Created 4 media items
  ...

==================================================
Seeding completed successfully!
==================================================
  - Categories: 20 total
  - Leaf categories: 15
  - Products: 45
  - Variants: 148
  - Media items: 138
```

### Placeholder Images

The seed script uses [placehold.co](https://placehold.co/) to generate placeholder product images:
- Downloads images from placehold.co with random parameters
- Uploads to S3 storage using StorageService
- Stores proper S3 storage keys (not direct URLs)
- Uses semaphore (10 concurrent) for fast parallel downloads
- Random dimensions (400x400, 500x500, 600x400, 800x600, 1200x800)
- Random color schemes (10 predefined combinations)
- Random fonts (roboto, montserrat, opensans, lato, raleway, oswald)
- Product name as image text

**Performance**: With parallel downloads, seeding ~140 images completes in ~30-40 seconds.

Example URL format:
```
https://placehold.co/600x400/EEE/31343C/png?font=roboto&text=Galaxy+S+Series
```

Storage key format:
```
products/2026/01/16/{product_id}/{uuid}.png
```

### Customization

To customize the seed data, edit the following constants in `seed.py`:

- `CATEGORIES_DATA`: Category structure and descriptions
- `PRODUCT_TEMPLATES`: Product names and descriptions per category
- `PLACEHOLDER_COLORS`: Background and text color combinations
- `PLACEHOLDER_FONTS`: Available fonts for placeholders
- `PLACEHOLDER_SIZES`: Image dimensions

You can also adjust randomization ranges:
- Variants per product: `random.randint(2, 5)`
- Media per product: `random.randint(2, 4)`
- Media per variant: `random.randint(1, 2)`
- Stock quantity: `random.randint(0, 100)`
- Price variation: `Decimal(random.uniform(0.8, 1.5))`
