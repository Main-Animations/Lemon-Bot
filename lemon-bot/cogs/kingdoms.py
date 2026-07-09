import discord
from discord.ext import commands
import database.db as db
from utils.helpers import format_number, remove_lemons
from utils.embeds import lemon_embed, success_embed, error_embed


class Kingdoms(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="kingdom", invoke_without_command=True)
    async def kingdom(self, ctx):
        await ctx.send(embed=error_embed("❌ Usage: L!kingdom <create|join|info|list>"))

    @kingdom.command(name="create")
    async def kingdom_create(self, ctx, *, name: str = None):
        if not name:
            return await ctx.send(embed=error_embed("❌ Usage: L!kingdom create <name>"))
        user = await db.get_user(ctx.author.id)
        if user.get("kingdom"):
            return await ctx.send(embed=error_embed("❌ Already in a kingdom!"))
        if user["wallet"] < 2000:
            return await ctx.send(embed=error_embed("❌ Need 🍋 2,000!"))
        remove_lemons(user, 2000)
        kingdom = {
            "kingdom_id": name.lower().replace(" ", "_"),
            "name": name,
            "king": str(ctx.author.id),
            "members": [str(ctx.author.id)],
            "guild": str(ctx.guild.id),
        }
        await db.save_kingdom(kingdom["kingdom_id"], kingdom)
        user["kingdom"] = kingdom["kingdom_id"]
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("👑 Kingdom Founded!", f"**{name}** is now your kingdom!"))

    @kingdom.command(name="join")
    async def kingdom_join(self, ctx, *, name: str = None):
        if not name:
            return await ctx.send(embed=error_embed("❌ Usage: L!kingdom join <name>"))
        user = await db.get_user(ctx.author.id)
        if user.get("kingdom"):
            return await ctx.send(embed=error_embed("❌ Already in a kingdom!"))
        kingdoms = await db.get_all_kingdoms()
        kingdom = next((k for k in kingdoms.values() if k["name"].lower() == name.lower()), None)
        if not kingdom:
            return await ctx.send(embed=error_embed("❌ Kingdom not found!"))
        kingdom["members"].append(str(ctx.author.id))
        await db.save_kingdom(kingdom["kingdom_id"], kingdom)
        user["kingdom"] = kingdom["kingdom_id"]
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("👑 Joined Kingdom", f"You joined **{kingdom['name']}**!"))

    @kingdom.command(name="info")
    async def kingdom_info(self, ctx, *, name: str = None):
        kingdoms = await db.get_all_kingdoms()
        if name:
            kingdom = next((k for k in kingdoms.values() if k["name"].lower() == name.lower()), None)
        else:
            user = await db.get_user(ctx.author.id)
            if not user.get("kingdom"):
                return await ctx.send(embed=error_embed("❌ Not in a kingdom!"))
            kingdom = kingdoms.get(user["kingdom"])
        if not kingdom:
            return await ctx.send(embed=error_embed("❌ Kingdom not found!"))
        e = lemon_embed(f"👑 {kingdom['name']}")
        e.add_field(name="King", value=f"<@{kingdom['king']}>", inline=True)
        e.add_field(name="Members", value=str(len(kingdom["members"])), inline=True)
        await ctx.send(embed=e)

    @kingdom.command(name="list")
    async def kingdom_list(self, ctx):
        kingdoms = await db.get_all_kingdoms()
        server_kingdoms = [k for k in kingdoms.values() if k.get("guild") == str(ctx.guild.id)]
        if not server_kingdoms:
            return await ctx.send(embed=error_embed("❌ No kingdoms in this server!"))
        desc = "\n".join(f"**{k['name']}** — King: <@{k['king']}> — Members: {len(k['members'])}" for k in server_kingdoms)
        await ctx.send(embed=lemon_embed("👑 Kingdoms", desc))

    @commands.group(name="alliance", invoke_without_command=True)
    async def alliance(self, ctx):
        await ctx.send(embed=error_embed("❌ Usage: L!alliance <create|invite>"))

    @alliance.command(name="create")
    async def alliance_create(self, ctx, *, name: str = None):
        if not name:
            return await ctx.send(embed=error_embed("❌ Usage: L!alliance create <name>"))
        user = await db.get_user(ctx.author.id)
        if user.get("alliance"):
            return await ctx.send(embed=error_embed("❌ Already in an alliance!"))
        user["alliance"] = name.lower().replace(" ", "_")
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🤝 Alliance Created", f"**{name}** alliance formed!"))

    @alliance.command(name="invite")
    async def alliance_invite(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!alliance invite @user"))
        user = await db.get_user(ctx.author.id)
        if not user.get("alliance"):
            return await ctx.send(embed=error_embed("❌ You're not in an alliance!"))
        target_user = await db.get_user(target.id)
        if target_user.get("alliance"):
            return await ctx.send(embed=error_embed("❌ They're already in an alliance!"))
        target_user["alliance"] = user["alliance"]
        await db.save_user(target.id, target_user)
        await ctx.send(embed=success_embed("🤝 Alliance Invite", f"{target.mention} joined your alliance!"))


async def setup(bot):
    await bot.add_cog(Kingdoms(bot))
