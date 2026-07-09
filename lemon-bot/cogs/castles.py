import discord
from discord.ext import commands
import time
import database.db as db
import config
from utils.helpers import format_number, add_lemons, remove_lemons, get_random_int, chance, check_cooldown, set_cooldown
from utils.embeds import lemon_embed, success_embed, error_embed


class Castles(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.group(name="castle", invoke_without_command=True)
    async def castle(self, ctx):
        await ctx.send(embed=error_embed("❌ Usage: L!castle <create|info|rename|list>"))

    @castle.command(name="create")
    async def castle_create(self, ctx, *, name: str = None):
        if not name:
            return await ctx.send(embed=error_embed("❌ Usage: L!castle create <name>"))
        user = await db.get_user(ctx.author.id)
        if user.get("castle"):
            return await ctx.send(embed=error_embed("❌ You already own a castle!"))
        if user["wallet"] < 500:
            return await ctx.send(embed=error_embed("❌ Need 🍋 500!"))
        user["wallet"] -= 500
        castle = {
            "castle_id": str(ctx.author.id),
            "name": name,
            "owner": str(ctx.author.id),
            "buildings": {"walls": 1, "barracks": 0, "farm": 0, "mine": 0},
            "treasury": 0,
            "power": 10,
            "troops": {},
            "weapons": [],
            "guild": str(ctx.guild.id),
        }
        await db.save_castle(str(ctx.author.id), castle)
        user["castle"] = str(ctx.author.id)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🏰 Castle Founded!", f"**{name}** is now your castle!"))

    @castle.command(name="info")
    async def castle_info(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        castle = await db.get_castle(str(target.id))
        if not castle:
            return await ctx.send(embed=error_embed("❌ No castle found!"))
        e = lemon_embed(f"🏰 {castle['name']}")
        e.add_field(name="Power", value=str(castle["power"]), inline=True)
        e.add_field(name="Treasury", value=f"🍋 {format_number(castle['treasury'])}", inline=True)
        b = castle["buildings"]
        e.add_field(name="Walls", value=str(b.get("walls", 0)), inline=True)
        e.add_field(name="Barracks", value=str(b.get("barracks", 0)), inline=True)
        e.add_field(name="Farm", value=str(b.get("farm", 0)), inline=True)
        e.add_field(name="Mine", value=str(b.get("mine", 0)), inline=True)
        await ctx.send(embed=e)

    @castle.command(name="rename")
    async def castle_rename(self, ctx, *, name: str = None):
        if not name:
            return await ctx.send(embed=error_embed("❌ Usage: L!castle rename <name>"))
        user = await db.get_user(ctx.author.id)
        if not user.get("castle"):
            return await ctx.send(embed=error_embed("❌ You don't own a castle!"))
        castle = await db.get_castle(user["castle"])
        castle["name"] = name
        await db.save_castle(user["castle"], castle)
        await ctx.send(embed=success_embed("🏰 Renamed", f"Castle renamed to **{name}**!"))

    @castle.command(name="list")
    async def castle_list(self, ctx):
        castles = await db.get_all_castles()
        server_castles = [c for c in castles.values() if c.get("guild") == str(ctx.guild.id)]
        if not server_castles:
            return await ctx.send(embed=error_embed("❌ No castles in this server!"))
        desc = "\n".join(f"**{c['name']}** — Power: {c['power']} — Owner: <@{c['owner']}>" for c in server_castles)
        await ctx.send(embed=lemon_embed("🏰 Castles", desc))

    @commands.command(name="gather")
    async def gather(self, ctx, resource: str = None):
        if not resource:
            return await ctx.send(embed=error_embed("❌ Usage: L!gather <resource|all>"))
        user = await db.get_user(ctx.author.id)
        if not user.get("castle"):
            return await ctx.send(embed=error_embed("❌ You need a castle!"))
        check = check_cooldown(user, "gather")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        set_cooldown(user, "gather", 900)
        resources = ["wood", "stone", "iron", "food"]
        if resource.lower() == "all":
            gathered = {r: get_random_int(5, 25) for r in resources}
        elif resource.lower() in resources:
            gathered = {resource.lower(): get_random_int(10, 50)}
        else:
            return await ctx.send(embed=error_embed("❌ Valid resources: wood, stone, iron, food"))
        castle = await db.get_castle(user["castle"])
        for r, amt in gathered.items():
            castle.setdefault("resources", {})[r] = castle.get("resources", {}).get(r, 0) + amt
        await db.save_castle(user["castle"], castle)
        desc = "\n".join(f"{r}: +{a}" for r, a in gathered.items())
        await ctx.send(embed=success_embed("⛏️ Gathered Resources", desc))

    @commands.command(name="upgrade")
    async def upgrade(self, ctx, building: str = None):
        if not building:
            return await ctx.send(embed=error_embed("❌ Usage: L!upgrade <building>"))
        user = await db.get_user(ctx.author.id)
        if not user.get("castle"):
            return await ctx.send(embed=error_embed("❌ You need a castle!"))
        castle = await db.get_castle(user["castle"])
        building = building.lower()
        costs = {"walls": 200, "barracks": 300, "farm": 250, "mine": 350}
        if building not in costs:
            return await ctx.send(embed=error_embed("❌ Valid buildings: walls, barracks, farm, mine"))
        level = castle["buildings"].get(building, 0)
        cost = costs[building] * (level + 1)
        if user["wallet"] < cost:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(cost)}"))
        remove_lemons(user, cost)
        castle["buildings"][building] = level + 1
        castle["power"] += 5
        await db.save_user(ctx.author.id, user)
        await db.save_castle(user["castle"], castle)
        await ctx.send(embed=success_embed("⬆️ Upgraded!", f"{building.title()} upgraded to level {level + 1}! Power +5"))

    @commands.group(name="army", invoke_without_command=True)
    async def army(self, ctx):
        user = await db.get_user(ctx.author.id)
        if not user.get("castle"):
            return await ctx.send(embed=error_embed("❌ You need a castle!"))
        castle = await db.get_castle(user["castle"])
        troops = castle.get("troops", {})
        power = sum(troops.values()) * 2
        e = lemon_embed(f"⚔️ {castle['name']} Army")
        e.add_field(name="Infantry", value=str(troops.get("infantry", 0)), inline=True)
        e.add_field(name="Archers", value=str(troops.get("archers", 0)), inline=True)
        e.add_field(name="Cavalry", value=str(troops.get("cavalry", 0)), inline=True)
        e.add_field(name="Siege", value=str(troops.get("siege", 0)), inline=True)
        e.add_field(name="Total Power", value=str(power), inline=True)
        await ctx.send(embed=e)

    @army.command(name="train")
    async def train(self, ctx, troop_type: str = None, amount: int = 1):
        if not troop_type:
            return await ctx.send(embed=error_embed("❌ Usage: L!army train <type> <#>"))
        user = await db.get_user(ctx.author.id)
        if not user.get("castle"):
            return await ctx.send(embed=error_embed("❌ You need a castle!"))
        troop_type = troop_type.lower()
        valid = {"infantry": 100, "archers": 150, "cavalry": 250, "siege": 500}
        if troop_type not in valid:
            return await ctx.send(embed=error_embed("❌ Valid types: infantry, archers, cavalry, siege"))
        cost = valid[troop_type] * amount
        if user["wallet"] < cost:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(cost)}"))
        remove_lemons(user, cost)
        castle = await db.get_castle(user["castle"])
        castle.setdefault("troops", {})[troop_type] = castle.get("troops", {}).get(troop_type, 0) + amount
        castle["power"] += amount * 2
        await db.save_user(ctx.author.id, user)
        await db.save_castle(user["castle"], castle)
        await ctx.send(embed=success_embed("⚔️ Troops Trained", f"+{amount} {troop_type.title()}! Power +{amount * 2}"))

    @commands.command(name="treasury")
    async def treasury(self, ctx):
        user = await db.get_user(ctx.author.id)
        if not user.get("castle"):
            return await ctx.send(embed=error_embed("❌ You need a castle!"))
        castle = await db.get_castle(user["castle"])
        e = lemon_embed("💰 Castle Treasury", f"🍋 {format_number(castle.get('treasury', 0))}")
        e.set_footer(text="Deposit with L!treasury deposit <amount>")
        await ctx.send(embed=e)

    @commands.command(name="castlelb")
    async def castlelb(self, ctx, sort_by: str = "power"):
        castles = await db.get_all_castles()
        server_castles = [c for c in castles.values() if c.get("guild") == str(ctx.guild.id)]
        if sort_by == "treasury":
            server_castles.sort(key=lambda c: c.get("treasury", 0), reverse=True)
        else:
            server_castles.sort(key=lambda c: c.get("power", 0), reverse=True)
        lines = []
        for i, c in enumerate(server_castles[:10], 1):
            medals = ["🥇", "🥈", "🥉"]
            medal = medals[i - 1] if i <= 3 else f"**{i}.**"
            lines.append(f"{medal} **{c['name']}** — Power: {c['power']} — 🍋 {format_number(c.get('treasury', 0))}")
        await ctx.send(embed=lemon_embed("🏆 Castle Leaderboard", "\n".join(lines) if lines else "No castles!"))

    @commands.command(name="bossraid")
    async def bossraid(self, ctx):
        boss_hp = get_random_int(500, 2000)
        e = lemon_embed("🐉 World Boss!", f"A wild boss appeared with **{boss_hp} HP**!\nType `attack` to deal damage!")
        await ctx.send(embed=e)

        def check(m):
            return m.channel.id == ctx.channel.id and m.content.lower() == "attack"

        damage_total = 0
        participants = set()
        while boss_hp > 0:
            try:
                msg = await self.bot.wait_for("message", check=check, timeout=30)
                dmg = get_random_int(10, 100)
                boss_hp -= dmg
                damage_total += dmg
                participants.add(msg.author.id)
                if boss_hp > 0:
                    await msg.reply(f"⚔️ {msg.author.mention} dealt **{dmg}** damage! Boss: **{max(0, boss_hp)} HP**")
            except:
                break
        reward_per = damage_total // max(len(participants), 1)
        await ctx.send(embed=success_embed("🐉 Boss Defeated!", f"Total damage: {damage_total}\nParticipants: {len(participants)}\nEach got 🍋 {format_number(reward_per)}"))


async def setup(bot):
    await bot.add_cog(Castles(bot))
