import discord
from discord.ext import commands
import time
import database.db as db
import config
from utils.helpers import format_number, add_lemons, remove_lemons, get_random_int, chance, check_cooldown, set_cooldown, get_performance, calculate_heat_gain
from utils.embeds import lemon_embed, success_embed, error_embed


class PcTech(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="pc")
    async def pc(self, ctx):
        user = await db.get_user(ctx.author.id)
        pc = user.get("pc", {})
        perf = get_performance(pc)
        e = lemon_embed("💻 Your PC Setup")
        for part in ["cpu", "gpu", "ram", "storage", "cooling", "case"]:
            item = pc.get(part)
            name = item["name"] if item and isinstance(item, dict) else "None"
            e.add_field(name=part.upper(), value=name, inline=True)
        e.add_field(name="Performance", value=str(perf), inline=True)
        e.add_field(name="Heat", value=f"{pc.get('heat', 0)}%", inline=True)
        e.add_field(name="Damaged", value="Yes" if pc.get("damaged") else "No", inline=True)
        if pc.get("damaged"):
            e.set_footer(text="Use L!repairpc to fix")
        await ctx.send(embed=e)

    @commands.command(name="pcshop")
    async def pcshop(self, ctx, category: str = None):
        if not category:
            e = lemon_embed("💻 PC Shop")
            for cat in config.PC_COMPONENTS:
                e.add_field(name=cat.upper(), value=f"{len(config.PC_COMPONENTS[cat])} items", inline=True)
            e.set_footer(text="Use L!pcshop <category> to browse")
            return await ctx.send(embed=e)
        category = category.lower()
        if category not in config.PC_COMPONENTS:
            return await ctx.send(embed=error_embed("❌ Invalid category!"))
        e = lemon_embed(f"💻 {category.upper()} Shop")
        for item in config.PC_COMPONENTS[category]:
            e.add_field(
                name=f"[{item['id']}] {item['name']}",
                value=f"🍋 {format_number(item['cost'])} — Perf: {item['performance']}",
                inline=True,
            )
        e.set_footer(text="Use L!buypc <id> to buy")
        await ctx.send(embed=e)

    @commands.command(name="buypc")
    async def buypc(self, ctx, item_id: int = None):
        if not item_id:
            return await ctx.send(embed=error_embed("❌ Usage: L!buypc <item_id>"))
        user = await db.get_user(ctx.author.id)
        pc = user.setdefault("pc", {})
        for cat, items in config.PC_COMPONENTS.items():
            for item in items:
                if item["id"] == item_id:
                    if user["wallet"] < item["cost"]:
                        return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(item['cost'])}"))
                    remove_lemons(user, item["cost"])
                    pc[cat] = {"name": item["name"], "tier": item["tier"], "performance": item["performance"], "cost": item["cost"]}
                    if "heat_reduction" in item:
                        pc[cat]["heat_reduction"] = item["heat_reduction"]
                    await db.save_user(ctx.author.id, user)
                    return await ctx.send(embed=success_embed("💻 Bought!", f"Installed **{item['name']}**!"))
        await ctx.send(embed=error_embed("❌ Item not found!"))

    @commands.command(name="collectpc")
    async def collectpc(self, ctx):
        user = await db.get_user(ctx.author.id)
        pc = user.get("pc", {})
        check = check_cooldown(user, "pc_collect")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        if pc.get("damaged"):
            return await ctx.send(embed=error_embed("❌ PC is damaged!", "Use L!repairpc"))
        perf = get_performance(pc)
        if perf <= 0:
            return await ctx.send(embed=error_embed("❌ No PC components!"))
        set_cooldown(user, "pc_collect", 43200)
        earnings = perf * get_random_int(5, 20)
        add_lemons(user, earnings)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("💻 PC Earnings", f"Collected 🍋 {format_number(earnings)}!"))

    @commands.command(name="repairpc")
    async def repairpc(self, ctx):
        user = await db.get_user(ctx.author.id)
        pc = user.get("pc", {})
        if not pc.get("damaged"):
            return await ctx.send(embed=error_embed("❌ PC is not damaged!"))
        cost = 500
        if user["wallet"] < cost:
            return await ctx.send(embed=error_embed("❌ Need 🍋 500!"))
        remove_lemons(user, cost)
        pc["damaged"] = False
        pc["heat"] = 0
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("💻 Repaired!", "Your PC is working again! 🍋 500 spent."))

    @commands.command(name="upgradepc")
    async def upgradepc(self, ctx):
        user = await db.get_user(ctx.author.id)
        pc = user.get("pc", {})
        perf = get_performance(pc)
        e = lemon_embed("💻 Upgrade Suggestions")
        if perf < 10:
            e.description = "Get a better CPU and GPU to start!"
        elif perf < 30:
            e.description = "Upgrade RAM and storage next!"
        elif perf < 60:
            e.description = "Consider better cooling and components!"
        else:
            e.description = "Your PC is pretty solid! Go for the top tier!"
        await ctx.send(embed=e)

    @commands.command(name="minecrypto")
    async def minecrypto(self, ctx):
        user = await db.get_user(ctx.author.id)
        pc = user.get("pc", {})
        gpu = pc.get("gpu")
        if not gpu or (isinstance(gpu, dict) and gpu.get("tier", 0) < 5):
            return await ctx.send(embed=error_embed("❌ Need Tier 5 GPU!", "Prism RTX 9999 required"))
        check = check_cooldown(user, "crypto")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        set_cooldown(user, "crypto", 7200)
        earnings = get_random_int(500, 5000)
        add_lemons(user, earnings)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🪙 Crypto Mined", f"Earned 🍋 {format_number(earnings)}!"))

    @commands.command(name="benchmark")
    async def benchmark(self, ctx):
        user = await db.get_user(ctx.author.id)
        pc = user.get("pc", {})
        perf = get_performance(pc)
        e = lemon_embed("💻 Benchmark Results", f"Performance Score: **{perf}**\nRating: {'⭐' * min(perf // 10, 5)}")
        await ctx.send(embed=e)

    @commands.command(name="games")
    async def games(self, ctx):
        e = lemon_embed("🎮 Available Games")
        for g in config.GAMES:
            perf_req = f" (Need {g['perf_req']} perf)" if g["perf_req"] > 0 else ""
            e.add_field(
                name=g["name"],
                value=f"🍋 {g['reward_min']}–{g['reward_max']} — {int(g['cd']/60)}min cd{perf_req}",
                inline=True,
            )
        e.set_footer(text="Use L!play <game_id> to play")
        await ctx.send(embed=e)

    @commands.command(name="play")
    async def play(self, ctx, game_id: str = None):
        if not game_id:
            return await ctx.send(embed=error_embed("❌ Usage: L!play <game_id>"))
        user = await db.get_user(ctx.author.id)
        pc = user.get("pc", {})
        perf = get_performance(pc)
        game = next((g for g in config.GAMES if g["id"] == game_id), None)
        if not game:
            return await ctx.send(embed=error_embed("❌ Game not found!"))
        if perf < game["perf_req"]:
            return await ctx.send(embed=error_embed("❌ Not enough performance!", f"Need {game['perf_req']}"))
        check = check_cooldown(user, f"play_{game_id}")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        set_cooldown(user, f"play_{game_id}", game["cd"])
        perf_bonus = 1 + (perf / 100)
        reward = int(get_random_int(game["reward_min"], game["reward_max"]) * perf_bonus)
        add_lemons(user, reward)
        from utils.helpers import add_xp
        add_xp(user, 50)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed(f"🎮 {game['name']}", f"Earned 🍋 {format_number(reward)}!"))


async def setup(bot):
    await bot.add_cog(PcTech(bot))
