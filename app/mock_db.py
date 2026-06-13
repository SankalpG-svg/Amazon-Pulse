# mock_db.py

# ════════════════════════════════════════════════════════════════
# SECTION 1: Shopping by Intent — Goal Clusters
# ════════════════════════════════════════════════════════════════

GOAL_CLUSTERS: dict[str, dict] = {
    "baking_chocolate_cake": {
        "required_roles": ["primary_ingredient", "binding_agent", "leavening", "bakeware"],
        "items": [
            {"sku": "GRO-001", "name": "Cocoa Powder 200g",      "category": "Grocery",   "price": 180,  "eta_minutes": 12, "role_in_goal": "primary_ingredient"},
            {"sku": "GRO-002", "name": "All-Purpose Flour 1kg",  "category": "Grocery",   "price": 90,   "eta_minutes": 12, "role_in_goal": "binding_agent"},
            {"sku": "GRO-003", "name": "Baking Powder 100g",     "category": "Grocery",   "price": 45,   "eta_minutes": 12, "role_in_goal": "leavening"},
            {"sku": "GRO-004", "name": "Eggs (6-pack)",          "category": "Grocery",   "price": 72,   "eta_minutes": 12, "role_in_goal": "binding_agent"},
            {"sku": "KIT-010", "name": "Non-stick Cake Pan 8in", "category": "Kitchenware","price": 449, "eta_minutes": 45, "role_in_goal": "bakeware"},
            {"sku": "KIT-011", "name": "Hand Mixer",             "category": "Appliances","price": 1299,"eta_minutes": 90, "role_in_goal": "tool_optional"},
        ],
    },
    "hosting_guests": {
        "required_roles": ["snacks", "beverages", "disposables"],
        "items": [
            {"sku": "GRO-020", "name": "Mixed Namkeen Pack",     "category": "Grocery", "price": 150, "eta_minutes": 10, "role_in_goal": "snacks"},
            {"sku": "GRO-021", "name": "Cola 2L (Pack of 2)",    "category": "Grocery", "price": 160, "eta_minutes": 10, "role_in_goal": "beverages"},
            {"sku": "HOM-030", "name": "Disposable Plates (20)", "category": "Home",    "price": 99,  "eta_minutes": 15, "role_in_goal": "disposables"},
            {"sku": "HOM-031", "name": "Paper Napkins",          "category": "Home",    "price": 49,  "eta_minutes": 15, "role_in_goal": "disposables"},
        ],
    },
    "post_workout_recovery": {
        "required_roles": ["protein", "hydration", "relief"],
        "items": [
            {"sku": "HEA-040", "name": "Whey Protein Sachet",    "category": "Health", "price": 199, "eta_minutes": 18, "role_in_goal": "protein"},
            {"sku": "GRO-022", "name": "Coconut Water (4-pack)", "category": "Grocery","price": 180, "eta_minutes": 10, "role_in_goal": "hydration"},
            {"sku": "HEA-041", "name": "Pain Relief Spray",      "category": "Health", "price": 220, "eta_minutes": 18, "role_in_goal": "relief"},
        ],
    },
}


# ── Keyword map for /intent/extract stub ──────────────────────────
# Maps GOAL_CLUSTERS keys -> list of free-text trigger words.
# This is the "fake NLP" layer: simple substring matching today,
# replaced by LLM entity extraction in production (see Phase 3).
GOAL_KEYWORDS: dict[str, list[str]] = {
    "baking_chocolate_cake": ["cake", "bake", "baking", "chocolate", "dessert", "frosting"],
    "hosting_guests":        ["guests", "party", "hosting", "host", "friends coming", "visitors"],
    "post_workout_recovery": ["workout", "gym", "exercise", "protein", "recovery", "post-workout"],
    "movie_night":           ["movie", "film", "netflix", "movie night", "popcorn"],
    "caught_in_rain":        ["rain", "raining", "wet", "umbrella", "monsoon"],
}

# Slot-extraction keywords: maps a slot KEY -> {trigger phrase: slot value}
# Stubbed version of what an LLM would extract as structured entities.
SLOT_KEYWORDS: dict[str, dict[str, str]] = {
    "urgency": {
        "tonight": "tonight",
        "now": "immediate",
        "right now": "immediate",
        "asap": "immediate",
        "tomorrow": "tomorrow",
    },
    "event_type": {
        "birthday": "birthday",
        "anniversary": "anniversary",
        "surprise": "surprise_event",
    },
}


# ════════════════════════════════════════════════════════════════
# SECTION 2: Frictionless Shopping — User History
# ════════════════════════════════════════════════════════════════

# Per-user purchase history, keyed by user_id -> category
USER_HISTORY: dict[str, dict[str, list[dict]]] = {
    "user_101": {
        "milk": [
            {"sku": "MLK-AML-FC-1L", "brand": "Amul",       "variant": "Full Cream 1L",  "price": 68,  "purchase_count": 14, "last_purchased_days_ago": 1},
            {"sku": "MLK-AML-TN-1L", "brand": "Amul",       "variant": "Toned 1L",       "price": 60,  "purchase_count": 2,  "last_purchased_days_ago": 20},
            {"sku": "MLK-MDY-FC-500", "brand": "Mother Dairy","variant": "Full Cream 500ml","price": 36, "purchase_count": 1, "last_purchased_days_ago": 45},
        ],
        "bread": [
            {"sku": "BRD-MOD-WHT-400", "brand": "Modern", "variant": "White 400g", "price": 45, "purchase_count": 6, "last_purchased_days_ago": 2},
        ],
        # "eggs" deliberately absent — user_101 has never bought eggs
    },
    "user_102": {
        # New user — empty history entirely
    },
}

# Platform-wide fallback: best-seller per category, used when
# a user has no history (new user OR new category for them)
PLATFORM_BESTSELLERS: dict[str, dict] = {
    "milk": {"sku": "MLK-AML-FC-1L", "brand": "Amul",        "variant": "Full Cream 1L", "price": 68, "purchase_count": 0, "last_purchased_days_ago": 0},
    "bread": {"sku": "BRD-BRT-WHT-400", "brand": "Britannia", "variant": "White 400g",    "price": 50, "purchase_count": 0, "last_purchased_days_ago": 0},
    "eggs":  {"sku": "EGG-FRM-W12",     "brand": "Farm Fresh", "variant": "White 12-pack", "price": 90, "purchase_count": 0, "last_purchased_days_ago": 0},
}


# ════════════════════════════════════════════════════════════════
# SECTION 3: Predictive & Confident — Consumption History
# ════════════════════════════════════════════════════════════════

from datetime import date, timedelta

# Helper to generate relative dates for realistic-looking history
_TODAY = date.today()

def _days_ago(n: int) -> date:
    return _TODAY - timedelta(days=n)


# Per-user recurring purchase profiles
CONSUMPTION_HISTORY: dict[str, list[dict]] = {
    "user_101": [
        {
            "sku": "BBY-FORM-400",
            "product_name": "Baby Formula 400g",
            "category": "baby_care",
            "past_orders": [
                {"order_date": _days_ago(1),  "quantity": 1, "sku": "BBY-FORM-400"},
                {"order_date": _days_ago(12), "quantity": 1, "sku": "BBY-FORM-400"},
                {"order_date": _days_ago(23), "quantity": 1, "sku": "BBY-FORM-400"},
            ],
            # cycle ≈ 11 days. last bought 1 day ago -> NOT due yet (tests "no alert" path)
        },
        {
            "sku": "MED-BP-30",
            "product_name": "Blood Pressure Tablets (30-strip)",
            "category": "medicine",
            "past_orders": [
                {"order_date": _days_ago(29), "quantity": 1, "sku": "MED-BP-30"},
                {"order_date": _days_ago(59), "quantity": 1, "sku": "MED-BP-30"},
                {"order_date": _days_ago(89), "quantity": 1, "sku": "MED-BP-30"},
            ],
            # cycle = 30 days. last bought 29 days ago -> due TODAY (tests "alert fires" path)
        },
        {
            "sku": "GRO-COFFEE-200",
            "product_name": "Instant Coffee 200g",
            "category": "beverages",
            "past_orders": [
                {"order_date": _days_ago(2), "quantity": 1, "sku": "GRO-COFFEE-200"},
            ],
            # only 1 past order -> can't compute a cycle (tests "insufficient data" path)
        },
    ],
    "user_102": [],  # no recurring history at all (tests "empty" path)
}


# ── Aggregate social-proof data for ConfidenceBadge ──────────────
# Keyed by category in this mock; in production this would be
# keyed by (category, pincode).
# Represents: "of people who reordered this category, X% chose this SKU"
AREA_CONFIDENCE_DATA: dict[str, dict] = {
    "baby_care": {
        "pincode": "226010",
        "top_sku": "BBY-FORM-400",
        "score": 0.94,
        "sample_size": 1280,
        "basis": "baby_formula_reorders_in_pincode",
    },
    "medicine": {
        "pincode": "226010",
        "top_sku": "MED-BP-30",
        "score": 0.88,
        "sample_size": 640,
        "basis": "bp_medicine_reorders_in_pincode",
    },
    "beverages": {
        "pincode": "226010",
        "top_sku": "GRO-COFFEE-200",
        "score": 0.76,
        "sample_size": 2150,
        "basis": "coffee_reorders_in_pincode",
    },
}