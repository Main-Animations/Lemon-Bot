import discord
from discord.ext import commands
import time
import database.db as db
from utils.helpers import format_number, add_lemons, remove_lemons, get_random_int, chance, check_cooldown, set_cooldown
from utils.embeds import lemon_embed, success_embed, error_embed


class Gangs(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="gang", invoke_without_command=True)
    async def gang(self, ctx):
        await ctx.send(embed=error_embed("❌ Usage: L!gang <create|info|invite|join|leave|kick|transfer|disband|rename>"))

    @gang.command(name="create")
    async def gang_create(self, ctx, *, name: str = None):
        if not name:
            return await ctx.send(embed=error_embed("❌ Usage: L!gang create <name>"))
        user = await db.get_user(ctx.author.id)
        if user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Already in a gang!"))
        if user["wallet"] < 1000:
            return await ctx.send(embed=error_embed("❌ Need 🍋 1,000!"))
        remove_lemons(user, 1000)
        gang_id = name.lower().replace(" ", "_")
        gang = {
            "gang_id": gang_id,
            "name": name,
            "leader": str(ctx.author.id),
            "members": {str(ctx.author.id): "leader"},
            "bank": 0,
            "level": 1,
            "xp": 0,
            "upgrades": {},
            "items": [],
            "territories": [],
            "guild": str(ctx.guild.id),
        }
        await db.save_gang(gang_id, gang)
        user["gang"] = gang_id
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("⚔️ Gang Created!", f"**{name}** is now your gang!"))

    @gang.command(name="info")
    async def gang_info(self, ctx, *, name: str = None):
        gangs = await db.get_all_gangs()
        if name:
            gang = gangs.get(name.lower().replace(" ", "_"))
        else:
            user = await db.get_user(ctx.author.id)
            if not user.get("gang"):
                return await ctx.send(embed=error_embed("❌ Not in a gang!"))
            gang = gangs.get(user["gang"])
        if not gang:
            return await ctx.send(embed=error_embed("❌ Gang not found!"))
        e = lemon_embed(f"⚔️ {gang['name']}")
        e.add_field(name="Leader", value=f"<@{gang['leader']}>", inline=True)
        e.add_field(name="Level", value=str(gang["level"]), inline=True)
        e.add_field(name="Bank", value=f"🍋 {format_number(gang['bank'])}", inline=True)
        e.add_field(name="Members", value=str(len(gang["members"])), inline=True)
        e.add_field(name="Territories", value=str(len(gang.get("territories", []))), inline=True)
        await ctx.send(embed=e)

    @gang.command(name="invite")
    async def gang_invite(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!gang invite @user"))
        user = await db.get_user(ctx.author.id)
        if not user.get("gang"):
            return await ctx.send(embed=error_embed("❌ You're not in a gang!"))
        role = user.get("gang", "") and "leader"
        gangs = await db.get_all_gangs()
        gang = gangs.get(user["gang"])
        if not gang or gang["members"].get(str(ctx.author.id)) not in ["leader", "coleader"]:
            return await ctx.send(embed=error_embed("❌ Only Leader/Co-Leader can invite!"))
        target_user = await db.get_user(target.id)
        if target_user.get("gang"):
            return await ctx.send(embed=error_embed("❌ They're already in a gang!"))
        gang["members"][str(target.id)] = "member"
        await db.save_gang(gang["gang_id"], gang)
        await ctx.send(embed=success_embed("⚔️ Invited", f"{target.mention} joined **{gang['name']}**!"))

    @gang.command(name="join")
    async def gang_join(self, ctx, *, name: str = None):
        if not name:
            return await ctx.send(embed=error_embed("❌ Usage: L!gang join <name>"))
        user = await db.get_user(ctx.author.id)
        if user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Already in a gang!"))
        gangs = await db.get_all_gangs()
        gang = gangs.get(name.lower().replace(" ", "_"))
        if not gang:
            return await ctx.send(embed=error_embed("❌ Gang not found!"))
        gang["members"][str(ctx.author.id)] = "member"
        await db.save_gang(gang["gang_id"], gang)
        user["gang"] = gang["gang_id"]
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("⚔️ Joined Gang", f"You joined **{gang['name']}**!"))

    @gang.command(name="leave")
    async def gang_leave(self, ctx):
        user = await db.get_user(ctx.author.id)
        if not user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Not in a gang!"))
        gangs = await db.get_all_gangs()
        gang = gangs.get(user["gang"])
        if gang:
            gang["members"].pop(str(ctx.author.id), None)
            await db.save_gang(gang["gang_id"], gang)
        user["gang"] = None
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("⚔️ Left Gang", "You left your gang."))

    @gang.command(name="kick")
    async def gang_kick(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!gang kick @user"))
        user = await db.get_user(ctx.author.id)
        if not user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Not in a gang!"))
        gangs = await db.get_all_gangs()
        gang = gangs.get(user["gang"])
        if not gang or gang["members"].get(str(ctx.author.id)) not in ["leader", "coleader"]:
            return await ctx.send(embed=error_embed("❌ Permission denied!"))
        gang["members"].pop(str(target.id), None)
        await db.save_gang(gang["gang_id"], gang)
        target_user = await db.get_user(target.id)
        target_user["gang"] = None
        await db.save_user(target.id, target_user)
        await ctx.send(embed=success_embed("⚔️ Kicked", f"{target.mention} was kicked from the gang."))

    @gang.command(name="disband")
    async def gang_disband(self, ctx):
        user = await db.get_user(ctx.author.id)
        if not user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Not in a gang!"))
        gangs = await db.get_all_gangs()
        gang = gangs.get(user["gang"])
        if not gang or gang["leader"] != str(ctx.author.id):
            return await ctx.send(embed=error_embed("❌ Only the Leader can disband!"))
        for mid in gang["members"]:
            member_user = await db.get_user(int(mid))
            member_user["gang"] = None
            await db.save_user(int(mid), member_user)
        await db.save_gang(gang["gang_id"], None)
        user["gang"] = None
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("⚔️ Disbanded", "Your gang has been disbanded."))

    @gang.command(name="transfer")
    async def gang_transfer(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!gang transfer @user"))
        user = await db.get_user(ctx.author.id)
        if not user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Not in a gang!"))
        gangs = await db.get_all_gangs()
        gang = gangs.get(user["gang"])
        if not gang or gang["leader"] != str(ctx.author.id):
            return await ctx.send(embed=error_embed("❌ Only the Leader can transfer!"))
        gang["members"][str(target.id)] = "leader"
        gang["members"][str(ctx.author.id)] = "coleader"
        gang["leader"] = str(target.id)
        await db.save_gang(gang["gang_id"], gang)
        await ctx.send(embed=success_embed("⚔️ Transferred", f"Leadership transferred to {target.mention}!"))

    @gang.command(name="rename")
    async def gang_rename(self, ctx, *, name: str = None):
        if not name:
            return await ctx.send(embed=error_embed("❌ Usage: L!gang rename <name>"))
        user = await db.get_user(ctx.author.id)
        if not user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Not in a gang!"))
        gangs = await db.get_all_gangs()
        gang = gangs.get(user["gang"])
        if not gang or gang["leader"] != str(ctx.author.id):
            return await ctx.send(embed=error_embed("❌ Only the Leader can rename!"))
        gang["name"] = name
        await db.save_gang(gang["gang_id"], gang)
        await ctx.send(embed=success_embed("⚔️ Renamed", f"Gang renamed to **{name}**!"))

    @commands.command(name="gdeposit")
    async def gdeposit(self, ctx, amount: str = None):
        if not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!gdeposit <amount>"))
        user = await db.get_user(ctx.author.id)
        if not user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Not in a gang!"))
        from utils.helpers import parse_amount
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        gangs = await db.get_all_gangs()
        gang = gangs.get(user["gang"])
        user["wallet"] -= val
        gang["bank"] += val
        await db.save_user(ctx.author.id, user)
        await db.save_gang(gang["gang_id"], gang)
        await ctx.send(embed=success_embed("💰 Deposited", f"🍋 {format_number(val)} deposited into gang bank!"))

    @commands.command(name="ganglist")
    async def ganglist(self, ctx):
        gangs = await db.get_all_gangs()
        server_gangs = [g for g in gangs.values() if g.get("guild") == str(ctx.guild.id)]
        if not server_gangs:
            return await ctx.send(embed=error_embed("❌ No gangs in this server!"))
        desc = "\n".join(f"**{g['name']}** — Level: {g['level']} — Members: {len(g['members'])}" for g in server_gangs)
        await ctx.send(embed=lemon_embed("⚔️ Gangs", desc))

    @commands.command(name="ganglb")
    async def ganglb(self, ctx, sort_by: str = "bank"):
        gangs = await db.get_all_gangs()
        server_gangs = [g for g in gangs.values() if g.get("guild") == str(ctx.guild.id)]
        if sort_by == "members":
            server_gangs.sort(key=lambda g: len(g["members"]), reverse=True)
        elif sort_by == "level":
            server_gangs.sort(key=lambda g: g["level"], reverse=True)
        else:
            server_gangs.sort(key=lambda g: g["bank"], reverse=True)
        lines = []
        for i, g in enumerate(server_gangs[:10], 1):
            medals = ["🥇", "🥈", "🥉"]
            medal = medals[i - 1] if i <= 3 else f"**{i}.**"
            lines.append(f"{medal} **{g['name']}** — {sort_by.title()}: {g['bank'] if sort_by == 'bank' else g['level'] if sort_by == 'level' else len(g['members'])}")
        await ctx.send(embed=lemon_embed("🏆 Gang Leaderboard", "\n".join(lines) if lines else "No gangs!"))

    @commands.command(name="heist")
    async def heist(self, ctx):
        user = await db.get_user(ctx.author.id)
        if not user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Must be in a gang!"))
        check = check_cooldown(user, "heist")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        set_cooldown(user, "heist", 7200)
        reward = get_random_int(1000, 5000)
        add_lemons(user, reward)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🏦 Heist Complete!", f"Your gang earned 🍋 {format_number(reward)}!"))

    @commands.command(name="raid")
    async def raid(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!raid @user"))
        user = await db.get_user(ctx.author.id)
        check = check_cooldown(user, "raid")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        victim = await db.get_user(target.id)
        if victim["wallet"] <= 0:
            return await ctx.send(embed=error_embed("❌ They have nothing!"))
        set_cooldown(user, "raid", 3600)
        if chance(40):
            stolen = get_random_int(100, min(500, victim["wallet"]))
            victim["wallet"] -= stolen
            user["wallet"] += stolen
            await db.save_user(ctx.author.id, user)
            await db.save_user(target.id, victim)
            await ctx.send(embed=success_embed("⚔️ Raid Successful!", f"Stole 🍋 {format_number(stolen)} from {target.mention}!"))
        else:
            fine = get_random_int(100, 500)
            remove_lemons(user, fine)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=error_embed("❌ Raid Failed!", f"You lost 🍋 {format_number(fine)}!"))

    @commands.group(name="bounty", invoke_without_command=True)
    async def bounty(self, ctx):
        bounties = await db.get_bounties()
        if not bounties:
            return await ctx.send(embed=lemon_embed("💰 Bounties", "No active bounties!"))
        desc = "\n".join(f"<@{b['target']}> — 🍋 {format_number(b['reward'])} — Set by <@{b['setter']}>" for b in bounties[:10])
        await ctx.send(embed=lemon_embed("💰 Active Bounties", desc))

    @bounty.command(name="set")
    async def bounty_set(self, ctx, target: discord.Member = None, amount: str = None):
        if not target or not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!bounty set @user <amount>"))
        user = await db.get_user(ctx.author.id)
        from utils.helpers import parse_amount
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        remove_lemons(user, val)
        await db.save_user(ctx.author.id, user)
        bounty = {"target": str(target.id), "reward": val, "setter": str(ctx.author.id)}
        await db.save_bounty(bounty)
        await ctx.send(embed=success_embed("💰 Bounty Set", f"Placed 🍋 {format_number(val)} bounty on {target.mention}!"))

    @bounty.command(name="steal")
    async def bounty_steal(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!bounty steal @user"))
        user = await db.get_user(ctx.author.id)
        check = check_cooldown(user, "bounty_steal")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        bounties = await db.get_bounties()
        bounty = next((b for b in bounties if b["target"] == str(target.id)), None)
        if not bounty:
            return await ctx.send(embed=error_embed("❌ No bounty on this user!"))
        set_cooldown(user, "bounty_steal", 1800)
        if chance(30):
            add_lemons(user, bounty["reward"])
            await db.save_user(ctx.author.id, user)
            await db.remove_bounty(bounty["_id"])
            await ctx.send(embed=success_embed("💰 Bounty Collected", f"You collected 🍋 {format_number(bounty['reward'])}!"))
        else:
            await ctx.send(embed=error_embed("❌ Failed", "Couldn't collect the bounty!"))

    @commands.command(name="territory")
    async def territory(self, ctx):
        await ctx.send(embed=lemon_embed("🗺️ Territories", "Use `L!territory attack <name>` to conquer!"))

    @commands.command(name="gangwar")
    async def gangwar(self, ctx, target_gang: str = None):
        if not target_gang:
            return await ctx.send(embed=error_embed("❌ Usage: L!gangwar <gang name>"))
        user = await db.get_user(ctx.author.id)
        if not user.get("gang"):
            return await ctx.send(embed=error_embed("❌ Must be in a gang!"))
        check = check_cooldown(user, "gangwar")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        set_cooldown(user, "gangwar", 14400)
        await ctx.send(embed=success_embed("⚔️ Gang War!", f"War declared on **{target_gang}**!"))

    @commands.command(name="gquest")
    async def gquest(self, ctx):
        await ctx.send(embed=lemon_embed("📋 Gang Quests", "Complete gang activities to earn rewards!"))


async def setup(bot):
    await bot.add_cog(Gangs(bot))
