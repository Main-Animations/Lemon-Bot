import os
from dotenv import load_dotenv

# Try parent dir first (local), then current dir (Glitch)
parent_env = os.path.join(os.path.dirname(__file__), "..", ".env")
local_env = os.path.join(os.path.dirname(__file__), ".env")
if os.path.exists(parent_env):
    load_dotenv(parent_env)
elif os.path.exists(local_env):
    load_dotenv(local_env)
else:
    load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = os.getenv("DB_NAME", "lemonbot")

PREFIX = "L!"
COLOR = 0xF5E642
SUCCESS_COLOR = 0x4CAF50
ERROR_COLOR = 0xFF5252
INFO_COLOR = 0x3498DB
WARNING_COLOR = 0xFFA500

ECONOMY = {
    "daily_reward": 500,
    "weekly_reward": 5000,
    "bank_tiers": [
        {"limit": 10000, "cost": 0},
        {"limit": 50000, "cost": 2000},
        {"limit": 200000, "cost": 10000},
        {"limit": 1000000, "cost": 50000},
        {"limit": 5000000, "cost": 250000},
    ],
    "tax_rate": 0.1,
    "factory_tax_threshold": 500000,
    "factory_tax_per_worker": 500,
}

CRIME_CD = {
    "rob": 1800,
    "bankheist": 3600,
    "crime": 2700,
    "smuggle": 3600,
}

EARNING_CD = {
    "fish": 900,
    "mine": 1200,
    "hunt": 1200,
    "dig": 600,
    "scavenge": 600,
    "beg": 300,
    "squeeze": 120,
    "explore": 1200,
}

JOBS = [
    {"name": "Farmer", "min_pay": 100, "max_pay": 250, "tier": "common"},
    {"name": "Vendor", "min_pay": 200, "max_pay": 400, "tier": "common"},
    {"name": "Chef", "min_pay": 300, "max_pay": 550, "tier": "uncommon"},
    {"name": "Trader", "min_pay": 400, "max_pay": 700, "tier": "uncommon"},
    {"name": "Scientist", "min_pay": 600, "max_pay": 1000, "tier": "rare", "apply_chance": 0.2},
    {"name": "Tycoon", "min_pay": 900, "max_pay": 1500, "tier": "best", "apply_chance": 0.1},
]

SKILLS = {
    "crime_success": {"max": 5, "bonus": 0.04},
    "work_income": {"max": 5, "bonus": 0.08},
    "gamble_luck": {"max": 5, "bonus": 0.02},
    "pet_bond": {"max": 5, "bonus": 0.10},
    "farm_yield": {"max": 5, "bonus": 0.10},
    "factory_speed": {"max": 5, "bonus": 0.10},
}

GACHA = {
    "cost": 500,
    "max_characters": 25,
    "max_bonus": 2.0,
    "rarities": {
        "common": {"chance": 0.7, "multiplier": 1},
        "rare": {"chance": 0.25, "multiplier": 1.5},
        "legendary": {"chance": 0.05, "multiplier": 3},
    },
}

PETS = {
    "max_pets": 15,
    "food": {
        "lemon_treat": {"cost": 100, "hunger": 20},
        "citrus_snack": {"cost": 250, "hunger": 40},
        "golden_feast": {"cost": 500, "hunger": 80},
        "xp_treat": {"cost": 300, "hunger": 30, "xp": 50},
    },
}

FACTORY = {
    "worker": {"cost": 2000, "rate": 10},
    "manager": {"cost": 5000, "rate": 25, "max": 5},
    "technician": {"cost": 3000, "tax_reduction": 0.5, "max": 5},
    "warehouse": {"cost": 50000, "tiers": [8, 10, 12]},
    "lab": {"cost": 75000, "bonus_per_level": 2, "max_level": 3},
    "marketing": {"cost": 10000, "boost": 0.5},
}

REBIRTH = {"required_level": 50, "required_total": 1000000, "permanent_bonus": 0.10}
PRESTIGE = {"required_level": 20}

CASINO_GAMES = {
    "gamble": "50/50 coin flip",
    "slots": "5-tier slot machine",
    "blackjack": "interactive blackjack",
    "cf": "coinflip vs bot",
    "rps": "rock paper scissors",
    "dice": "roll higher than bot",
    "roulette": "bet on number/color",
}

PC_COMPONENTS = {
    "cpu": [
        {"id": 1, "name": "Lemon i3", "tier": 1, "cost": 500, "performance": 5},
        {"id": 2, "name": "Lemon i5", "tier": 2, "cost": 2000, "performance": 15},
        {"id": 3, "name": "Lemon i7", "tier": 3, "cost": 8000, "performance": 35},
        {"id": 4, "name": "Lemon i9", "tier": 4, "cost": 25000, "performance": 70},
        {"id": 5, "name": "Lemon Ultra", "tier": 5, "cost": 100000, "performance": 150},
    ],
    "gpu": [
        {"id": 1, "name": "Citrus GT 1030", "tier": 1, "cost": 800, "performance": 5},
        {"id": 2, "name": "Citrus RTX 3050", "tier": 2, "cost": 3000, "performance": 20},
        {"id": 3, "name": "Citrus RTX 3070", "tier": 3, "cost": 10000, "performance": 45},
        {"id": 4, "name": "Citrus RTX 4090", "tier": 4, "cost": 40000, "performance": 90},
        {"id": 5, "name": "Prism RTX 9999", "tier": 5, "cost": 150000, "performance": 200},
    ],
    "ram": [
        {"id": 1, "name": "8GB DDR4", "tier": 1, "cost": 300, "performance": 3},
        {"id": 2, "name": "16GB DDR4", "tier": 2, "cost": 800, "performance": 8},
        {"id": 3, "name": "32GB DDR5", "tier": 3, "cost": 3000, "performance": 20},
        {"id": 4, "name": "64GB DDR5", "tier": 4, "cost": 12000, "performance": 40},
    ],
    "storage": [
        {"id": 1, "name": "256GB SSD", "tier": 1, "cost": 200, "performance": 2},
        {"id": 2, "name": "512GB SSD", "tier": 2, "cost": 600, "performance": 5},
        {"id": 3, "name": "1TB NVMe", "tier": 3, "cost": 2000, "performance": 12},
        {"id": 4, "name": "2TB NVMe", "tier": 4, "cost": 6000, "performance": 25},
    ],
    "cooling": [
        {"id": 1, "name": "Stock Cooler", "tier": 1, "cost": 0, "heat_reduction": 0},
        {"id": 2, "name": "Air Cooler", "tier": 2, "cost": 500, "heat_reduction": 10},
        {"id": 3, "name": "AIO Liquid", "tier": 3, "cost": 3000, "heat_reduction": 25},
        {"id": 4, "name": "Custom Loop", "tier": 4, "cost": 15000, "heat_reduction": 50},
    ],
    "case": [
        {"id": 1, "name": "Basic Box", "tier": 1, "cost": 100, "performance": 0},
        {"id": 2, "name": " airflow", "tier": 2, "cost": 500, "performance": 2},
        {"id": 3, "name": "RGB Tower", "tier": 3, "cost": 2000, "performance": 5},
    ],
}

GAMES = [
    {"id": "lemon_quest", "name": "Lemon Quest", "reward_min": 100, "reward_max": 500, "cd": 1800, "perf_req": 0},
    {"id": "citrus_shooter", "name": "Citrus Shooter", "reward_min": 300, "reward_max": 1200, "cd": 2700, "perf_req": 20},
    {"id": "golden_miner", "name": "Golden Miner", "reward_min": 800, "reward_max": 3000, "cd": 3600, "perf_req": 50},
    {"id": "prism_worlds", "name": "Prism Worlds", "reward_min": 2000, "reward_max": 8000, "cd": 7200, "perf_req": 100},
]

SOCIAL_PLATFORMS = {
    "lemontok": {"categories": ["gaming", "memes", "lifestyle", "music", "tech", "gambling", "farming", "drama", "cooking", "sports"]},
    "lemongram": {"post_types": ["flex", "outfit", "food", "travel", "selfie", "aesthetic"]},
    "lemontube": {"video_types": ["gaming", "vlog", "tutorial", "compilation", "review"]},
    "lemontwitch": {},
    "lemonx": {},
}

SHOP_ITEMS = {
    "seeds": [
        {"id": "lemon_seed", "name": "Lemon Seed", "cost": 50, "desc": "Plant for passive income"},
        {"id": "golden_seed", "name": "Golden Seed", "cost": 500, "desc": "High yield crop"},
    ],
    "tools": [
        {"id": "fishing_rod", "name": "Fishing Rod", "cost": 200, "desc": "Better fish rewards"},
        {"id": "pickaxe", "name": "Pickaxe", "cost": 200, "desc": "Better mining rewards"},
        {"id": "hunting_bow", "name": "Hunting Bow", "cost": 200, "desc": "Better hunting rewards"},
        {"id": "shovel", "name": "Shovel", "cost": 200, "desc": "Better digging rewards"},
        {"id": "bank_drill", "name": "Bank Drill", "cost": 8000, "desc": "Required for bank heists"},
    ],
    "boosts": [
        {"id": "xp_boost", "name": "XP Boost", "cost": 1000, "desc": "2x XP for 30min"},
        {"id": "luck_boost", "name": "Luck Boost", "cost": 1500, "desc": "+20% luck for 30min"},
    ],
    "food": [
        {"id": "lemon_treat", "name": "Lemon Treat", "cost": 100, "desc": "Restores 20% pet hunger"},
        {"id": "citrus_snack", "name": "Citrus Snack", "cost": 250, "desc": "Restores 40% pet hunger"},
        {"id": "golden_feast", "name": "Golden Feast", "cost": 500, "desc": "Restores 80% pet hunger"},
        {"id": "xp_treat", "name": "XP Treat", "cost": 300, "desc": "Restores 30% + gives pet 50 XP"},
    ],
    "eggs": [
        {"id": "common_egg", "name": "Common Egg", "cost": 200, "desc": "Hatch a common pet"},
        {"id": "rare_egg", "name": "Rare Egg", "cost": 1000, "desc": "Hatch a rare pet"},
        {"id": "epic_egg", "name": "Epic Egg", "cost": 5000, "desc": "Hatch an epic pet"},
        {"id": "legendary_egg", "name": "Legendary Egg", "cost": 20000, "desc": "Hatch a legendary pet"},
    ],
    "black_market": [
        {"id": "fake_id", "name": "Fake ID", "cost": 3000, "desc": "Remove 1 wanted star"},
        {"id": "getaway_car", "name": "Getaway Car", "cost": 5000, "desc": "Auto-escape on failed crime"},
        {"id": "burner_phone", "name": "Burner Phone", "cost": 4000, "desc": "Lower bribe fail chance"},
    ],
}

BATTLEPASS_TIERS = {
    1: {"reward": 500, "desc": "500 Lemons"},
    2: {"reward": "common_egg", "desc": "Common Egg"},
    3: {"reward": 1000, "desc": "1,000 Lemons"},
    5: {"reward": "rare_egg", "desc": "Rare Egg"},
    7: {"reward": 2500, "desc": "2,500 Lemons"},
    10: {"reward": "xp_boost", "desc": "XP Boost"},
    12: {"reward": 5000, "desc": "5,000 Lemons"},
    15: {"reward": "epic_egg", "desc": "Epic Egg"},
    18: {"reward": 10000, "desc": "10,000 Lemons"},
    20: {"reward": "legendary_egg", "desc": "Legendary Egg"},
    25: {"reward": 25000, "desc": "25,000 Lemons"},
    30: {"reward": 50000, "desc": "50,000 Lemons"},
}
