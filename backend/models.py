# models.py
from pydantic import BaseModel, Field
from typing import Literal
from enum import Enum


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