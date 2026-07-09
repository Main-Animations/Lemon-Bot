import discord
from discord.ext import commands
import database.db as db
import config
from utils.helpers import format_number, remove_lemons, get_random_int, chance
from utils.embeds import lemon_embed, success_embed, error_embed

CHARACTER_NAMES = {
    "common": ["Peasant", "Farmer", "Miner", "Fisherman", "Villager", "Guard", "Merchant", "Blacksmith"],
    "rare": ["Knight", "Archer", "Mage", "Healer", "Rogue", "Paladin"],
    "legendary": ["Dragon Lord", "Phoenix King", "Shadow Assassin", "Ancient Wizard", "Celestial Warrior"],
}


class Characters(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="gacha", aliases=["pull"])
    async def gacha(self, ctx):
        user = await db.get_user(ctx.author.id)
        if len(user.get("characters", [])) >= config.GACHA["max_characters"]:
            return await ctx.send(embed=error_embed("❌ Character limit reached!", f"Max {config.GACHA['max_characters']}. Delete some with L!deletecharacter"))
        if user["wallet"] < config.GACHA["cost"]:
            return await ctx.send(embed=error_embed("❌ Need 🍋 500!"))
        remove_lemons(user, config.GACHA["cost"])
        roll = get_random_int(1, 100) / 100
        if roll <= config.GACHA["rarities"]["legendary"]["chance"]:
            rarity = "legendary"
        elif roll <= config.GACHA["rarities"]["legendary"]["chance"] + config.GACHA["rarities"]["rare"]["chance"]:
            rarity = "rare"
        else:
            rarity = "common"
        name = get_random_int(0, len(CHARACTER_NAMES[rarity]) - 1)
        char_name = CHARACTER_NAMES[rarity][name]
        multiplier = config.GACHA["rarities"][rarity]["multiplier"]
        char = {"name": char_name, "rarity": rarity, "multiplier": multiplier}
        user.setdefault("characters", []).append(char)
        await db.save_user(ctx.author.id, user)
        rarity_emoji = {"common": "⬜", "rare": "🟣", "legendary": "🌟"}
        e = success_embed(f"{rarity_emoji[rarity]} {char_name}", f"Rarity: **{rarity.title()}**\nMultiplier: x{multiplier}")
        await ctx.send(embed=e)

    @commands.command(name="characters")
    async def characters(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        chars = user.get("characters", [])
        if not chars:
            return await ctx.send(embed=error_embed("❌ No characters!", "Pull with `L!gacha`"))
        e = lemon_embed(f"📖 {target.display_name}'s Characters ({len(chars)}/{config.GACHA['max_characters']})")
        for i, char in enumerate(chars, 1):
            rarity_emoji = {"common": "⬜", "rare": "🟣", "legendary": "🌟"}
            e.add_field(
                name=f"{rarity_emoji.get(char['rarity'], '⬜')} {char['name']}",
                value=f"{char['rarity'].title()} — x{char['multiplier']}",
                inline=True,
            )
        await ctx.send(embed=e)

    @commands.command(name="deletecharacter")
    async def deletecharacter(self, ctx, *, name: str = None):
        if not name:
            return await ctx.send(embed=error_embed("❌ Usage: L!deletecharacter <name>"))
        user = await db.get_user(ctx.author.id)
        chars = user.get("characters", [])
        for i, char in enumerate(chars):
            if char["name"].lower() == name.lower():
                removed = chars.pop(i)
                await db.save_user(ctx.author.id, user)
                return await ctx.send(embed=success_embed("🗑️ Deleted", f"Removed **{removed['name']}**"))
        await ctx.send(embed=error_embed("❌ Character not found!"))


async def setup(bot):
    await bot.add_cog(Characters(bot))
