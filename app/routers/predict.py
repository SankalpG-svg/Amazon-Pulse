# app/routers/predict.py
from fastapi import APIRouter
from datetime import date

from app.models import (
    PredictiveAlertResponse,
    ConfidenceBadge,
)
from app.mock_db import CONSUMPTION_HISTORY, AREA_CONFIDENCE_DATA

router = APIRouter(prefix="/api/v1/predict", tags=["Stockout Predictor"])


# ════════════════════════════════════════════════════════════════
# Cadence calculation
# ════════════════════════════════════════════════════════════════

def calculate_avg_cycle(past_orders: list[dict]) -> float | None:
    """
    Average days between consecutive orders, using up to the last 3 gaps.

    Needs at least 2 orders to compute even one gap. With fewer,
    we have no cadence to predict against — caller should treat
    this as "insufficient data".
    """
    if len(past_orders) < 2:
        return None

    # Orders are stored most-recent-first; take up to 4 to get up to 3 gaps
    recent = past_orders[:4]
    gaps = [
        (recent[i]["order_date"] - recent[i + 1]["order_date"]).days
        for i in range(len(recent) - 1)
    ]
    return sum(gaps) / len(gaps)


def build_trigger_reason(days_since: int, avg_cycle: float) -> str:
    """
    Human-readable explanation of WHY this alert fired.
    e.g. "Day 10 of your 11-day cycle"
    """
    cycle_int = round(avg_cycle)
    if days_since >= cycle_int:
        return f"Day {days_since} of your {cycle_int}-day cycle — overdue"
    return f"Day {days_since} of your {cycle_int}-day cycle"


def build_urgency_label(days_since: int, avg_cycle: float) -> str:
    """Three-tier urgency framing for the dashboard card."""
    if days_since > avg_cycle:
        return "Overdue"
    if days_since == round(avg_cycle):
        return "Running low today"
    return "Likely running low soon"


# ════════════════════════════════════════════════════════════════
# Confidence scoring
# ════════════════════════════════════════════════════════════════

def build_confidence_badge(category: str, sku: str) -> ConfidenceBadge:
    """
    Mock 'aggregate area data' lookup.

    Production note: this would query a pre-aggregated table of
    (category, pincode) -> SKU reorder rates. Here it's a static
    dict keyed by category, simulating ONE pincode's data.
    """
    area_data = AREA_CONFIDENCE_DATA.get(category)

    if area_data is None or area_data["top_sku"] != sku:
        # No aggregate data for this category, OR this SKU isn't
        # the area's top pick -> fall back to a generic, lower-confidence badge
        return ConfidenceBadge(
            score=0.5,
            label="Frequently reordered by similar shoppers",
            basis="generic_fallback",
            sample_size=0,
        )

    pct = int(area_data["score"] * 100)
    return ConfidenceBadge(
        score=area_data["score"],
        label=f"{pct}% of people in {area_data['pincode']} bought this again",
        basis=area_data["basis"],
        sample_size=area_data["sample_size"],
    )


# ════════════════════════════════════════════════════════════════
# Main endpoint
# ════════════════════════════════════════════════════════════════

# Tolerance window: alert fires if days_since is within this many
# days of the predicted cycle (matches "within 24 hours" from the brief)
TRIGGER_TOLERANCE_DAYS = 1


@router.get("/stockouts/{user_id}", response_model=list[PredictiveAlertResponse])
async def get_stockout_predictions(user_id: str) -> list[PredictiveAlertResponse]:
    """
    Scans every recurring item in the user's consumption history and
    returns alerts for items that are due (or overdue) for reorder.

    Trigger condition:
        avg_cycle - TOLERANCE <= days_since_last_purchase

    i.e. "within 1 day of the predicted cycle, or past it."
    Items with < 2 past orders are skipped (no cadence to predict).
    """
    user_items = CONSUMPTION_HISTORY.get(user_id, [])
    alerts: list[PredictiveAlertResponse] = []

    for item in user_items:
        past_orders = item["past_orders"]
        if not past_orders:
            continue

        avg_cycle = calculate_avg_cycle(past_orders)
        if avg_cycle is None:
            continue  # insufficient history -> skip (e.g. the coffee SKU)

        last_purchase_date = past_orders[0]["order_date"]  # most-recent-first
        days_since = (date.today() - last_purchase_date).days

        # ── The core trigger condition ──
        if days_since < (avg_cycle - TRIGGER_TOLERANCE_DAYS):
            continue  # not due yet

        alerts.append(PredictiveAlertResponse(
            user_id=user_id,
            sku=item["sku"],
            product_name=item["product_name"],
            trigger_reason=build_trigger_reason(days_since, avg_cycle),
            predicted_cycle_days=round(avg_cycle, 1),
            days_since_last_purchase=days_since,
            recommended_quantity=past_orders[0]["quantity"],  # repeat last qty
            confidence=build_confidence_badge(item["category"], item["sku"]),
            urgency_label=build_urgency_label(days_since, avg_cycle),
        ))

    return alerts