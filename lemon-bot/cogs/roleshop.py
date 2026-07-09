import discord
from discord.ext import commands
import database.db as db
from utils.helpers import format_number, remove_lemons
from utils.embeds import lemon_embed, success_embed, error_embed


class RoleShop(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="roleshop", aliases=["rs"])
    async def roleshop(self, ctx):
        guild_data = await db.get_guild(ctx.guild.id)
        roles = guild_data.get("role_shop", [])
        if not roles:
            return await ctx.send(embed=error_embed("❌ No roles in shop!", "Admins can set up with L!setup"))
        e = lemon_embed("🛒 Role Shop")
        for i, role in enumerate(roles, 1):
            r = ctx.guild.get_role(role["role_id"])
            name = r.name if r else "Unknown Role"
            e.add_field(name=f"[{i}] {name}", value=f"🍋 {format_number(role['price'])}", inline=True)
        e.set_footer(text="Use L!buyrole <#id> to buy")
        await ctx.send(embed=e)

    @commands.command(name="buyrole", aliases=["rolebuy", "br", "rb"])
    async def buyrole(self, ctx, role_id: int = None):
        if not role_id:
            return await ctx.send(embed=error_embed("❌ Usage: L!buyrole <#id>"))
        guild_data = await db.get_guild(ctx.guild.id)
        roles = guild_data.get("role_shop", [])
        role_entry = None
        for i, r in enumerate(roles, 1):
            if i == role_id:
                role_entry = r
                break
        if not role_entry:
            return await ctx.send(embed=error_embed("❌ Role not found!"))
        user = await db.get_user(ctx.author.id)
        if user["wallet"] < role_entry["price"]:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(role_entry['price'])}"))
        role = ctx.guild.get_role(role_entry["role_id"])
        if not role:
            return await ctx.send(embed=error_embed("❌ Role no longer exists!"))
        if role in ctx.author.roles:
            return await ctx.send(embed=error_embed("❌ You already have this role!"))
        remove_lemons(user, role_entry["price"])
        await ctx.author.add_roles(role)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🛒 Role Bought", f"You got **{role.name}**! 🍋 {format_number(role_entry['price'])} spent."))

    @commands.command(name="setup")
    @commands.has_permissions(administrator=True)
    async def setup(self, ctx, role: discord.Role = None, price: int = None):
        if not role or not price:
            return await ctx.send(embed=error_embed("❌ Usage: L!setup <role> <price>"))
        guild_data = await db.get_guild(ctx.guild.id)
        guild_data.setdefault("role_shop", []).append({
            "role_id": role.id,
            "price": price,
        })
        await db.save_guild(ctx.guild.id, guild_data)
        await ctx.send(embed=success_embed("✅ Role Added", f"**{role.name}** added to shop for 🍋 {format_number(price)}!"))


async def setup(bot):
    await bot.add_cog(RoleShop(bot))
