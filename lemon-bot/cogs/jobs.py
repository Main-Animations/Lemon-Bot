import discord
from discord.ext import commands
import database.db as db
import config
from utils.helpers import format_number, add_lemons, check_cooldown, set_cooldown, get_random_int, chance, get_skill_bonus
from utils.embeds import lemon_embed, success_embed, error_embed


class Jobs(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="jobs")
    async def jobs(self, ctx):
        e = lemon_embed("💼 Available Jobs")
        tier_emoji = {"common": "⬜", "uncommon": "🟩", "rare": "🟦", "best": "🟨"}
        for job in config.JOBS:
            emoji = tier_emoji.get(job["tier"], "⬜")
            chance_text = f" ({int(job.get('apply_chance', 1) * 100)}% accept)" if "apply_chance" in job else ""
            e.add_field(
                name=f"{emoji} {job['name']}",
                value=f"🍋 {job['min_pay']}–{job['max_pay']}{chance_text}",
                inline=True,
            )
        e.set_footer(text="Use L!apply <job> to apply")
        await ctx.send(embed=e)

    @commands.command(name="apply")
    async def apply(self, ctx, *, job_name: str = None):
        if not job_name:
            return await ctx.send(embed=error_embed("❌ Usage: L!apply <job>"))
        user = await db.get_user(ctx.author.id)
        if user.get("job"):
            return await ctx.send(embed=error_embed("❌ Already employed!", f"Quit with `L!resign` first"))
        job_name = job_name.title()
        job = next((j for j in config.JOBS if j["name"] == job_name), None)
        if not job:
            return await ctx.send(embed=error_embed("❌ Job not found!", "Use `L!jobs` to see available jobs"))
        apply_chance = job.get("apply_chance", 1.0)
        if not chance(apply_chance * 100):
            return await ctx.send(embed=error_embed("❌ Application Rejected", f"The {job_name} position didn't work out. Try again!"))
        user["job"] = job_name
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("💼 Hired!", f"You are now a **{job_name}**! Use `L!work` to earn."))

    @commands.command(name="work")
    async def work(self, ctx):
        user = await db.get_user(ctx.author.id)
        if not user.get("job"):
            return await ctx.send(embed=error_embed("❌ No job!", "Apply with `L!apply <job>`"))
        check = check_cooldown(user, "work")
        if not check["ready"]:
            from utils.helpers import format_time
            return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
        job = next((j for j in config.JOBS if j["name"] == user["job"]), None)
        if not job:
            return await ctx.send(embed=error_embed("❌ Job not found"))
        set_cooldown(user, "work", 1800)
        skill_bonus = get_skill_bonus(user, "work_income")
        base_pay = get_random_int(job["min_pay"], job["max_pay"])
        pay = int(base_pay * (1 + skill_bonus))
        add_lemons(user, pay)
        from utils.helpers import add_xp
        add_xp(user, 30)
        await db.save_user(ctx.author.id, user)
        e = success_embed("💼 Work Complete!", f"You worked as **{job['name']}** and earned 🍋 {format_number(pay)}!")
        await ctx.send(embed=e)

    @commands.command(name="resign")
    async def resign(self, ctx):
        user = await db.get_user(ctx.author.id)
        if not user.get("job"):
            return await ctx.send(embed=error_embed("❌ No job to resign from!"))
        job_name = user["job"]
        user["job"] = None
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("💼 Resigned", f"You quit your job as **{job_name}**."))


async def setup(bot):
    await bot.add_cog(Jobs(bot))
