# main.py
from fastapi import FastAPI, HTTPException
from models import IntentRequest, GoalCartResponse, CartItem
from mock_db import GOAL_CLUSTERS

app = FastAPI(title="Amazon Pulse - Intent Engine")


def calculate_fulfillment_score(items: list[dict], required_roles: list[str]) -> float:
    """
    Fulfillment Completeness: what fraction of the goal's required
    'slots' (roles) are covered by at least one item in the cart?
    """
    covered_roles = {item["role_in_goal"] for item in items}
    essential_roles = set(required_roles)
    matched = essential_roles & covered_roles
    return round(len(matched) / len(essential_roles), 2) if essential_roles else 1.0


def calculate_velocity_penalty(items: list[dict], window: int) -> tuple[int, float]:
    """
    Delivery Velocity: cart ETA = slowest item.
    Returns (max_eta, penalty) where penalty shrinks the confidence
    score if the cart busts the user's delivery window.
    """
    max_eta = max((item["eta_minutes"] for item in items), default=0)
    if max_eta <= window:
        return max_eta, 1.0
    # Linear penalty: every minute over the window costs 1% confidence,
    # floored at 0.5 so a slow-but-complete cart still surfaces.
    overshoot = max_eta - window
    penalty = max(0.5, 1.0 - (overshoot * 0.01))
    return max_eta, round(penalty, 2)


def select_cart_items(
    goal_data: dict,
    required_roles: list[str],
    window: int,
    constraints: dict | None,
) -> list[dict]:
    """
    Core selection heuristic:
    1. For each required role, pick the FASTEST item that fills it.
    2. Add 'tool_optional' / bonus-role items only if they fit the
       remaining time budget — they're upsell, not blockers.
    """
    items = goal_data["items"]
    selected: list[dict] = []

    # Step 1 — fill every essential role with its fastest option
    for role in required_roles:
        candidates = [i for i in items if i["role_in_goal"] == role]
        if not candidates:
            continue
        best = min(candidates, key=lambda x: x["eta_minutes"])
        selected.append(best)

    # Step 2 — opportunistically add non-essential items that don't
    # blow the delivery window (e.g. the hand mixer, if time allows)
    essential_skus = {i["sku"] for i in selected}
    for item in items:
        if item["sku"] in essential_skus:
            continue
        if item["role_in_goal"] not in required_roles:
            if item["eta_minutes"] <= window:
                selected.append(item)

    # Step 3 — apply optional constraints (e.g. budget cap)
    if constraints and "budget" in constraints:
        budget = float(constraints["budget"])
        # Drop cheapest-priority bonus items first if over budget,
        # but NEVER drop an essential-role item.
        selected.sort(key=lambda x: (x["role_in_goal"] in required_roles, -x["price"]))
        running_total = sum(i["price"] for i in selected)
        while running_total > budget:
            removable = [i for i in selected if i["role_in_goal"] not in required_roles]
            if not removable:
                break
            drop = removable[0]
            selected.remove(drop)
            running_total -= drop["price"]

    return selected


@app.post("/api/v1/intent/resolve", response_model=GoalCartResponse)
async def resolve_intent(request: IntentRequest) -> GoalCartResponse:
    goal_key = request.goal.value
    goal_data = GOAL_CLUSTERS.get(goal_key)

    if not goal_data:
        raise HTTPException(status_code=404, detail=f"No goal cluster defined for '{goal_key}'")

    required_roles = goal_data["required_roles"]
    selected_items = select_cart_items(
        goal_data, required_roles, request.delivery_window_minutes, request.constraints
    )

    fulfillment = calculate_fulfillment_score(selected_items, required_roles)
    max_eta, velocity_penalty = calculate_velocity_penalty(selected_items, request.delivery_window_minutes)

    # Final confidence = how complete the cart is * how well it hits the time window
    confidence = round(fulfillment * velocity_penalty, 2)

    return GoalCartResponse(
        goal=request.goal,
        cart_items=[CartItem(**item) for item in selected_items],
        total_price=sum(i["price"] for i in selected_items),
        max_eta_minutes=max_eta,
        fulfillment_score=fulfillment,
        confidence_label=f"{int(confidence * 100)}% match for this goal",
    )