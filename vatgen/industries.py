"""Market shape. All shares and amounts are placeholders until calibrated
against public UAE figures (open question for the data owner).

Business-to-business trade only: consumers are out of scope, so there is no
retail industry and returns contain only invoiced B2B trade.

Goods under the UAE domestic reverse charge (electronic devices bought for
resale, gold and diamonds) are left out of the pilot on purpose.
"""

# category: (goods or service, typical line amount in AED)
CATEGORIES = {
    "raw_materials": ("goods", 18000),
    "building_materials": ("goods", 7000),
    "manufactured_goods": ("goods", 9000),
    "general_goods": ("goods", 3000),
    "food_products": ("goods", 2500),
    "construction_services": ("service", 35000),
    "professional_services": ("service", 12000),
    "it_services": ("service", 9000),
    "logistics_services": ("service", 4000),
    "equipment_rental": ("service", 8000),
    "cleaning_maintenance": ("service", 3500),
    "hospitality_services": ("service", 2500),
}

# industry: (share of companies, categories it sells, categories it buys)
INDUSTRIES = {
    "construction": (0.10, ["construction_services"],
                     ["building_materials", "equipment_rental", "professional_services", "logistics_services"]),
    "building_materials_trading": (0.07, ["building_materials"],
                                   ["raw_materials", "manufactured_goods", "logistics_services"]),
    "manufacturing": (0.09, ["manufactured_goods"],
                      ["raw_materials", "logistics_services", "equipment_rental", "it_services"]),
    "raw_materials_trading": (0.05, ["raw_materials"], ["logistics_services"]),
    "general_trading": (0.19, ["general_goods"],
                        ["manufactured_goods", "general_goods", "logistics_services"]),
    "food_distribution": (0.08, ["food_products"], ["food_products", "logistics_services"]),
    "it_services": (0.07, ["it_services"], ["professional_services", "general_goods"]),
    "professional_services": (0.10, ["professional_services"],
                              ["it_services", "general_goods", "cleaning_maintenance"]),
    "logistics": (0.08, ["logistics_services"],
                  ["equipment_rental", "general_goods", "cleaning_maintenance"]),
    "hospitality": (0.07, ["hospitality_services"],
                    ["food_products", "cleaning_maintenance", "general_goods"]),
    "facilities_management": (0.06, ["cleaning_maintenance"], ["general_goods", "equipment_rental"]),
    "equipment_rental": (0.04, ["equipment_rental"], ["manufactured_goods", "logistics_services"]),
}

EMIRATES = {
    "Dubai": 0.45, "Abu Dhabi": 0.25, "Sharjah": 0.15, "Ajman": 0.07,
    "Ras Al Khaimah": 0.05, "Fujairah": 0.02, "Umm Al Quwain": 0.01,
}

# Trade volume multiplier by quarter of the year (placeholder).
SEASONALITY = {1: 0.95, 2: 1.00, 3: 0.85, 4: 1.20}
