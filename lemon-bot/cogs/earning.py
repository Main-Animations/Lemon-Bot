import discord
from discord.ext import commands
import database.db as db
import config
from utils.helpers import (
    format_number, add_lemons, add_xp, check_cooldown, set_cooldown,
    get_random_int, get_total_multiplier
)
from utils.embeds import lemon_embed, success_embed, error_embed

FISH_CATCHES = ["🐟 Common Fish", "🐠 Tropical Fish", "🐡 Pufferfish", "🦈 Shark", "🐙 Octopus", "🦞 Lobster", "🦀 Crab", "🪝 Old Boot", "Nothing"]
MINE_FINDS = ["⛏️ Copper Ore", "🪨 Iron Ore", "💎 Diamond", "🥇 Gold Nugget", "Coal", "Nothing"]
HUNT_FINDS = ["🐇 Rabbit", "🦌 Deer", "🦊 Fox", "🐗 Boar", "🐻 Bear", "🐺 Wolf", "Nothing"]
DIG_FINDS = ["🏺 Ancient Pot", "🪙 Old Coin", "💎 Gemstone", "📜 Scroll", "🦀 Crab", "Nothing"]
SCAVENGE_FINDS = ["🔧 Wrench", "🔩 Bolt", "📦 Crate", "💰 Small Pouch", "🪙 Coin", "Nothing"]
BEG_FINDS = ["💰 Small Donation", "🍕 Pizza Slice", "🧃 Juice Box", "🪙 Single Coin", "Nothing"]
SQUEEZE_FINDS = ["🍋 Fresh Lemon", "🍋 Sour Lemon", "🍋 Sweet Lemon", "🍋 Giant Lemon"]


class Earning(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def do_activity(self, ctx, command, cooldown_key, finds, base_max):
        user = await db.get_user(ctx.author.id)
        check = check_cooldown(user, cooldown_key)
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        result = get_random_int(0, len(finds) - 1)
        find = finds[result]
        base = get_random_int(50, base_max)
        reward = int(base * get_total_multiplier(user))
        if find == "Nothing":
            reward = 0
        set_cooldown(user, cooldown_key, config.EARNING_CD[cooldown_key])
        add_lemons(user, reward)
        add_xp(user, 20)
        await db.save_user(ctx.author.id, user)
        e = lemon_embed(f"{find.split()[0]} {command.title()}", f"You found: **{find}**")
        if reward > 0:
            e.add_field(name="Earnings", value=f"🍋 {format_number(reward)}")
        else:
            e.add_field(name="Earnings", value="Nothing this time!")
        await ctx.send(embed=e)

    @commands.command(name="fish")
    async def fish(self, ctx):
        await self.do_activity(ctx, "Fishing", "fish", FISH_CATCHES, config.EARNING_CD["fish"])

    @commands.command(name="mine")
    async def mine(self, ctx):
        await self.do_activity(ctx, "Mining", "mine", MINE_FINDS, config.EARNING_CD["mine"])

    @commands.command(name="hunt")
    async def hunt(self, ctx):
        await self.do_activity(ctx, "Hunting", "hunt", HUNT_FINDS, config.EARNING_CD["hunt"])

    @commands.command(name="dig")
    async def dig(self, ctx):
        await self.do_activity(ctx, "Digging", "dig", DIG_FINDS, config.EARNING_CD["dig"])

    @commands.command(name="scavenge")
    async def scavenge(self, ctx):
        await self.do_activity(ctx, "Scavenging", "scavenge", SCAVENGE_FINDS, config.EARNING_CD["scavenge"])

    @commands.command(name="beg")
    async def beg(self, ctx):
        await self.do_activity(ctx, "Begging", "beg", BEG_FINDS, config.EARNING_CD["beg"])

    @commands.command(name="squeeze")
    async def squeeze(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!squeeze @user"))
        if target.id == ctx.author.id:
            return await ctx.send(embed=error_embed("❌ Can't squeeze yourself!"))
        user = await db.get_user(ctx.author.id)
        check = check_cooldown(user, "squeeze")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        result = get_random_int(0, len(SQUEEZE_FINDS) - 1)
        find = SQUEEZE_FINDS[result]
        base = get_random_int(50, 200)
        reward = int(base * get_total_multiplier(user))
        set_cooldown(user, "squeeze", config.EARNING_CD["squeeze"])
        add_lemons(user, reward)
        add_xp(user, 10)
        await db.save_user(ctx.author.id, user)
        e = lemon_embed("🍋 Squeeze!", f"You squeezed {target.mention} and found: **{find}**\n🍋 {format_number(reward)}")
        await ctx.send(embed=e)

    @commands.command(name="explore")
    async def explore(self, ctx):
        user = await db.get_user(ctx.author.id)
        check = check_cooldown(user, "explore")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        finds = ["🪵 Wood", "🪨 Stone", "⛏️ Iron Ore", "🌾 Herbs", "🍄 Mushroom", "💎 Crystal", "Nothing"]
        result = get_random_int(0, len(finds) - 1)
        find = finds[result]
        base = get_random_int(50, config.EARNING_CD["explore"])
        reward = int(base * get_total_multiplier(user))
        if find == "Nothing":
            reward = 0
            mats = {}
        else:
            mat_name = find.split(" ", 1)[1].lower()
            mats = {mat_name: get_random_int(1, 3)}
            for k, v in mats.items():
                user.setdefault("materials", {})
                user["materials"][k] = user["materials"].get(k, 0) + v
        set_cooldown(user, "explore", config.EARNING_CD["explore"])
        add_lemons(user, reward)
        add_xp(user, 25)
        await db.save_user(ctx.author.id, user)
        e = lemon_embed("🗺️ Exploration", f"You found: **{find}**")
        if mats:
            e.add_field(name="Materials", value=", ".join(f"{k}: {v}" for k, v in mats.items()))
        if reward > 0:
            e.add_field(name="Earnings", value=f"🍋 {format_number(reward)}")
        await ctx.send(embed=e)


async def setup(bot):
    await bot.add_cog(Earning(bot))
