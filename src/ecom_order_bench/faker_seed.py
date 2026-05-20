from __future__ import annotations

from decimal import Decimal
import random

from faker import Faker
from rich.console import Console
from rich.progress import track

from ecom_order_bench.config import Settings
from ecom_order_bench.db import get_connection

console = Console()


def _insert_many(cur, sql: str, rows: list[tuple], batch_size: int = 5_000) -> None:
    """Insert rows in batches using psycopg executemany."""
    for start in range(0, len(rows), batch_size):
        cur.executemany(sql, rows[start : start + batch_size])


def seed_demo_master_data(settings: Settings | None = None) -> None:
    """Generate optional demo master tables using Faker.

    Faker is intentionally used only for realistic master/reference data. The large
    transactional tables are generated later by PostgreSQL set-based SQL.
    """
    resolved = settings or Settings.from_env()
    fake = Faker(resolved.faker_locale)
    Faker.seed(resolved.faker_seed)
    random.seed(resolved.faker_seed)

    console.print("[bold cyan]Seeding demo master data with Faker[/bold cyan]")

    brand_rows = [(fake.unique.company()[:190],) for _ in range(resolved.demo_brands)]

    base_categories = [
        "Electronics",
        "Home & Kitchen",
        "Books",
        "Beauty",
        "Sports",
        "Fashion",
        "Toys",
        "Grocery",
        "Office",
        "Automotive",
        "Garden",
        "Health",
        "Pet Supplies",
        "Baby",
        "Music",
        "Tools",
        "Gaming",
        "Shoes",
        "Accessories",
        "Outdoor",
    ]
    category_names = base_categories[: resolved.demo_categories]
    while len(category_names) < resolved.demo_categories:
        category_names.append(fake.unique.word().title())
    category_rows = [(name,) for name in category_names]

    seller_rows = [(f"{fake.company()} Store"[:240],) for _ in range(resolved.demo_sellers)]

    with get_connection(resolved) as conn:
        conn.autocommit = False
        with conn.cursor() as cur:
            _insert_many(cur, "INSERT INTO brand (brand_name) VALUES (%s)", brand_rows)
            _insert_many(cur, "INSERT INTO category (category_name) VALUES (%s)", category_rows)
            _insert_many(cur, "INSERT INTO seller (seller_name) VALUES (%s)", seller_rows)

            cur.execute("SELECT brand_id FROM brand ORDER BY brand_id")
            brand_ids = [row[0] for row in cur.fetchall()]
            cur.execute("SELECT category_id FROM category ORDER BY category_id")
            category_ids = [row[0] for row in cur.fetchall()]
            cur.execute("SELECT seller_id FROM seller ORDER BY seller_id")
            seller_ids = [row[0] for row in cur.fetchall()]

            product_rows: list[tuple] = []
            for i in track(range(resolved.demo_products), description="Generating products"):
                seller_id = seller_ids[i % len(seller_ids)]
                brand_id = random.choice(brand_ids)
                category_id = random.choice(category_ids)
                product_name = f"{fake.word().title()} {fake.word().title()} {fake.bothify('??-####').upper()}"[:290]
                price = Decimal(str(round(random.uniform(5, 1_500), 2)))
                product_rows.append((seller_id, brand_id, category_id, product_name, price))

            _insert_many(
                cur,
                """
                INSERT INTO product (seller_id, brand_id, category_id, product_name, price)
                VALUES (%s, %s, %s, %s, %s)
                """,
                product_rows,
            )

            promotion_rows = []
            for _ in range(resolved.demo_promotions):
                start_date = fake.date_between(start_date="-30d", end_date="today")
                end_date = fake.date_between(start_date="today", end_date="+120d")
                promotion_rows.append(
                    (
                        f"{fake.catch_phrase()} Promo"[:240],
                        Decimal(str(round(random.uniform(5, 40), 2))),
                        start_date,
                        end_date,
                    )
                )
            _insert_many(
                cur,
                """
                INSERT INTO promotion (promotion_name, discount_percent, start_date, end_date)
                VALUES (%s, %s, %s, %s)
                """,
                promotion_rows,
            )

            cur.execute("SELECT promotion_id FROM promotion ORDER BY promotion_id")
            promotion_ids = [row[0] for row in cur.fetchall()]
            cur.execute("SELECT product_id FROM product ORDER BY product_id")
            product_ids = [row[0] for row in cur.fetchall()]

            pairs: set[tuple[int, int]] = set()
            max_links = min(resolved.demo_promotion_links, len(promotion_ids) * len(product_ids))
            while len(pairs) < max_links:
                pairs.add((random.choice(promotion_ids), random.choice(product_ids)))
            _insert_many(
                cur,
                "INSERT INTO promotion_product (promotion_id, product_id) VALUES (%s, %s)",
                list(pairs),
            )

        conn.commit()

    console.print("[green]Demo master data seeded successfully[/green]")
