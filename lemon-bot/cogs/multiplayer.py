import discord
from discord.ext import commands
import random
import database.db as db
from utils.helpers import format_number, add_lemons, remove_lemons, chance, check_cooldown, set_cooldown, parse_amount
from utils.embeds import lemon_embed, success_embed, error_embed


class Multiplayer(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="duel")
    async def duel(self, ctx, target: discord.Member = None, amount: str = None):
        if not target or not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!duel @user <amount>"))
        if target.id == ctx.author.id:
            return await ctx.send(embed=error_embed("❌ Can't duel yourself!"))
        if target.bot:
            return await ctx.send(embed=error_embed("❌ Can't duel bots!"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        victim = await db.get_user(target.id)
        if victim["wallet"] < val:
            return await ctx.send(embed=error_embed("❌ They don't have enough!"))
        e = lemon_embed("⚔️ Duel!", f"{target.mention}, do you accept? Type `accept`!")
        await ctx.send(embed=e)

        def check(m):
            return m.author.id == target.id and m.channel.id == ctx.channel.id and m.content.lower() == "accept"

        try:
            await self.bot.wait_for("message", check=check, timeout=30)
        except:
            return await ctx.send(embed=error_embed("❌ Duel", "Timed out."))
        if chance(50):
            add_lemons(user, val)
            remove_lemons(victim, val)
            await db.save_user(ctx.author.id, user)
            await db.save_user(target.id, victim)
            await ctx.send(embed=success_embed("⚔️ Duel Won!", f"{ctx.author.mention} won 🍋 {format_number(val)}!"))
        else:
            remove_lemons(user, val)
            add_lemons(victim, val)
            await db.save_user(ctx.author.id, user)
            await db.save_user(target.id, victim)
            await ctx.send(embed=success_embed("⚔️ Duel Won!", f"{target.mention} won 🍋 {format_number(val)}!"))

    @commands.command(name="race")
    async def race(self, ctx, emoji: str = None, amount: str = None):
        if not emoji or not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!race <emoji> <amount>\nEmojis: 🐢 🐇 🦊 🐴 🦁"))
        racers = ["🐢", "🐇", "🦊", "🐴", "🦁"]
        if emoji not in racers:
            return await ctx.send(embed=error_embed("❌ Pick a racer!", "🐢 🐇 🦊 🐴 🦁"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        remove_lemons(user, val)
        winner = random.choice(racers)
        if winner == emoji:
            add_lemons(user, val * 3)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=success_embed("🏁 Race Won!", f"{emoji} won! +🍋 {format_number(val * 3)}!"))
        else:
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=error_embed("🏁 Race Lost", f"{winner} won! -🍋 {format_number(val)}"))


async def setup(bot):
    await bot.add_cog(Multiplayer(bot))
