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
    "movie_night": {
        "required_roles": ["snacks", "beverages"],
        "items": [
            {"sku": "GRO-020", "name": "Mixed Namkeen Pack",  "category": "Grocery", "price": 150, "eta_minutes": 10, "role_in_goal": "snacks"},
            {"sku": "GRO-021", "name": "Cola 2L (Pack of 2)", "category": "Grocery", "price": 160, "eta_minutes": 10, "role_in_goal": "beverages"},
        ],
    },
    "caught_in_rain": {
        "required_roles": ["disposables"],
        "items": [
            {"sku": "HOM-030", "name": "Disposable Plates (20)", "category": "Home", "price": 99, "eta_minutes": 15, "role_in_goal": "disposables"},
            {"sku": "HOM-031", "name": "Paper Napkins",          "category": "Home", "price": 49, "eta_minutes": 15, "role_in_goal": "disposables"},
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


# ════════════════════════════════════════════════════════════════
# SECTION 4: Product Catalog — browsable storefront data
# ════════════════════════════════════════════════════════════════

CATEGORIES: list[dict] = [
    {"id": "milk", "emoji": "🥛", "name": "Milk", "filter_tags": ["dairy", "Grocery"]},
    {"id": "bread", "emoji": "🍞", "name": "Bread", "filter_tags": ["bakery", "Grocery"]},
    {"id": "eggs", "emoji": "🥚", "name": "Eggs", "filter_tags": ["protein", "Grocery"]},
    {"id": "atta", "emoji": "🌾", "name": "Atta", "filter_tags": ["baking", "Grocery"]},
    {"id": "dal", "emoji": "🍛", "name": "Dal", "filter_tags": ["Grocery"]},
    {"id": "oil", "emoji": "🫙", "name": "Oil", "filter_tags": ["Grocery"]},
    {"id": "rice", "emoji": "🍚", "name": "Rice", "filter_tags": ["Grocery"]},
    {"id": "tea", "emoji": "🍵", "name": "Tea", "filter_tags": ["beverages", "Grocery"]},
    {"id": "coffee", "emoji": "☕", "name": "Coffee", "filter_tags": ["beverages", "Grocery"]},
    {"id": "biscuits", "emoji": "🍪", "name": "Biscuits", "filter_tags": ["snacks", "Grocery"]},
    {"id": "fruits", "emoji": "🍎", "name": "Fruits", "filter_tags": ["Grocery"]},
    {"id": "veggies", "emoji": "🥦", "name": "Veggies", "filter_tags": ["Grocery"]},
    {"id": "snacks", "emoji": "🍟", "name": "Snacks", "filter_tags": ["snacks", "Grocery"]},
    {"id": "drinks", "emoji": "🥤", "name": "Drinks", "filter_tags": ["beverages", "Grocery"]},
    {"id": "baby", "emoji": "👶", "name": "Baby", "filter_tags": ["Baby"]},
    {"id": "health", "emoji": "💊", "name": "Health", "filter_tags": ["Health"]},
]

PRODUCT_CATALOG: list[dict] = [
    {"sku": "MLK-AML-FC-1L", "name": "Amul Full Cream Milk 1L", "emoji": "🥛", "category": "Grocery", "price": 68, "mrp": 72, "rating": 4.7, "reviews": 4823, "eta_minutes": 12, "role": "dairy"},
    {"sku": "MLK-AML-TN-1L", "name": "Amul Toned Milk 1L", "emoji": "🥛", "category": "Grocery", "price": 60, "mrp": 65, "rating": 4.5, "reviews": 2100, "eta_minutes": 12, "role": "dairy"},
    {"sku": "BRD-MOD-WHT-400", "name": "Modern White Bread 400g", "emoji": "🍞", "category": "Grocery", "price": 45, "mrp": 50, "rating": 4.4, "reviews": 1780, "eta_minutes": 14, "role": "bakery"},
    {"sku": "EGG-FRM-W12", "name": "Farm Fresh White Eggs 12-pack", "emoji": "🥚", "category": "Grocery", "price": 90, "mrp": 95, "rating": 4.6, "reviews": 3210, "eta_minutes": 10, "role": "protein"},
    {"sku": "GRO-001", "name": "Hershey Cocoa Powder 200g", "emoji": "🍫", "category": "Grocery", "price": 180, "mrp": 199, "rating": 4.8, "reviews": 980, "eta_minutes": 12, "role": "baking"},
    {"sku": "GRO-002", "name": "All-Purpose Flour 1kg", "emoji": "🌾", "category": "Grocery", "price": 90, "mrp": 99, "rating": 4.3, "reviews": 560, "eta_minutes": 12, "role": "baking"},
    {"sku": "GRO-003", "name": "Baking Powder 100g", "emoji": "🧁", "category": "Grocery", "price": 45, "mrp": 49, "rating": 4.5, "reviews": 430, "eta_minutes": 12, "role": "baking"},
    {"sku": "GRO-004", "name": "Eggs 6-pack", "emoji": "🥚", "category": "Grocery", "price": 72, "mrp": 78, "rating": 4.6, "reviews": 1200, "eta_minutes": 12, "role": "protein"},
    {"sku": "GRO-020", "name": "Mixed Namkeen Pack 500g", "emoji": "🍿", "category": "Grocery", "price": 150, "mrp": 175, "rating": 4.4, "reviews": 890, "eta_minutes": 10, "role": "snacks"},
    {"sku": "GRO-021", "name": "Cola 2L Pack of 2", "emoji": "🥤", "category": "Grocery", "price": 160, "mrp": 180, "rating": 4.2, "reviews": 670, "eta_minutes": 10, "role": "beverages"},
    {"sku": "GRO-022", "name": "Coconut Water 4-pack", "emoji": "🥥", "category": "Grocery", "price": 180, "mrp": 199, "rating": 4.7, "reviews": 1340, "eta_minutes": 10, "role": "hydration"},
    {"sku": "GRO-COFFEE-200", "name": "Bru Instant Coffee 200g", "emoji": "☕", "category": "Grocery", "price": 280, "mrp": 310, "rating": 4.6, "reviews": 5600, "eta_minutes": 18, "role": "beverages"},
    {"sku": "KIT-010", "name": "Non-stick Cake Pan 8in", "emoji": "🍳", "category": "Kitchenware", "price": 449, "mrp": 599, "rating": 4.5, "reviews": 780, "eta_minutes": 45, "role": "bakeware"},
    {"sku": "KIT-011", "name": "Hand Mixer Electric", "emoji": "🍴", "category": "Appliances", "price": 1299, "mrp": 1799, "rating": 4.3, "reviews": 450, "eta_minutes": 90, "role": "tool"},
    {"sku": "HOM-030", "name": "Disposable Plates 20-pack", "emoji": "🍽️", "category": "Home", "price": 99, "mrp": 120, "rating": 4.1, "reviews": 340, "eta_minutes": 15, "role": "disposables"},
    {"sku": "HOM-031", "name": "Paper Napkins 100-pack", "emoji": "🧻", "category": "Home", "price": 49, "mrp": 60, "rating": 4.2, "reviews": 520, "eta_minutes": 15, "role": "disposables"},
    {"sku": "HEA-040", "name": "Whey Protein Sachet 35g", "emoji": "💪", "category": "Health", "price": 199, "mrp": 250, "rating": 4.5, "reviews": 2100, "eta_minutes": 18, "role": "protein"},
    {"sku": "HEA-041", "name": "Volini Pain Relief Spray", "emoji": "🩹", "category": "Health", "price": 220, "mrp": 260, "rating": 4.4, "reviews": 1560, "eta_minutes": 18, "role": "relief"},
    {"sku": "MED-BP-30", "name": "BP Tablets 30-strip", "emoji": "💊", "category": "Health", "price": 180, "mrp": 200, "rating": 4.8, "reviews": 920, "eta_minutes": 22, "role": "medicine"},
    {"sku": "BBY-FORM-400", "name": "Baby Formula 400g", "emoji": "🍼", "category": "Baby", "price": 650, "mrp": 720, "rating": 4.9, "reviews": 3400, "eta_minutes": 20, "role": "formula"},
]

DEALS: list[dict] = [
    {
        "id": "deal-baking",
        "title": "Baking Essentials Combo",
        "tag": "Baking Starter",
        "items_preview": ["🍫", "🌾", "🧁", "🥚"],
        "price": 387,
        "mrp": 520,
        "skus": ["GRO-001", "GRO-002", "GRO-003", "GRO-004"],
    },
    {
        "id": "deal-party",
        "title": "Party Ready Pack",
        "tag": "Party Bundle",
        "items_preview": ["🍿", "🥤", "🍽️", "🧻"],
        "price": 458,
        "mrp": 615,
        "skus": ["GRO-020", "GRO-021", "HOM-030", "HOM-031"],
    },
    {
        "id": "deal-gym",
        "title": "Gym Warrior Kit",
        "tag": "Recovery Pack",
        "items_preview": ["💪", "🥥", "🩹"],
        "price": 579,
        "mrp": 709,
        "skus": ["HEA-040", "GRO-022", "HEA-041"],
    },
    {
        "id": "deal-morning",
        "title": "Morning Essentials",
        "tag": "Breakfast Combo",
        "items_preview": ["🥛", "🍞", "🥚", "☕"],
        "price": 463,
        "mrp": 572,
        "skus": ["MLK-AML-FC-1L", "BRD-MOD-WHT-400", "EGG-FRM-W12", "GRO-COFFEE-200"],
    },
]

GOAL_META: dict[str, dict] = {
    "baking_chocolate_cake": {"label": "Bake a Chocolate Cake", "icon": "🎂", "chip_label": "🎂 Bake a Cake"},
    "hosting_guests": {"label": "Hosting Guests", "icon": "🥳", "chip_label": "🥳 Host Guests"},
    "post_workout_recovery": {"label": "Post Workout Recovery", "icon": "💪", "chip_label": "💪 Post Workout"},
    "movie_night": {"label": "Movie Night", "icon": "🎬", "chip_label": "🎬 Movie Night"},
    "caught_in_rain": {"label": "Caught in Rain", "icon": "🌧", "chip_label": "🌧 Caught in Rain"},
}

FRICTIONLESS_CATEGORIES: list[str] = ["milk", "bread", "eggs"]
DEMO_USERS: list[dict] = [
    {"id": "user_101", "label": "User 101 (regular)", "description": "Has purchase history"},
    {"id": "user_102", "label": "User 102 (new)", "description": "No purchase history"},
]