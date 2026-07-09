import discord
from discord.ext import commands
import time
import database.db as db
import config
from utils.helpers import format_number, add_lemons, remove_lemons, add_xp, progress_bar
from utils.embeds import lemon_embed, success_embed, error_embed


class SkillsQuests(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="skills")
    async def skills(self, ctx, skill_id: str = None):
        user = await db.get_user(ctx.author.id)
        if skill_id:
            skill_id = skill_id.lower()
            if skill_id not in config.SKILLS:
                return await ctx.send(embed=error_embed("❌ Invalid skill!", f"Valid: {', '.join(config.SKILLS.keys())}"))
            skill = config.SKILLS[skill_id]
            level = user.get("skills", {}).get(skill_id, 0)
            if level >= skill["max"]:
                return await ctx.send(embed=error_embed("❌ Max level!"))
            cost = (level + 1) * 500
            if user["wallet"] < cost:
                return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(cost)}"))
            remove_lemons(user, cost)
            user.setdefault("skills", {})[skill_id] = level + 1
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("🧠 Skill Upgraded!", f"**{skill_id}** → Level {level + 1}"))
        e = lemon_embed("🧠 Skill Tree")
        for sid, skill in config.SKILLS.items():
            level = user.get("skills", {}).get(sid, 0)
            bar = progress_bar(level, skill["max"], 5)
            bonus = f"+{level * skill['bonus'] * 100:.0f}%"
            e.add_field(name=f"{sid} (Lv {level}/{skill['max']})", value=f"{bar} {bonus}", inline=False)
        e.set_footer(text="Use L!skills <id> to upgrade (🍋 500 per level)")
        await ctx.send(embed=e)

    @commands.group(name="quests", invoke_without_command=True)
    async def quests(self, ctx):
        user = await db.get_user(ctx.author.id)
        import datetime
        now = datetime.datetime.utcnow()
        last_reset = user.get("quests", {}).get("last_reset")
        if not last_reset or (now - last_reset).days >= 1:
            import random
            all_quests = [
                {"name": "Fish 3 times", "target": "fish", "count": 3, "reward": 500},
                {"name": "Mine 3 times", "target": "mine", "count": 3, "reward": 500},
                {"name": "Work 2 times", "target": "work", "count": 2, "reward": 400},
                {"name": "Commit a crime", "target": "crime", "count": 1, "reward": 300},
                {"name": "Win at slots", "target": "slots_win", "count": 1, "reward": 600},
                {"name": "Dig 5 times", "target": "dig", "count": 5, "reward": 400},
                {"name": "Hunt 3 times", "target": "hunt", "count": 3, "reward": 500},
            ]
            quests = random.sample(all_quests, 3)
            for q in quests:
                q["progress"] = 0
                q["completed"] = False
            user.setdefault("quests", {})["daily"] = quests
            user["quests"]["last_reset"] = now
            await db.save_user(ctx.author.id, user)
        quests = user.get("quests", {}).get("daily", [])
        e = lemon_embed("📋 Daily Quests")
        for q in quests:
            status = "✅" if q.get("completed") else "⬜"
            bar = progress_bar(q.get("progress", 0), q["count"], 5)
            e.add_field(
                name=f"{status} {q['name']}",
                value=f"{bar} {q.get('progress', 0)}/{q['count']} — 🍋 {q['reward']}",
                inline=False,
            )
        e.set_footer(text="Use L!quests claim to claim completed rewards")
        await ctx.send(embed=e)

    @quests.command(name="claim")
    async def quests_claim(self, ctx):
        user = await db.get_user(ctx.author.id)
        quests = user.get("quests", {}).get("daily", [])
        claimed = 0
        total_reward = 0
        for q in quests:
            if q.get("completed") and not q.get("claimed"):
                total_reward += q["reward"]
                q["claimed"] = True
                claimed += 1
        if claimed == 0:
            return await ctx.send(embed=error_embed("❌ No completed quests to claim!"))
        add_lemons(user, total_reward)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("📋 Quests Claimed", f"Claimed {claimed} quests for 🍋 {format_number(total_reward)}!"))

    @commands.command(name="rebirth")
    async def rebirth(self, ctx):
        user = await db.get_user(ctx.author.id)
        if user["level"] < config.REBIRTH["required_level"]:
            return await ctx.send(embed=error_embed("❌ Need level 50!"))
        if user["total_earned"] < config.REBIRTH["required_total"]:
            return await ctx.send(embed=error_embed("❌ Need 🍋 1,000,000 total earned!"))
        user["rebirths"] = user.get("rebirths", 0) + 1
        user["level"] = 1
        user["xp"] = 0
        user["wallet"] = 0
        user["bank"] = 0
        user["bank_tier"] = 0
        user["prestige"] = 0
        user["job"] = None
        user["cooldowns"] = {}
        user["inventory"] = {}
        user["materials"] = {}
        user["gear"] = {}
        user["total_earned"] = 0
        await db.save_user(ctx.author.id, user)
        e = success_embed("🔄 Rebirth!", f"You rebirthed! +{config.REBIRTH['permanent_bonus']*100:.0f}% permanent bonus!\nRebirths: {user['rebirths']}")
        await ctx.send(embed=e)


async def setup(bot):
    await bot.add_cog(SkillsQuests(bot))
