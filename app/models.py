# models.py
from pydantic import BaseModel, Field
from typing import Literal
from enum import Enum
from datetime import date


# ════════════════════════════════════════════════════════════════
# SECTION 1: Shopping by Intent — "Intent Engine"
# ════════════════════════════════════════════════════════════════

class GoalType(str, Enum):
    HOSTING = "hosting_guests"
    BAKING_CAKE = "baking_chocolate_cake"
    POST_WORKOUT = "post_workout_recovery"
    MOVIE_NIGHT = "movie_night"
    SUDDEN_RAIN = "caught_in_rain"


class IntentRequest(BaseModel):
    goal: GoalType
    constraints: dict[str, int | str] | None = Field(
        default=None,
        description="Optional overrides, e.g. {'guest_count': 4, 'budget': 1500}"
    )
    delivery_window_minutes: int = Field(
        default=60,
        description="Max acceptable delivery time for the entire cart"
    )


class CartItem(BaseModel):
    sku: str
    name: str
    category: str
    price: float
    eta_minutes: int
    role_in_goal: str  # e.g. "primary", "complementary", "essential_tool"


class GoalCartResponse(BaseModel):
    goal: GoalType
    cart_items: list[CartItem]
    total_price: float
    max_eta_minutes: int  # the SLOWEST item — determines cart-level ETA
    fulfillment_score: float  # 0.0–1.0, how completely the goal is covered
    confidence_label: str  # human-readable, e.g. "92% match for this goal"


# ── Intent Extraction stub (free-text -> goal guess) ──────────────

class ExtractedSlot(BaseModel):
    """A single inferred attribute from the free-text input."""
    key: str    # e.g. "urgency", "event_type", "guest_count_hint"
    value: str


class ExtractedIntent(BaseModel):
    raw_text: str
    matched_goal: GoalType | None
    confidence: float  # 0.0–1.0, based on keyword overlap strength
    matched_keywords: list[str]
    slots: list[ExtractedSlot] = Field(default_factory=list)
    fallback_used: bool  # True if no goal matched and we defaulted


# ════════════════════════════════════════════════════════════════
# SECTION 2: Frictionless Shopping — "Zero-Search Checkout"
# ════════════════════════════════════════════════════════════════

class CategoryHistoryEntry(BaseModel):
    """A single SKU the user has bought before, within one category."""
    sku: str
    brand: str
    variant: str  # e.g. "Full Cream 1L", "Toned 500ml"
    price: float
    purchase_count: int  # how many times they've bought THIS exact SKU
    last_purchased_days_ago: int


class PurchaseHistory(BaseModel):
    """A user's buying pattern for one staple category."""
    user_id: str
    category: str  # e.g. "milk", "bread", "eggs"
    entries: list[CategoryHistoryEntry] = Field(default_factory=list)

    @property
    def is_known_category(self) -> bool:
        return len(self.entries) > 0


class QuickSwapItem(BaseModel):
    """A lightweight alternative chip — not the full cart item shape."""
    sku: str
    label: str  # e.g. "Switch to 500ml" or "Try Mother Dairy instead"
    price: float


class FrictionlessCheckoutResponse(BaseModel):
    user_id: str
    category: str
    predicted_primary_item: CategoryHistoryEntry
    quick_swaps: list[QuickSwapItem] = Field(
        default_factory=list,
        description="Up to 2 alternative chips (different brand/size) for one-tap swap",
    )
    source: str  # "user_history" | "platform_bestseller"
    confidence_label: str  # e.g. "Bought 8 times — your usual"


# ════════════════════════════════════════════════════════════════
# SECTION 3: Predictive & Confident — "Silent Stockout Predictor"
# ════════════════════════════════════════════════════════════════

class PurchaseRecord(BaseModel):
    """A single past order — the raw material for cadence calculation."""
    order_date: date
    quantity: int
    sku: str


class ConsumptionHistory(BaseModel):
    """
    A user's recurring-purchase profile for ONE product.

    This is the core entity the prediction engine operates on —
    everything else (alerts, confidence scores) is derived from this.
    """
    user_id: str
    sku: str
    product_name: str  # e.g. "Baby Formula 400g", "Daily BP Medicine"
    category: str      # e.g. "baby_care", "medicine", "beverages"

    past_orders: list[PurchaseRecord] = Field(
        default_factory=list,
        description="Most recent orders first — used to compute cadence",
    )

    # ── Derived/cached fields (computed once, reused by the engine) ──
    avg_cycle_days: float | None = Field(
        default=None,
        description="Average days between consecutive orders (last 3 gaps)",
    )
    last_purchase_date: date | None = None

    @property
    def days_since_last_purchase(self) -> int | None:
        if self.last_purchase_date is None:
            return None
        return (date.today() - self.last_purchase_date).days


class ConfidenceBadge(BaseModel):
    """
    The 'unsure which' solver — social-proof framing for a recommendation.

    e.g. "94% of people in your pin code bought this for fever"
    """
    score: float = Field(..., ge=0.0, le=1.0)
    label: str          # human-readable: "94% of people in 226010 bought this"
    basis: str          # what the % represents: "fever_relief_purchases_in_pincode"
    sample_size: int    # how many data points the % is based on (for credibility)


class PredictiveAlertResponse(BaseModel):
    """One proactive 'you're about to run out' card for the dashboard."""
    user_id: str
    sku: str
    product_name: str

    # ── Why this fired ──
    trigger_reason: str  # e.g. "Day 10 of your 11-day cycle"
    predicted_cycle_days: float
    days_since_last_purchase: int

    # ── What to do about it ──
    recommended_quantity: int
    confidence: ConfidenceBadge

    # ── Urgency framing for the UI ──
    urgency_label: str  # "Likely running low" | "Running low today" | "Overdue"