from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/v1/checkout", tags=["Checkout"])


class CheckoutItem(BaseModel):
    sku: str
    name: str
    price: float
    quantity: int = Field(ge=1)


class CheckoutRequest(BaseModel):
    user_id: str = "user_101"
    items: list[CheckoutItem]
    delivery_pincode: str = "560001"


class CheckoutResponse(BaseModel):
    order_id: str
    status: str
    total: float
    estimated_delivery_minutes: int
    message: str
    placed_at: str


@router.post("/place-order", response_model=CheckoutResponse)
async def place_order(request: CheckoutRequest) -> CheckoutResponse:
    total = sum(item.price * item.quantity for item in request.items)
    max_eta = 22 if request.items else 15

    return CheckoutResponse(
        order_id=f"PULSE-{uuid4().hex[:8].upper()}",
        status="confirmed",
        total=round(total, 2),
        estimated_delivery_minutes=max_eta,
        message=f"Order confirmed for pincode {request.delivery_pincode}. Your essentials are on the way!",
        placed_at=datetime.now(timezone.utc).isoformat(),
    )
