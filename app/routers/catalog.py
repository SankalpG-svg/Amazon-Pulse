from fastapi import APIRouter, HTTPException, Query

from app.mock_db import (
    CATEGORIES,
    PRODUCT_CATALOG,
    DEALS,
    GOAL_META,
    FRICTIONLESS_CATEGORIES,
    DEMO_USERS,
)

router = APIRouter(prefix="/api/v1/catalog", tags=["Catalog"])


@router.get("/categories")
async def list_categories() -> list[dict]:
    return CATEGORIES


@router.get("/products")
async def list_products(
    category: str | None = Query(default=None, description="Category tile id, e.g. milk"),
    search: str | None = Query(default=None, description="Search by name, category, or role"),
    sort: str = Query(default="default", description="default | price-asc | price-desc | eta"),
) -> dict:
    products = list(PRODUCT_CATALOG)

    if category:
        cat = next((c for c in CATEGORIES if c["id"] == category), None)
        if not cat:
            raise HTTPException(status_code=404, detail=f"Unknown category '{category}'")
        tags = set(cat["filter_tags"])
        products = [
            p for p in products
            if p["category"] in tags or p["role"] in tags or p["category"] == cat["name"]
        ]

    if search:
        q = search.lower().strip()
        products = [
            p for p in products
            if q in p["name"].lower()
            or q in p["category"].lower()
            or q in p["role"].lower()
            or q in p["sku"].lower()
        ]

    if sort == "price-asc":
        products.sort(key=lambda p: p["price"])
    elif sort == "price-desc":
        products.sort(key=lambda p: p["price"], reverse=True)
    elif sort == "eta":
        products.sort(key=lambda p: p["eta_minutes"])

    return {"count": len(products), "products": products}


@router.get("/products/{sku}")
async def get_product(sku: str) -> dict:
    product = next((p for p in PRODUCT_CATALOG if p["sku"] == sku), None)
    if not product:
        raise HTTPException(status_code=404, detail=f"Product '{sku}' not found")
    return product


@router.get("/deals")
async def list_deals() -> list[dict]:
    return DEALS


@router.get("/goals")
async def list_goals() -> list[dict]:
    return [
        {"id": goal_id, **meta}
        for goal_id, meta in GOAL_META.items()
    ]


@router.get("/config")
async def get_app_config() -> dict:
    return {
        "frictionless_categories": FRICTIONLESS_CATEGORIES,
        "demo_users": DEMO_USERS,
        "delivery_pincode": "560001",
        "delivery_city": "Bengaluru",
        "service_name": "Amazon Pulse",
    }
