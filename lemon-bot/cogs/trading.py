import discord
from discord.ext import commands
import database.db as db
from utils.helpers import format_number, add_lemons, remove_lemons, chance
from utils.embeds import lemon_embed, success_embed, error_embed


class Trading(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="compatible")
    async def compatible(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!compatible @user"))
        if target.id == ctx.author.id:
            return await ctx.send(embed=error_embed("❌ Can't check yourself!"))
        import random
        compat = random.randint(0, 100)
        hearts = "❤️" * (compat // 20) + "🖤" * (5 - compat // 20)
        e = lemon_embed("💛 Compatibility", f"{ctx.author.mention} + {target.mention}\n{hearts}\n**{compat}%** Compatible!")
        await ctx.send(embed=e)

    @commands.command(name="trade")
    async def trade(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!trade @user"))
        if target.id == ctx.author.id:
            return await ctx.send(embed=error_embed("❌ Can't trade with yourself!"))
        e = lemon_embed("🤝 Trade", f"{ctx.author.mention} wants to trade with {target.mention}\nType `accept` to accept!")
        await ctx.send(embed=e)

        def check(m):
            return m.author.id == target.id and m.channel.id == ctx.channel.id and m.content.lower() == "accept"

        try:
            await self.bot.wait_for("message", check=check, timeout=30)
            await ctx.send(embed=success_embed("🤝 Trade", "Trade accepted! (Full trade system coming soon)"))
        except:
            await ctx.send(embed=error_embed("❌ Trade", "Trade timed out."))


async def setup(bot):
    await bot.add_cog(Trading(bot))
