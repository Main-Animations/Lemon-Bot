import random
import time
import math
import config


def add_xp(user, amount):
    user["xp"] += amount
    xp_needed = user["level"] * 100
    while user["xp"] >= xp_needed:
        user["xp"] -= xp_needed
        user["level"] += 1
        xp_needed = user["level"] * 100
    return user


def add_lemons(user, amount):
    user["wallet"] += amount
    user["total_earned"] += amount
    return user


def remove_lemons(user, amount):
    if user["wallet"] < amount:
        return False
    user["wallet"] -= amount
    return True


def format_number(num):
    if num >= 1e9:
        return f"{num / 1e9:.1f}B"
    if num >= 1e6:
        return f"{num / 1e6:.1f}M"
    if num >= 1e3:
        return f"{num / 1e3:.1f}K"
    return str(num)


def format_time(seconds):
    d = int(seconds // 86400)
    h = int((seconds % 86400) // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    if d > 0:
        return f"{d}d {h}h {m}m"
    if h > 0:
        return f"{h}h {m}m"
    if m > 0:
        return f"{m}m {s}s"
    return f"{s}s"


def check_cooldown(user, command):
    now = time.time() * 1000
    cd = user.get("cooldowns", {}).get(command)
    if not cd or now >= cd:
        return {"ready": True, "remaining": 0}
    return {"ready": False, "remaining": math.ceil((cd - now) / 1000)}


def set_cooldown(user, command, seconds):
    if "cooldowns" not in user:
        user["cooldowns"] = {}
    user["cooldowns"][command] = time.time() * 1000 + seconds * 1000
    return user


def get_random_int(min_val, max_val):
    return random.randint(min_val, max_val)


def chance(percent):
    return random.random() * 100 < percent


def progress_bar(current, maximum, length=10):
    filled = round((current / maximum) * length) if maximum > 0 else 0
    filled = min(filled, length)
    return "█" * filled + "░" * (length - filled)


def get_skill_bonus(user, skill):
    level = user.get("skills", {}).get(skill, 0)
    skill_config = config.SKILLS.get(skill, {})
    return level * skill_config.get("bonus", 0)


def get_character_bonus(user):
    bonus = 0
    for char in user.get("characters", []):
        rarity = char.get("rarity", "common")
        if rarity == "common":
            bonus += 0.1
        elif rarity == "rare":
            bonus += 0.2
        elif rarity == "legendary":
            bonus += 0.4
    return min(bonus, config.GACHA["max_bonus"])


def get_pet_bonus(user):
    bonus = 0
    rarity_bonus = {"common": 0.05, "rare": 0.1, "epic": 0.2, "legendary": 0.4}
    for pet in user.get("pets", []):
        if pet.get("hunger", 0) >= 50:
            bonus += rarity_bonus.get(pet.get("rarity", "common"), 0.05)
    return bonus


def get_total_multiplier(user):
    mult = 1.0
    mult += get_skill_bonus(user, "work_income")
    mult += get_character_bonus(user)
    mult += get_pet_bonus(user)
    mult += user.get("prestige", 0) * 0.1
    mult += user.get("rebirths", 0) * config.REBIRTH["permanent_bonus"]
    return mult


def parse_amount(text, user_wallet=0):
    if text is None:
        return None
    text = text.strip().lower()
    if text == "all":
        return user_wallet
    if text == "half":
        return user_wallet // 2
    if text.endswith("k"):
        try:
            return int(float(text[:-1]) * 1000)
        except ValueError:
            return None
    if text.endswith("m"):
        try:
            return int(float(text[:-1]) * 1000000)
        except ValueError:
            return None
    try:
        return int(text)
    except ValueError:
        return None


def get_performance(pc):
    perf = 0
    for part in ["cpu", "gpu", "ram", "storage", "cooling", "case"]:
        item = pc.get(part)
        if item and isinstance(item, dict):
            perf += item.get("performance", 0)
    return perf


def calculate_heat_gain(pc):
    perf = get_performance(pc)
    cooling = pc.get("cooling")
    reduction = 0
    if cooling and isinstance(cooling, dict):
        reduction = cooling.get("heat_reduction", 0)
    base_heat = max(1, perf // 10)
    return max(0, base_heat - reduction)
