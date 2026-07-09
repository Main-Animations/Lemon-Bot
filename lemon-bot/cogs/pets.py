import discord
from discord.ext import commands
import database.db as db
import config
from utils.helpers import format_number, remove_lemons, add_lemons, get_random_int, chance
from utils.embeds import lemon_embed, success_embed, error_embed

PET_NAMES = {
    "common": ["Lemon Drop", "Citrus Pup", "Sour Kitten", "Zest Bunny", "Peel Parrot"],
    "rare": ["Golden Gecko", "Crystal Cat", "Shadow Fox", "Storm Eagle"],
    "epic": ["Inferno Dragon", "Frost Wolf", "Thunder Tiger"],
    "legendary": ["Celestial Phoenix", "Ancient Dragon", "Void Serpent"],
}

EGG_PET_CHANCES = {
    "common_egg": {"common": 80, "rare": 20},
    "rare_egg": {"common": 30, "rare": 50, "epic": 20},
    "epic_egg": {"rare": 40, "epic": 45, "legendary": 15},
    "legendary_egg": {"rare": 20, "epic": 40, "legendary": 40},
}


class Pets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="pets")
    async def pets(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        pets = user.get("pets", [])
        if not pets:
            return await ctx.send(embed=error_embed("❌ No pets! Hatch eggs with `L!hatch`"))
        e = lemon_embed(f"🐾 {target.display_name}'s Pets ({len(pets)}/{config.PETS['max_pets']})")
        for pet in pets:
            hunger = pet.get("hunger", 0)
            status = "🟢" if hunger >= 50 else "🟡" if hunger >= 25 else "🔴"
            rarity_emoji = {"common": "⬜", "rare": "🟦", "epic": "🟣", "legendary": "🌟"}
            e.add_field(
                name=f"{rarity_emoji.get(pet['rarity'], '⬜')} {pet['name']}",
                value=f"{pet['rarity'].title()} — Hunger: {status} {hunger}%",
                inline=True,
            )
        await ctx.send(embed=e)

    @commands.command(name="eggs")
    async def eggs(self, ctx):
        e = lemon_embed("🥚 Egg Types")
        for egg_id, chances in EGG_PET_CHANCES.items():
            desc = " | ".join(f"{r}: {c}%" for r, c in chances.items())
            e.add_field(name=egg_id.replace("_", " ").title(), value=desc, inline=False)
        e.set_footer(text="Buy eggs from L!shop → Eggs")
        await ctx.send(embed=e)

    @commands.group(name="hatch", invoke_without_command=True)
    async def hatch(self, ctx, egg_id: str = None):
        if not egg_id:
            return await ctx.send(embed=error_embed("❌ Usage: L!hatch <egg_id>"))
        user = await db.get_user(ctx.author.id)
        eggs = user.get("eggs", {})
        if egg_id not in eggs or eggs[egg_id] <= 0:
            return await ctx.send(embed=error_embed("❌ No eggs of this type!"))
        if len(user.get("pets", [])) >= config.PETS["max_pets"]:
            return await ctx.send(embed=error_embed("❌ Pet limit reached!", f"Max {config.PETS['max_pets']}"))
        eggs[egg_id] -= 1
        if eggs[egg_id] <= 0:
            del eggs[egg_id]
        chances = EGG_PET_CHANCES.get(egg_id, {"common": 100})
        roll = get_random_int(1, 100)
        cumulative = 0
        rarity = "common"
        for r, c in chances.items():
            cumulative += c
            if roll <= cumulative:
                rarity = r
                break
        name_list = PET_NAMES.get(rarity, PET_NAMES["common"])
        name = name_list[get_random_int(0, len(name_list) - 1)]
        pet = {"name": name, "rarity": rarity, "hunger": 100, "xp": 0, "level": 1}
        user.setdefault("pets", []).append(pet)
        await db.save_user(ctx.author.id, user)
        rarity_emoji = {"common": "⬜", "rare": "🟦", "epic": "🟣", "legendary": "🌟"}
        await ctx.send(embed=success_embed(f"{rarity_emoji[rarity]} Hatched!", f"You got **{name}** ({rarity.title()})!"))

    @hatch.command(name="all")
    async def hatch_all(self, ctx):
        user = await db.get_user(ctx.author.id)
        eggs = user.get("eggs", {})
        total_eggs = sum(eggs.values())
        if total_eggs <= 0:
            return await ctx.send(embed=error_embed("❌ No eggs to hatch!"))
        hatched = []
        for egg_id in list(eggs.keys()):
            count = eggs[egg_id]
            for _ in range(min(count, 15)):
                if len(user.get("pets", [])) >= config.PETS["max_pets"]:
                    break
                chances = EGG_PET_CHANCES.get(egg_id, {"common": 100})
                roll = get_random_int(1, 100)
                cumulative = 0
                rarity = "common"
                for r, c in chances.items():
                    cumulative += c
                    if roll <= cumulative:
                        rarity = r
                        break
                name_list = PET_NAMES.get(rarity, PET_NAMES["common"])
                name = name_list[get_random_int(0, len(name_list) - 1)]
                pet = {"name": name, "rarity": rarity, "hunger": 100, "xp": 0, "level": 1}
                user.setdefault("pets", []).append(pet)
                hatched.append(f"{name} ({rarity})")
            eggs[egg_id] = 0
        user["eggs"] = {k: v for k, v in eggs.items() if v > 0}
        await db.save_user(ctx.author.id, user)
        if hatched:
            await ctx.send(embed=success_embed("🥚 Hatched All!", f"Hatched {len(hatched)} pets!\n" + "\n".join(hatched[:10])))
        else:
            await ctx.send(embed=error_embed("❌ No space for more pets!"))

    @commands.group(name="feed", invoke_without_command=True)
    async def feed(self, ctx, pet_name: str = None, food_id: str = None):
        if not pet_name:
            return await ctx.send(embed=error_embed("❌ Usage: L!feed <pet_name> [food_id]"))
        user = await db.get_user(ctx.author.id)
        pets = user.get("pets", [])
        pet = next((p for p in pets if p["name"].lower() == pet_name.lower()), None)
        if not pet:
            return await ctx.send(embed=error_embed("❌ Pet not found!"))
        food = config.PETS["food"].get(food_id or "lemon_treat", config.PETS["food"]["lemon_treat"])
        if user["wallet"] < food["cost"]:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {food['cost']}"))
        remove_lemons(user, food["cost"])
        pet["hunger"] = min(100, pet.get("hunger", 0) + food["hunger"])
        if "xp" in food:
            pet["xp"] = pet.get("xp", 0) + food["xp"]
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🍖 Fed", f"**{pet['name']}** hunger → {pet['hunger']}%"))

    @feed.command(name="all")
    async def feed_all(self, ctx):
        user = await db.get_user(ctx.author.id)
        pets = user.get("pets", [])
        fed = 0
        for pet in pets:
            if pet.get("hunger", 0) < 100:
                pet["hunger"] = min(100, pet.get("hunger", 0) + 20)
                fed += 1
        if fed == 0:
            return await ctx.send(embed=error_embed("❌ All pets are full!"))
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🍖 Fed All", f"Fed {fed} pets!"))

    @commands.command(name="train")
    async def train(self, ctx, *, pet_name: str = None):
        if not pet_name:
            return await ctx.send(embed=error_embed("❌ Usage: L!train <pet_name>"))
        user = await db.get_user(ctx.author.id)
        pets = user.get("pets", [])
        pet = next((p for p in pets if p["name"].lower() == pet_name.lower()), None)
        if not pet:
            return await ctx.send(embed=error_embed("❌ Pet not found!"))
        xp_gain = get_random_int(10, 50)
        pet["xp"] = pet.get("xp", 0) + xp_gain
        if pet["xp"] >= pet.get("level", 1) * 100:
            pet["xp"] -= pet.get("level", 1) * 100
            pet["level"] = pet.get("level", 1) + 1
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("🐾 Level Up!", f"**{pet['name']}** leveled up to Level {pet['level']}!"))
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🐾 Trained", f"**{pet['name']}** gained {xp_gain} XP!"))

    @commands.command(name="rename")
    async def rename_pet(self, ctx, *, args: str = None):
        if not args or "|" not in args:
            return await ctx.send(embed=error_embed("❌ Usage: L!rename <old> | <new>"))
        old, new = args.split("|", 1)
        old, new = old.strip(), new.strip()
        user = await db.get_user(ctx.author.id)
        pets = user.get("pets", [])
        pet = next((p for p in pets if p["name"].lower() == old.lower()), None)
        if not pet:
            return await ctx.send(embed=error_embed("❌ Pet not found!"))
        pet["name"] = new
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🐾 Renamed", f"**{old}** → **{new}**"))

    @commands.command(name="releasepet")
    async def releasepet(self, ctx, *, pet_name: str = None):
        if not pet_name:
            return await ctx.send(embed=error_embed("❌ Usage: L!releasepet <name>"))
        user = await db.get_user(ctx.author.id)
        pets = user.get("pets", [])
        for i, pet in enumerate(pets):
            if pet["name"].lower() == pet_name.lower():
                removed = pets.pop(i)
                await db.save_user(ctx.author.id, user)
                return await ctx.send(embed=success_embed("🗑️ Released", f"**{removed['name']}** has been released."))
        await ctx.send(embed=error_embed("❌ Pet not found!"))


async def setup(bot):
    await bot.add_cog(Pets(bot))
