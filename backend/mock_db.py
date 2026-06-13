# mock_db.py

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