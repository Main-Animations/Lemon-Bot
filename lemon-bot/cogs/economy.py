import discord
from discord.ext import commands
import time
import database.db as db
import config
from utils.helpers import (
    format_number, add_lemons, remove_lemons, add_xp, check_cooldown, set_cooldown,
    progress_bar, parse_amount, get_total_multiplier, get_random_int
)
from utils.embeds import lemon_embed, success_embed, error_embed, info_embed


class Economy(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="bal", aliases=["balance", "wallet"])
    async def bal(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        e = lemon_embed(f"💰 {target.display_name}'s Balance")
        e.add_field(name="Wallet", value=f"🍋 {format_number(user['wallet'])}", inline=True)
        e.add_field(name="Bank", value=f"🍋 {format_number(user['bank'])}", inline=True)
        e.add_field(name="Total", value=f"🍋 {format_number(user['wallet'] + user['bank'])}", inline=True)
        await ctx.send(embed=e)

    @commands.command(name="dep", aliases=["deposit"])
    async def dep(self, ctx, amount: str = "all"):
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough in wallet"))
        tier = config.ECONOMY["bank_tiers"][user["bank_tier"]]["limit"]
        if user["bank"] + val > tier:
            return await ctx.send(embed=error_embed("❌ Bank full! Upgrade with L!upgradebank"))
        user["wallet"] -= val
        user["bank"] += val
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🏦 Deposited", f"🍋 {format_number(val)} deposited"))

    @commands.command(name="with", aliases=["withdraw"])
    async def with_cmd(self, ctx, amount: str = "all"):
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["bank"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["bank"]:
            return await ctx.send(embed=error_embed("❌ Not enough in bank"))
        user["bank"] -= val
        user["wallet"] += val
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🏧 Withdrew", f"🍋 {format_number(val)} withdrawn"))

    @commands.command(name="pay")
    async def pay(self, ctx, target: discord.Member = None, amount: str = None):
        if not target or not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!pay @user <amount>"))
        if target.id == ctx.author.id:
            return await ctx.send(embed=error_embed("❌ You can't pay yourself!"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough in wallet"))
        recipient = await db.get_user(target.id)
        user["wallet"] -= val
        recipient["wallet"] += val
        await db.save_user(ctx.author.id, user)
        await db.save_user(target.id, recipient)
        await ctx.send(embed=success_embed("💸 Paid", f"You paid 🍋 {format_number(val)} to {target.mention}"))

    @commands.command(name="daily")
    async def daily(self, ctx):
        user = await db.get_user(ctx.author.id)
        check = check_cooldown(user, "daily")
        if not check["ready"]:
            return await ctx.send(embed=error_embed("❌ Already claimed!", f"Wait **{int(check['remaining'] / 3600)}h**"))
        now = time.time() * 1000
        if user.get("last_daily"):
            elapsed = now - user["last_daily"]
            if elapsed > 48 * 3600 * 1000:
                user["daily_streak"] = 0
        user["daily_streak"] = user.get("daily_streak", 0) + 1
        user["last_daily"] = now
        set_cooldown(user, "daily", 86400)
        streak_bonus = min(user["daily_streak"] - 1, 7) * 50
        reward = config.ECONOMY["daily_reward"] + streak_bonus
        add_lemons(user, reward)
        add_xp(user, 50)
        await db.save_user(ctx.author.id, user)
        e = success_embed("📅 Daily Reward!", f"You claimed 🍋 {format_number(reward)}!")
        e.add_field(name="Streak", value=f"{user['daily_streak']} days", inline=True)
        e.add_field(name="Bonus", value=f"+🍋 {format_number(streak_bonus)}", inline=True)
        await ctx.send(embed=e)

    @commands.command(name="weekly")
    async def weekly(self, ctx):
        user = await db.get_user(ctx.author.id)
        check = check_cooldown(user, "weekly")
        if not check["ready"]:
            return await ctx.send(embed=error_embed("❌ Already claimed!", f"Wait **{int(check['remaining'] / 3600)}h**"))
        set_cooldown(user, "weekly", 604800)
        reward = config.ECONOMY["weekly_reward"]
        add_lemons(user, reward)
        add_xp(user, 200)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("📅 Weekly Reward!", f"You claimed 🍋 {format_number(reward)}!"))

    @commands.command(name="streak")
    async def streak(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        e = lemon_embed(f"🔥 {target.display_name}'s Streak")
        e.add_field(name="Daily Streak", value=f"{user.get('daily_streak', 0)} days", inline=True)
        e.add_field(name="Bonus", value=f"+{min(user.get('daily_streak', 0) - 1, 7) * 50}%", inline=True)
        await ctx.send(embed=e)

    @commands.command(name="lb", aliases=["leaderboard"])
    async def lb(self, ctx):
        users = await db.get_all_users()
        server_users = []
        for uid, u in users.items():
            member = ctx.guild.get_member(int(uid))
            if member:
                server_users.append((member, u))
        server_users.sort(key=lambda x: x[1]["wallet"] + x[1]["bank"], reverse=True)
        lines = []
        for i, (member, u) in enumerate(server_users[:10], 1):
            medals = ["🥇", "🥈", "🥉"]
            medal = medals[i - 1] if i <= 3 else f"**{i}.**"
            lines.append(f"{medal} {member.display_name} — 🍋 {format_number(u['wallet'] + u['bank'])}")
        e = lemon_embed("🏆 Server Leaderboard", "\n".join(lines) if lines else "No users found!")
        await ctx.send(embed=e)

    @commands.command(name="baltop")
    async def baltop(self, ctx):
        users = await db.get_all_users()
        sorted_users = sorted(users.items(), key=lambda x: x[1]["wallet"] + x[1]["bank"], reverse=True)[:10]
        lines = []
        for i, (uid, u) in enumerate(sorted_users, 1):
            medals = ["🥇", "🥈", "🥉"]
            medal = medals[i - 1] if i <= 3 else f"**{i}.**"
            lines.append(f"{medal} <@{uid}> — 🍋 {format_number(u['wallet'] + u['bank'])}")
        e = lemon_embed("🏆 Global Leaderboard", "\n".join(lines) if lines else "No users found!")
        await ctx.send(embed=e)

    @commands.command(name="weeklylb")
    async def weeklylb(self, ctx):
        users = await db.get_all_users()
        sorted_users = sorted(users.items(), key=lambda x: x[1].get("total_earned", 0), reverse=True)[:10]
        lines = []
        for i, (uid, u) in enumerate(sorted_users, 1):
            medals = ["🥇", "🥈", "🥉"]
            medal = medals[i - 1] if i <= 3 else f"**{i}.**"
            lines.append(f"{medal} <@{uid}> — 🍋 {format_number(u.get('total_earned', 0))}")
        e = lemon_embed("🏆 Weekly Top Earners", "\n".join(lines) if lines else "No data!")
        await ctx.send(embed=e)

    @commands.command(name="upgradebank")
    async def upgradebank(self, ctx):
        user = await db.get_user(ctx.author.id)
        current_tier = user["bank_tier"]
        if current_tier >= len(config.ECONOMY["bank_tiers"]) - 1:
            return await ctx.send(embed=error_embed("❌ Already at max tier!"))
        next_tier = config.ECONOMY["bank_tiers"][current_tier + 1]
        if user["wallet"] < next_tier["cost"]:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(next_tier['cost'])}"))
        user["wallet"] -= next_tier["cost"]
        user["bank_tier"] = current_tier + 1
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🏦 Bank Upgraded!", f"New limit: 🍋 {format_number(next_tier['limit'])}"))

    @commands.command(name="stats")
    async def stats(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        e = lemon_embed(f"📊 {target.display_name}'s Stats")
        e.add_field(name="Level", value=str(user["level"]), inline=True)
        e.add_field(name="XP", value=str(user["xp"]), inline=True)
        e.add_field(name="Prestige", value=str(user["prestige"]), inline=True)
        e.add_field(name="Rebirths", value=str(user["rebirths"]), inline=True)
        e.add_field(name="Total Earned", value=f"🍋 {format_number(user['total_earned'])}", inline=True)
        e.add_field(name="Job", value=user.get("job") or "Unemployed", inline=True)
        e.add_field(name="Wanted", value=f"⭐ {user.get('wanted', 0)}", inline=True)
        e.add_field(name="Characters", value=f"{len(user.get('characters', []))}/{config.GACHA['max_characters']}", inline=True)
        e.add_field(name="Pets", value=f"{len(user.get('pets', []))}/{config.PETS['max_pets']}", inline=True)
        await ctx.send(embed=e)

    @commands.command(name="cooldowns")
    async def cooldowns(self, ctx):
        user = await db.get_user(ctx.author.id)
        from utils.helpers import format_time
        lines = []
        for cmd, cd_end in user.get("cooldowns", {}).items():
            remaining = (cd_end - time.time() * 1000) / 1000
            if remaining > 0:
                lines.append(f"`{cmd}` — {format_time(int(remaining))}")
        e = lemon_embed("⏰ Active Cooldowns", "\n".join(lines) if lines else "No active cooldowns!")
        await ctx.send(embed=e)


async def setup(bot):
    await bot.add_cog(Economy(bot))
