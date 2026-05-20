from __future__ import annotations

from dataclasses import dataclass
import os

from dotenv import load_dotenv


def _int_env(name: str, default: int) -> int:
    raw_value = os.getenv(name)
    if raw_value is None or raw_value == "":
        return default
    return int(raw_value)


@dataclass(frozen=True, slots=True)
class Settings:
    """Application settings loaded from environment variables or `.env`."""

    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    db_sslmode: str
    target_orders: int
    demo_brands: int
    demo_categories: int
    demo_sellers: int
    demo_products: int
    demo_promotions: int
    demo_promotion_links: int
    faker_locale: str
    faker_seed: int
    benchmark_seller_id: int
    benchmark_product_id: int

    @classmethod
    def from_env(cls) -> "Settings":
        """Load settings from `.env` and the current process environment."""
        load_dotenv()
        return cls(
            db_host=os.getenv("DB_HOST", "localhost"),
            db_port=_int_env("DB_PORT", 5434),
            db_name=os.getenv("DB_NAME", "ecom_order_bench"),
            db_user=os.getenv("DB_USER", "postgres"),
            db_password=os.getenv("DB_PASSWORD", "postgres"),
            db_sslmode=os.getenv("DB_SSLMODE", "prefer"),
            target_orders=_int_env("TARGET_ORDERS", 2_500_000),
            demo_brands=_int_env("DEMO_BRANDS", 50),
            demo_categories=_int_env("DEMO_CATEGORIES", 20),
            demo_sellers=_int_env("DEMO_SELLERS", 100),
            demo_products=_int_env("DEMO_PRODUCTS", 10_000),
            demo_promotions=_int_env("DEMO_PROMOTIONS", 30),
            demo_promotion_links=_int_env("DEMO_PROMOTION_LINKS", 2_000),
            faker_locale=os.getenv("FAKER_LOCALE", "en_AU"),
            faker_seed=_int_env("FAKER_SEED", 42),
            benchmark_seller_id=_int_env("BENCHMARK_SELLER_ID", 1),
            benchmark_product_id=_int_env("BENCHMARK_PRODUCT_ID", 1),
        )

    @property
    def conninfo(self) -> str:
        """Return a psycopg-compatible PostgreSQL connection string."""
        return (
            f"host={self.db_host} "
            f"port={self.db_port} "
            f"dbname={self.db_name} "
            f"user={self.db_user} "
            f"password={self.db_password} "
            f"sslmode={self.db_sslmode}"
        )

    def template_values(self) -> dict[str, str]:
        """Return environment values available to SQL templates."""
        return {
            "TARGET_ORDERS": str(self.target_orders),
            "BENCHMARK_SELLER_ID": str(self.benchmark_seller_id),
            "BENCHMARK_PRODUCT_ID": str(self.benchmark_product_id),
        }
