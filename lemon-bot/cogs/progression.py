import discord
from discord.ext import commands
import database.db as db
import config
from utils.helpers import format_number, progress_bar, add_lemons, remove_lemons, add_xp
from utils.embeds import lemon_embed, success_embed, error_embed


class Progression(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="rank")
    async def rank(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        xp_needed = user["level"] * 100
        bar = progress_bar(user["xp"], xp_needed, 15)
        e = lemon_embed(f"📊 {target.display_name}'s Rank")
        e.add_field(name="Level", value=str(user["level"]), inline=True)
        e.add_field(name="XP", value=f"{user['xp']}/{xp_needed}", inline=True)
        e.add_field(name="Prestige", value=str(user["prestige"]), inline=True)
        e.add_field(name="Progress", value=f"{bar} {user['xp']}/{xp_needed}", inline=False)
        await ctx.send(embed=e)

    @commands.command(name="prestige")
    async def prestige(self, ctx):
        user = await db.get_user(ctx.author.id)
        if user["level"] < config.PRESTIGE["required_level"]:
            return await ctx.send(embed=error_embed("❌ Need level 20!"))
        user["prestige"] = user.get("prestige", 0) + 1
        user["level"] = 1
        user["xp"] = 0
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("⭐ Prestige!", f"Prestige {user['prestige']}! +{user['prestige']*10}% bonus"))

    @commands.group(name="battlepass", invoke_without_command=True)
    async def battlepass(self, ctx):
        user = await db.get_user(ctx.author.id)
        e = lemon_embed("🎫 Battle Pass")
        for tier, reward in sorted(config.BATTLEPASS_TIERS.items()):
            claimed = user.get("battlepass", {}).get(str(tier), False)
            status = "✅" if claimed else "⬜"
            e.add_field(
                name=f"{status} Tier {tier}",
                value=f"{reward['desc']}" if isinstance(reward, dict) else f"🍋 {format_number(reward)}",
                inline=True,
            )
        e.set_footer(text="Use L!battlepass claim <tier> to claim")
        await ctx.send(embed=e)

    @battlepass.command(name="claim")
    async def battlepass_claim(self, ctx, tier: int = None):
        if not tier:
            return await ctx.send(embed=error_embed("❌ Usage: L!battlepass claim <tier>"))
        user = await db.get_user(ctx.author.id)
        if user["level"] < tier:
            return await ctx.send(embed=error_embed("❌ Not high enough level!"))
        if user.get("battlepass", {}).get(str(tier)):
            return await ctx.send(embed=error_embed("❌ Already claimed!"))
        reward = config.BATTLEPASS_TIERS.get(tier)
        if not reward:
            return await ctx.send(embed=error_embed("❌ Invalid tier!"))
        user.setdefault("battlepass", {})[str(tier)] = True
        if isinstance(reward["reward"], int):
            add_lemons(user, reward["reward"])
        else:
            user.setdefault("inventory", {})[reward["reward"]] = user.get("inventory", {}).get(reward["reward"], 0) + 1
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🎫 Claimed!", f"Tier {tier}: {reward['desc']}"))

    @commands.group(name="factory", invoke_without_command=True)
    async def factory(self, ctx):
        user = await db.get_user(ctx.author.id)
        f = user.get("factory", {})
        e = lemon_embed("🏭 Factory")
        e.add_field(name="Workers", value=str(f.get("workers", 0)), inline=True)
        e.add_field(name="Managers", value=str(f.get("managers", 0)), inline=True)
        e.add_field(name="Technicians", value=str(f.get("technicians", 0)), inline=True)
        e.add_field(name="Warehouse", value=f"Lv {f.get('warehouse_level', 0)}", inline=True)
        e.add_field(name="Lab", value=f"Lv {f.get('lab_level', 0)}", inline=True)
        e.add_field(name="Name", value=f.get("name", "My Factory"), inline=True)
        e.set_footer(text="Use L!factory hire/collect/upgrade")
        await ctx.send(embed=e)

    @factory.command(name="hire")
    async def factory_hire(self, ctx, staff_type: str = None):
        if not staff_type:
            return await ctx.send(embed=error_embed("❌ Usage: L!factory hire <worker|manager|technician>"))
        user = await db.get_user(ctx.author.id)
        f = user.setdefault("factory", {})
        staff_type = staff_type.lower()
        if staff_type == "worker":
            cost = config.FACTORY["worker"]["cost"]
            if user["wallet"] < cost:
                return await ctx.send(embed=error_embed("❌ Need 🍋 2,000!"))
            remove_lemons(user, cost)
            f["workers"] = f.get("workers", 0) + 1
        elif staff_type == "manager":
            cost = config.FACTORY["manager"]["cost"]
            if f.get("managers", 0) >= config.FACTORY["manager"]["max"]:
                return await ctx.send(embed=error_embed("❌ Max managers!"))
            if user["wallet"] < cost:
                return await ctx.send(embed=error_embed("❌ Need 🍋 5,000!"))
            remove_lemons(user, cost)
            f["managers"] = f.get("managers", 0) + 1
        elif staff_type == "technician":
            cost = config.FACTORY["technician"]["cost"]
            if f.get("technicians", 0) >= config.FACTORY["technician"]["max"]:
                return await ctx.send(embed=error_embed("❌ Max technicians!"))
            if user["wallet"] < cost:
                return await ctx.send(embed=error_embed("❌ Need 🍋 3,000!"))
            remove_lemons(user, cost)
            f["technicians"] = f.get("technicians", 0) + 1
        else:
            return await ctx.send(embed=error_embed("❌ Valid types: worker, manager, technician"))
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🏭 Hired", f"Hired a {staff_type}!"))

    @factory.command(name="collect")
    async def factory_collect(self, ctx):
        user = await db.get_user(ctx.author.id)
        f = user.get("factory", {})
        workers = f.get("workers", 0)
        managers = f.get("managers", 0)
        base_rate = config.FACTORY["worker"]["rate"] * workers
        manager_bonus = config.FACTORY["manager"]["rate"] * managers
        lab_bonus = f.get("lab_level", 0) * config.FACTORY["lab"]["bonus_per_level"]
        total_rate = base_rate + manager_bonus + lab_bonus
        earnings = total_rate * 60
        if f.get("marketing"):
            earnings = int(earnings * 1.5)
            f["marketing"] = False
        add_lemons(user, earnings)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🏭 Collected", f"Earned 🍋 {format_number(earnings)}!"))

    @factory.command(name="upgrade")
    async def factory_upgrade(self, ctx, upgrade_type: str = None):
        if not upgrade_type:
            return await ctx.send(embed=error_embed("❌ Usage: L!factory upgrade <warehouse|lab>"))
        user = await db.get_user(ctx.author.id)
        f = user.setdefault("factory", {})
        if upgrade_type.lower() == "warehouse":
            cost = config.FACTORY["warehouse"]["cost"]
            level = f.get("warehouse_level", 0)
            if user["wallet"] < cost:
                return await ctx.send(embed=error_embed("❌ Need 🍋 50,000!"))
            remove_lemons(user, cost)
            f["warehouse_level"] = level + 1
        elif upgrade_type.lower() == "lab":
            cost = config.FACTORY["lab"]["cost"]
            level = f.get("lab_level", 0)
            if level >= config.FACTORY["lab"]["max_level"]:
                return await ctx.send(embed=error_embed("❌ Max lab level!"))
            if user["wallet"] < cost:
                return await ctx.send(embed=error_embed("❌ Need 🍋 75,000!"))
            remove_lemons(user, cost)
            f["lab_level"] = level + 1
        else:
            return await ctx.send(embed=error_embed("❌ Valid: warehouse, lab"))
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🏭 Upgraded", f"{upgrade_type.title()} upgraded!"))

    @commands.command(name="achievements")
    async def achievements(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        e = lemon_embed(f"🏆 {target.display_name}'s Achievements")
        achievements = [
            ("💰 First 1K", user.get("total_earned", 0) >= 1000),
            ("💰 10K Club", user.get("total_earned", 0) >= 10000),
            ("💰 100K Rich", user.get("total_earned", 0) >= 100000),
            ("💰 Millionaire", user.get("total_earned", 0) >= 1000000),
            ("⛏️ Worker", user.get("job") is not None),
            ("🏰 Castle Owner", user.get("castle") is not None),
            ("⚔️ Gang Member", user.get("gang") is not None),
            ("📱 Social Star", user.get("social", {}).get("fame", 0) >= 100),
        ]
        desc = "\n".join(f"{'✅' if unlocked else '⬜'} {name}" for name, unlocked in achievements)
        e.description = desc
        await ctx.send(embed=e)


async def setup(bot):
    await bot.add_cog(Progression(bot))
