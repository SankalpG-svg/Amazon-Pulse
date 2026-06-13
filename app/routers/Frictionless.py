# app/routers/frictionless.py
from fastapi import APIRouter, HTTPException

from app.models import (
    FrictionlessCheckoutResponse,
    CategoryHistoryEntry,
    QuickSwapItem,
)
from app.mock_db import USER_HISTORY, PLATFORM_BESTSELLERS

router = APIRouter(prefix="/api/v1/frictionless-buy", tags=["Frictionless Checkout"])


def _build_quick_swaps(entries: list[dict], primary_sku: str) -> list[QuickSwapItem]:
    """
    Build up to 2 'Quick Swap' chips from the user's OTHER known SKUs
    in this category — i.e. things they've bought before but less often.
    """
    alternatives = [e for e in entries if e["sku"] != primary_sku]
    # Sort by purchase_count desc — most plausible alternatives first
    alternatives.sort(key=lambda x: x["purchase_count"], reverse=True)

    swaps: list[QuickSwapItem] = []
    for alt in alternatives[:2]:
        swaps.append(QuickSwapItem(
            sku=alt["sku"],
            label=f"Switch to {alt['brand']} {alt['variant']}",
            price=alt["price"],
        ))
    return swaps


@router.get("/{user_id}/{category}", response_model=FrictionlessCheckoutResponse)
async def get_frictionless_buy(user_id: str, category: str) -> FrictionlessCheckoutResponse:
    """
    1-Tap prediction engine.

    Resolution order:
      1. User has history in this category -> their most-bought SKU
      2. User has NO history in this category -> platform best-seller
      3. Category doesn't exist at all -> 404
    """
    category = category.lower()
    user_entries = USER_HISTORY.get(user_id, {}).get(category, [])

    if user_entries:
        # ── Path 1: known user, known category ──
        # Most-bought SKU = highest purchase_count
        primary = max(user_entries, key=lambda x: x["purchase_count"])
        quick_swaps = _build_quick_swaps(user_entries, primary["sku"])
        source = "user_history"
        confidence_label = f"Bought {primary['purchase_count']} times — your usual"

    else:
        # ── Path 2/3: no history -> fall back to platform best-seller ──
        bestseller = PLATFORM_BESTSELLERS.get(category)
        if bestseller is None:
            raise HTTPException(status_code=404, detail=f"Unknown category '{category}'")

        primary = bestseller
        quick_swaps = []  # no personal alternatives to suggest yet
        source = "platform_bestseller"
        confidence_label = "Popular pick — new for you"

    return FrictionlessCheckoutResponse(
        user_id=user_id,
        category=category,
        predicted_primary_item=CategoryHistoryEntry(**primary),
        quick_swaps=quick_swaps,
        source=source,
        confidence_label=confidence_label,
    )