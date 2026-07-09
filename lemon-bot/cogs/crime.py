import discord
from discord.ext import commands
import time
import database.db as db
import config
from utils.helpers import (
    format_number, add_lemons, remove_lemons, check_cooldown, set_cooldown,
    get_random_int, chance, get_skill_bonus, parse_amount
)
from utils.embeds import lemon_embed, success_embed, error_embed


class Crime(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="rob")
    async def rob(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!rob @user"))
        if target.id == ctx.author.id:
            return await ctx.send(embed=error_embed("❌ Can't rob yourself!"))
        if target.bot:
            return await ctx.send(embed=error_embed("❌ Can't rob bots!"))
        user = await db.get_user(ctx.author.id)
        victim = await db.get_user(target.id)
        check = check_cooldown(user, "rob")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        if victim["wallet"] <= 0:
            return await ctx.send(embed=error_embed("❌ They have nothing in their wallet!"))
        set_cooldown(user, "rob", config.CRIME_CD["rob"])
        success_chance = 40 + get_skill_bonus(user, "crime_success") * 100
        if chance(success_chance):
            steal_pct = get_random_int(10, 50)
            stolen = int(victim["wallet"] * (steal_pct / 100))
            victim["wallet"] -= stolen
            user["wallet"] += stolen
            user["wanted"] = min(user.get("wanted", 0) + 1, 5)
            await db.save_user(ctx.author.id, user)
            await db.save_user(target.id, victim)
            e = success_embed("🦹 Robbery Success!", f"Stole 🍋 {format_number(stolen)} from {target.mention}!")
            e.set_footer(text=f"Wanted: {user['wanted']}/5")
        else:
            fine = get_random_int(100, 500)
            remove_lemons(user, fine)
            user["wanted"] = min(user.get("wanted", 0) + 2, 5)
            await db.save_user(ctx.author.id, user)
            e = error_embed("❌ Robbery Failed!", f"Caught! Paid fine of 🍋 {format_number(fine)}!")
            e.set_footer(text=f"Wanted: {user['wanted']}/5")
        await ctx.send(embed=e)

    @commands.command(name="bankheist")
    async def bankheist(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!bankheist @user"))
        if target.id == ctx.author.id:
            return await ctx.send(embed=error_embed("❌ Can't rob yourself!"))
        user = await db.get_user(ctx.author.id)
        if not user.get("inventory", {}).get("bank_drill", 0):
            return await ctx.send(embed=error_embed("❌ Need a Bank Drill!", "Buy from `L!shop` → Black Market"))
        check = check_cooldown(user, "bankheist")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        victim = await db.get_user(target.id)
        if victim["bank"] <= 0:
            return await ctx.send(embed=error_embed("❌ They have nothing in their bank!"))
        user["inventory"]["bank_drill"] -= 1
        set_cooldown(user, "bankheist", config.CRIME_CD["bankheist"])
        success_chance = 30 + get_skill_bonus(user, "crime_success") * 100
        if chance(success_chance):
            steal_pct = get_random_int(15, 60)
            stolen = int(victim["bank"] * (steal_pct / 100))
            victim["bank"] -= stolen
            user["wallet"] += stolen
            user["wanted"] = min(user.get("wanted", 0) + 2, 5)
            await db.save_user(ctx.author.id, user)
            await db.save_user(target.id, victim)
            e = success_embed("🏦 Bank Heist Success!", f"Stole 🍋 {format_number(stolen)} from {target.mention}'s bank!")
            e.set_footer(text=f"Wanted: {user['wanted']}/5")
        else:
            fine = get_random_int(500, 2000)
            remove_lemons(user, fine)
            user["wanted"] = min(user.get("wanted", 0) + 3, 5)
            await db.save_user(ctx.author.id, user)
            e = error_embed("🏦 Bank Heist Failed!", f"Caught! Paid fine of 🍋 {format_number(fine)}!")
            e.set_footer(text=f"Wanted: {user['wanted']}/5")
        await ctx.send(embed=e)

    @commands.command(name="crime")
    async def crime(self, ctx):
        user = await db.get_user(ctx.author.id)
        check = check_cooldown(user, "crime")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        crimes = [
            ("Shoplifting", 100, 500),
            ("Pickpocketing", 50, 300),
            ("Burglary", 200, 800),
            ("Armed Robbery", 500, 2000),
            ("Counterfeiting", 300, 1200),
            ("Smuggling", 400, 1500),
        ]
        crime_name, min_pay, max_pay = random.choice(crimes)
        set_cooldown(user, "crime", config.CRIME_CD["crime"])
        success_chance = 35 + get_skill_bonus(user, "crime_success") * 100
        if chance(success_chance):
            reward = get_random_int(min_pay, max_pay)
            reward = int(reward * (1 + get_skill_bonus(user, "crime_success")))
            add_lemons(user, reward)
            user["wanted"] = min(user.get("wanted", 0) + 1, 5)
            await db.save_user(ctx.author.id, user)
            e = success_embed(f"💀 {crime_name}!", f"Earned 🍋 {format_number(reward)}!")
            e.set_footer(text=f"Wanted: {user['wanted']}/5")
        else:
            fine = get_random_int(100, 500)
            remove_lemons(user, fine)
            user["wanted"] = min(user.get("wanted", 0) + 1, 5)
            await db.save_user(ctx.author.id, user)
            e = error_embed(f"💀 {crime_name} Failed!", f"Caught! Paid 🍋 {format_number(fine)}!")
            e.set_footer(text=f"Wanted: {user['wanted']}/5")
        await ctx.send(embed=e)

    @commands.command(name="wanted")
    async def wanted(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        stars = user.get("wanted", 0)
        e = lemon_embed(f"⭐ {target.display_name}'s Wanted Level", "⭐" * stars if stars else "Clean record!")
        await ctx.send(embed=e)

    @commands.command(name="wantedlb")
    async def wantedlb(self, ctx):
        users = await db.get_all_users()
        sorted_users = sorted(users.items(), key=lambda x: x[1].get("wanted", 0), reverse=True)[:10]
        lines = []
        for i, (uid, u) in enumerate(sorted_users, 1):
            stars = u.get("wanted", 0)
            if stars > 0:
                lines.append(f"**{i}.** <@{uid}> — ⭐ {stars}")
        e = lemon_embed("🏆 Most Wanted", "\n".join(lines) if lines else "No wanted criminals!")
        await ctx.send(embed=e)

    @commands.command(name="laylow")
    async def laylow(self, ctx):
        user = await db.get_user(ctx.author.id)
        if user.get("wanted", 0) <= 0:
            return await ctx.send(embed=error_embed("❌ You're already clean!"))
        cost = user["wanted"] * 200
        if user["wallet"] < cost:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(cost)}"))
        remove_lemons(user, cost)
        user["wanted"] = max(0, user["wanted"] - 1)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🥷 Laid Low", f"Paid 🍋 {format_number(cost)} to reduce wanted level to ⭐ {user['wanted']}"))

    @commands.command(name="bribe")
    async def bribe(self, ctx):
        user = await db.get_user(ctx.author.id)
        if user.get("wanted", 0) <= 0:
            return await ctx.send(embed=error_embed("❌ You're already clean!"))
        cost = user["wanted"] * 500
        if user["wallet"] < cost:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(cost)}"))
        has_phone = user.get("inventory", {}).get("burner_phone", 0) > 0
        success = chance(70 if has_phone else 50)
        if success:
            remove_lemons(user, cost)
            user["wanted"] = 0
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=success_embed("💸 Bribe Successful!", f"Paid 🍋 {format_number(cost)}. Wanted cleared!"))
        else:
            fine = get_random_int(200, 1000)
            remove_lemons(user, fine)
            user["wanted"] = min(user.get("wanted", 0) + 1, 5)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=error_embed("💸 Bribe Failed!", f"Cop took your money AND fined you 🍋 {format_number(fine)}!"))

    @commands.command(name="scanner")
    async def scanner(self, ctx):
        users = await db.get_all_users()
        wanted = [(uid, u) for uid, u in users.items() if u.get("wanted", 0) >= 3]
        if not wanted:
            return await ctx.send(embed=lemon_embed("🔍 Scanner", "No high-level criminals found."))
        lines = []
        for uid, u in sorted(wanted, key=lambda x: x[1]["wanted"], reverse=True)[:5]:
            lines.append(f"<@{uid}> — ⭐ {u['wanted']} — 🍋 {format_number(u['wallet'])}")
        e = lemon_embed("🔍 Most Wanted Scanner", "\n".join(lines))
        await ctx.send(embed=e)

    @commands.command(name="jail")
    async def jail(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        jail_until = user.get("jail_until")
        if jail_until and time.time() < jail_until:
            remaining = int(jail_until - time.time())
            from utils.helpers import format_time
            await ctx.send(embed=error_embed("🔒 In Jail", f"{target.mention} is in jail for **{format_time(remaining)}**"))
        else:
            await ctx.send(embed=success_embed("✅ Not in Jail", f"{target.mention} is free!"))

    @commands.command(name="bail")
    async def bail(self, ctx):
        user = await db.get_user(ctx.author.id)
        jail_until = user.get("jail_until")
        if not jail_until or time.time() >= jail_until:
            return await ctx.send(embed=error_embed("❌ You're not in jail!"))
        cost = 1000
        if user["wallet"] < cost:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(cost)}"))
        remove_lemons(user, cost)
        user["jail_until"] = None
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("💳 Bail Paid", f"Paid 🍋 {format_number(cost)}. You're free!"))

    @commands.command(name="smuggle")
    async def smuggle(self, ctx, route: int = None):
        if not route or route not in [1, 2, 3, 4]:
            return await ctx.send(embed=error_embed("❌ Usage: L!smuggle <1-4>"))
        user = await db.get_user(ctx.author.id)
        check = check_cooldown(user, "smuggle")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        set_cooldown(user, "smuggle", config.CRIME_CD["smuggle"])
        routes = {
            1: {"name": "Back Alley", "reward_min": 500, "reward_max": 1500, "risk": 20},
            2: {"name": "Cargo Ship", "reward_min": 1500, "reward_max": 4000, "risk": 35},
            3: {"name": "Border Run", "reward_min": 3000, "reward_max": 8000, "risk": 50},
            4: {"name": "International", "reward_min": 8000, "reward_max": 20000, "risk": 70},
        }
        r = routes[route]
        if chance(100 - r["risk"]):
            reward = get_random_int(r["reward_min"], r["reward_max"])
            add_lemons(user, reward)
            user["wanted"] = min(user.get("wanted", 0) + 1, 5)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=success_embed(f"🚚 {r['name']} Success!", f"Earned 🍋 {format_number(reward)}!"))
        else:
            fine = get_random_int(500, 3000)
            remove_lemons(user, fine)
            user["wanted"] = min(user.get("wanted", 0) + 2, 5)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=error_embed(f"🚚 {r['name']} Caught!", f"Paid 🍋 {format_number(fine)}!"))


async def setup(bot):
    await bot.add_cog(Crime(bot))
