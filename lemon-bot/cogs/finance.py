import discord
from discord.ext import commands
import time
import database.db as db
from utils.helpers import format_number, add_lemons, remove_lemons, get_random_int, chance, check_cooldown, set_cooldown, parse_amount, format_time
from utils.embeds import lemon_embed, success_embed, error_embed

LOAN_TIERS = [
    {"amount": 1000, "interest": 0.10, "duration": 86400},
    {"amount": 5000, "interest": 0.15, "duration": 172800},
    {"amount": 15000, "interest": 0.20, "duration": 259200},
    {"amount": 50000, "interest": 0.25, "duration": 432000},
]


class Finance(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="loan")
    async def loan(self, ctx, tier: int = None):
        user = await db.get_user(ctx.author.id)
        if user.get("loan"):
            return await ctx.send(embed=error_embed("❌ Already have a loan!", "Use `L!repay` first"))
        if not tier or tier not in [1, 2, 3, 4]:
            e = lemon_embed("💳 Loan Tiers")
            for i, l in enumerate(LOAN_TIERS, 1):
                e.add_field(
                    name=f"Tier {i}",
                    value=f"🍋 {format_number(l['amount'])} — {int(l['interest']*100)}% — {int(l['duration']/3600)}h",
                    inline=False,
                )
            e.set_footer(text="Use L!loan <1-4> to take a loan")
            return await ctx.send(embed=e)
        l = LOAN_TIERS[tier - 1]
        user["loan"] = {
            "amount": l["amount"],
            "interest": l["interest"],
            "due": time.time() + l["duration"],
            "tier": tier,
        }
        add_lemons(user, l["amount"])
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("💳 Loan Taken", f"Borrowed 🍋 {format_number(l['amount'])}! Repay with `L!repay`"))

    @commands.command(name="repay")
    async def repay(self, ctx):
        user = await db.get_user(ctx.author.id)
        loan = user.get("loan")
        if not loan:
            return await ctx.send(embed=error_embed("❌ No active loan!"))
        total = int(loan["amount"] * (1 + loan["interest"]))
        if user["wallet"] < total:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(total)}"))
        remove_lemons(user, total)
        user["loan"] = None
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("💳 Loan Repaid", f"Paid 🍋 {format_number(total)}"))

    @commands.group(name="invest", invoke_without_command=True)
    async def invest(self, ctx, risk: str = None, amount: str = None):
        if not risk or not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!invest <low|high> <amount>"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        risk = risk.lower()
        if risk == "low":
            duration = 21600
            ret_min, ret_max = 8, 15
        elif risk == "high":
            duration = 10800
            ret_min, ret_max = 50, 200
        else:
            return await ctx.send(embed=error_embed("❌ Choose `low` or `high`"))
        remove_lemons(user, val)
        user.setdefault("investments", []).append({
            "amount": val,
            "risk": risk,
            "due": time.time() + duration,
            "return_min": ret_min,
            "return_max": ret_max,
        })
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("📈 Investment", f"Invested 🍋 {format_number(val)} ({risk} risk)! Collect in {int(duration/3600)}h"))

    @invest.command(name="collect")
    async def invest_collect(self, ctx):
        user = await db.get_user(ctx.author.id)
        investments = user.get("investments", [])
        matured = [i for i in investments if time.time() >= i["due"]]
        if not matured:
            return await ctx.send(embed=error_embed("❌ No matured investments!"))
        total_return = 0
        for inv in matured:
            if inv["risk"] == "high" and not chance(50):
                continue
            ret_pct = get_random_int(inv["return_min"], inv["return_max"])
            ret = int(inv["amount"] * (1 + ret_pct / 100))
            total_return += ret
        user["investments"] = [i for i in investments if time.time() < i["due"]]
        if total_return > 0:
            add_lemons(user, total_return)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=success_embed("📈 Investments Collected", f"Received 🍋 {format_number(total_return)}!"))
        else:
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=error_embed("📈 Investments Lost", "Your high-risk investments failed!"))

    @invest.command(name="view")
    async def invest_view(self, ctx):
        user = await db.get_user(ctx.author.id)
        investments = user.get("investments", [])
        if not investments:
            return await ctx.send(embed=error_embed("❌ No investments!"))
        e = lemon_embed("📈 Investment Portfolio")
        for i, inv in enumerate(investments, 1):
            remaining = max(0, inv["due"] - time.time())
            e.add_field(
                name=f"Investment {i}",
                value=f"🍋 {format_number(inv['amount'])} ({inv['risk']}) — {format_time(int(remaining))} left",
                inline=False,
            )
        await ctx.send(embed=e)


async def setup(bot):
    await bot.add_cog(Finance(bot))
