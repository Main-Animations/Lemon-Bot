import time
import motor.motor_asyncio
import config

client = None
db = None


async def connect():
    global client, db
    client = motor.motor_asyncio.AsyncIOMotorClient(config.MONGO_URI)
    db = client[config.DB_NAME]
    await db.users.create_index("user_id", unique=True)
    await db.guilds.create_index("guild_id", unique=True)
    await db.gangs.create_index("gang_id", unique=True)
    await db.castles.create_index("castle_id", unique=True)
    await db.kingdoms.create_index("kingdom_id", unique=True)
    await db.markets.create_index("created_at", expireAfterSeconds=86400 * 7)
    print("[DB] Connected to MongoDB")


def default_user():
    return {
        "wallet": 0,
        "bank": 0,
        "bank_tier": 0,
        "xp": 0,
        "level": 1,
        "prestige": 0,
        "rebirths": 0,
        "total_earned": 0,
        "daily_streak": 0,
        "last_daily": None,
        "last_weekly": None,
        "job": None,
        "cooldowns": {},
        "inventory": {},
        "materials": {},
        "gear": {},
        "skills": {
            "crime_success": 0,
            "work_income": 0,
            "gamble_luck": 0,
            "pet_bond": 0,
            "farm_yield": 0,
            "factory_speed": 0,
        },
        "characters": [],
        "pets": [],
        "eggs": {},
        "wanted": 0,
        "jail_until": None,
        "loan": None,
        "investments": [],
        "factory": {
            "workers": 0,
            "managers": 0,
            "technicians": 0,
            "warehouse_level": 0,
            "lab_level": 0,
            "last_collect": None,
            "marketing": False,
            "name": "My Factory",
        },
        "pc": {
            "cpu": None,
            "gpu": None,
            "ram": None,
            "storage": None,
            "cooling": None,
            "case": None,
            "games": [],
            "last_collect": None,
            "heat": 0,
            "damaged": False,
        },
        "social": {
            "fame": 0,
            "lemontok": {"followers": 0, "posts": 0, "verified": False},
            "lemongram": {"followers": 0, "posts": 0, "stories": 0, "verified": False},
            "lemontube": {"subscribers": 0, "videos": 0, "monetized": False},
            "lemontwitch": {"followers": 0, "streams": 0, "partner": False},
            "lemonx": {"followers": 0, "tweets": 0, "bluecheck": False},
        },
        "gang": None,
        "castle": None,
        "kingdom": None,
        "alliance": None,
        "battlepass": {},
        "achievements": {},
        "quests": {"daily": [], "last_reset": None},
        "premium": False,
        "compatible": {},
    }


async def get_user(user_id):
    user = await db.users.find_one({"user_id": str(user_id)})
    if not user:
        user = default_user()
        user["user_id"] = str(user_id)
        await db.users.insert_one(user)
        return user
    d = default_user()
    for k, v in d.items():
        if k not in user:
            user[k] = v
    return user


async def save_user(user_id, data):
    data["user_id"] = str(user_id)
    await db.users.update_one({"user_id": str(user_id)}, {"$set": data}, upsert=True)


async def get_all_users():
    cursor = db.users.find({})
    users = {}
    async for u in cursor:
        users[u["user_id"]] = u
    return users


async def get_guild(guild_id):
    g = await db.guilds.find_one({"guild_id": str(guild_id)})
    if not g:
        g = {"guild_id": str(guild_id), "setup_channel": None, "role_shop": [], "prefix": "L!"}
        await db.guilds.insert_one(g)
    return g


async def save_guild(guild_id, data):
    data["guild_id"] = str(guild_id)
    await db.guilds.update_one({"guild_id": str(guild_id)}, {"$set": data}, upsert=True)


async def get_gang(gang_id):
    return await db.gangs.find_one({"gang_id": gang_id})


async def save_gang(gang_id, data):
    data["gang_id"] = gang_id
    await db.gangs.update_one({"gang_id": gang_id}, {"$set": data}, upsert=True)


async def get_all_gangs():
    cursor = db.gangs.find({})
    gangs = {}
    async for g in cursor:
        gangs[g["gang_id"]] = g
    return gangs


async def get_castle(castle_id):
    return await db.castles.find_one({"castle_id": castle_id})


async def save_castle(castle_id, data):
    data["castle_id"] = castle_id
    await db.castles.update_one({"castle_id": castle_id}, {"$set": data}, upsert=True)


async def get_all_castles():
    cursor = db.castles.find({})
    castles = {}
    async for c in cursor:
        castles[c["castle_id"]] = c
    return castles


async def get_kingdom(kingdom_id):
    return await db.kingdoms.find_one({"kingdom_id": kingdom_id})


async def save_kingdom(kingdom_id, data):
    data["kingdom_id"] = kingdom_id
    await db.kingdoms.update_one({"kingdom_id": kingdom_id}, {"$set": data}, upsert=True)


async def get_all_kingdoms():
    cursor = db.kingdoms.find({})
    kingdoms = {}
    async for k in cursor:
        kingdoms[k["kingdom_id"]] = k
    return kingdoms


async def get_market():
    cursor = db.markets.find({}).sort("created_at", -1)
    return await cursor.to_list(length=100)


async def save_market_item(data):
    await db.markets.insert_one(data)


async def remove_market_item(item_id):
    await db.markets.delete_one({"_id": item_id})


async def get_bounties():
    return await db.bounties.find({}).to_list(length=50)


async def save_bounty(data):
    await db.bounties.insert_one(data)


async def remove_bounty(bounty_id):
    await db.bounties.delete_one({"_id": bounty_id})


async def get_lottery():
    lot = await db.lottery.find_one({"type": "lottery"})
    if not lot:
        lot = {"type": "lottery", "entries": [], "last_draw": None, "pot": 0}
        await db.lottery.insert_one(lot)
    return lot


async def save_lottery(data):
    await db.lottery.update_one({"type": "lottery"}, {"$set": data}, upsert=True)


async def get_jackpot():
    jp = await db.lottery.find_one({"type": "jackpot"})
    if not jp:
        jp = {"type": "jackpot", "pot": 0, "entries": [], "last_draw": None}
        await db.lottery.insert_one(jp)
    return jp


async def save_jackpot(data):
    await db.lottery.update_one({"type": "jackpot"}, {"$set": data}, upsert=True)


async def get_wars():
    return await db.wars.find({}).to_list(length=10)


async def save_war(data):
    await db.wars.insert_one(data)


async def update_war(war_id, data):
    await db.wars.update_one({"_id": war_id}, {"$set": data})


async def get_gang_wars():
    return await db.gang_wars.find({}).to_list(length=10)


async def save_gang_war(data):
    await db.gang_wars.insert_one(data)


async def update_gang_war(war_id, data):
    await db.gang_wars.update_one({"_id": war_id}, {"$set": data})
