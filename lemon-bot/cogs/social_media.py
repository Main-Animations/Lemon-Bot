import discord
from discord.ext import commands
import database.db as db
from utils.helpers import format_number, add_lemons, get_random_int, chance, check_cooldown, set_cooldown
from utils.embeds import lemon_embed, success_embed, error_embed, warning_embed


class SocialMedia(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="social")
    async def social(self, ctx):
        user = await db.get_user(ctx.author.id)
        s = user.get("social", {})
        e = lemon_embed("📱 Social Media Overview")
        e.add_field(name="🌟 Fame", value=str(s.get("fame", 0)), inline=True)
        lt = s.get("lemontok", {})
        e.add_field(name="📱 LemonTok", value=f"{lt.get('followers', 0)} followers", inline=True)
        lg = s.get("lemongram", {})
        e.add_field(name="📸 LemonGram", value=f"{lg.get('followers', 0)} followers", inline=True)
        ltu = s.get("lemontube", {})
        e.add_field(name="▶️ LemonTube", value=f"{ltu.get('subscribers', 0)} subs", inline=True)
        ltw = s.get("lemontwitch", {})
        e.add_field(name="🟣 LemonTwitch", value=f"{ltw.get('followers', 0)} followers", inline=True)
        lx = s.get("lemonx", {})
        e.add_field(name="𝕏 LemonX", value=f"{lx.get('followers', 0)} followers", inline=True)
        await ctx.send(embed=e)

    @commands.command(name="fame")
    async def fame(self, ctx, global_tab: str = None):
        users = await db.get_all_users()
        sorted_users = sorted(users.items(), key=lambda x: x[1].get("social", {}).get("fame", 0), reverse=True)[:10]
        lines = []
        for i, (uid, u) in enumerate(sorted_users, 1):
            medals = ["🥇", "🥈", "🥉"]
            medal = medals[i - 1] if i <= 3 else f"**{i}.**"
            lines.append(f"{medal} <@{uid}> — Fame: {u.get('social', {}).get('fame', 0)}")
        await ctx.send(embed=lemon_embed("🌟 Fame Leaderboard", "\n".join(lines) if lines else "No fame yet!"))

    @commands.command(name="beef")
    async def beef(self, ctx, target: discord.Member = None):
        if not target:
            return await ctx.send(embed=error_embed("❌ Usage: L!beef @user"))
        if target.id == ctx.author.id:
            return await ctx.send(embed=error_embed("❌ Can't beef yourself!"))
        await ctx.send(embed=warning_embed("⚔️ Beef!", f"{ctx.author.mention} is beefing with {target.mention}! Who will win?"))

    @commands.command(name="lemontok")
    async def lemontok(self, ctx, action: str = None, category: str = None):
        user = await db.get_user(ctx.author.id)
        s = user.setdefault("social", {})
        lt = s.setdefault("lemontok", {"followers": 0, "posts": 0, "verified": False})
        if not action:
            e = lemon_embed("📱 LemonTok Profile")
            e.add_field(name="Followers", value=str(lt.get("followers", 0)), inline=True)
            e.add_field(name="Posts", value=str(lt.get("posts", 0)), inline=True)
            e.add_field(name="Verified", value="✅" if lt.get("verified") else "❌", inline=True)
            return await ctx.send(embed=e)
        if action == "post":
            if not category:
                return await ctx.send(embed=error_embed("❌ Categories: gaming, memes, lifestyle, music, tech, gambling, farming, drama, cooking, sports"))
            check = check_cooldown(user, "lemontok")
            if not check["ready"]:
                from utils.helpers import format_time
                return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
            set_cooldown(user, "lemontok", 600)
            followers = lt.get("followers", 0)
            growth = get_random_int(1, 10 + followers // 100)
            lt["followers"] = followers + growth
            lt["posts"] = lt.get("posts", 0) + 1
            s["fame"] = s.get("fame", 0) + 5
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("📱 LemonTok Post", f"+{growth} followers! Total: {lt['followers']}"))
        if action == "stream":
            check = check_cooldown(user, "lemontok_stream")
            if not check["ready"]:
                from utils.helpers import format_time
                return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
            set_cooldown(user, "lemontok_stream", 7200)
            growth = get_random_int(5, 50)
            lt["followers"] = lt.get("followers", 0) + growth
            s["fame"] = s.get("fame", 0) + 10
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("📱 LemonTok Stream", f"+{growth} followers from stream!"))
        if action == "viral":
            check = check_cooldown(user, "lemontok_viral")
            if not check["ready"]:
                from utils.helpers import format_time
                return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
            set_cooldown(user, "lemontok_viral", 21600)
            if chance(20):
                growth = get_random_int(100, 1000)
                lt["followers"] = lt.get("followers", 0) + growth
                s["fame"] = s.get("fame", 0) + 50
                await db.save_user(ctx.author.id, user)
                return await ctx.send(embed=success_embed("📱 WENT VIRAL!", f"+{growth} followers! Total: {lt['followers']}"))
            else:
                return await ctx.send(embed=error_embed("📱 Not Viral", "Your video didn't go viral this time."))
        await ctx.send(embed=error_embed("❌ Actions: post, stream, viral"))

    @commands.command(name="lemongram")
    async def lemongram(self, ctx, action: str = None, post_type: str = None):
        user = await db.get_user(ctx.author.id)
        s = user.setdefault("social", {})
        lg = s.setdefault("lemongram", {"followers": 0, "posts": 0, "stories": 0, "verified": False})
        if not action:
            e = lemon_embed("📸 LemonGram Profile")
            e.add_field(name="Followers", value=str(lg.get("followers", 0)), inline=True)
            e.add_field(name="Posts", value=str(lg.get("posts", 0)), inline=True)
            e.add_field(name="Verified", value="✅" if lg.get("verified") else "❌", inline=True)
            return await ctx.send(embed=e)
        if action == "upload":
            check = check_cooldown(user, "lemongram")
            if not check["ready"]:
                from utils.helpers import format_time
                return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
            set_cooldown(user, "lemongram", 1800)
            growth = get_random_int(2, 20)
            lg["followers"] = lg.get("followers", 0) + growth
            lg["posts"] = lg.get("posts", 0) + 1
            s["fame"] = s.get("fame", 0) + 3
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("📸 LemonGram", f"+{growth} followers! Total: {lg['followers']}"))
        if action == "story":
            check = check_cooldown(user, "lemongram_story")
            if not check["ready"]:
                from utils.helpers import format_time
                return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
            set_cooldown(user, "lemongram_story", 3600)
            growth = get_random_int(1, 10)
            lg["followers"] = lg.get("followers", 0) + growth
            lg["stories"] = lg.get("stories", 0) + 1
            s["fame"] = s.get("fame", 0) + 2
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("📸 Story Posted", f"+{growth} followers!"))
        await ctx.send(embed=error_embed("❌ Actions: upload, story, feed, like, verify"))

    @commands.command(name="lemontube")
    async def lemontube(self, ctx, action: str = None, video_type: str = None):
        user = await db.get_user(ctx.author.id)
        s = user.setdefault("social", {})
        ltu = s.setdefault("lemontube", {"subscribers": 0, "videos": 0, "monetized": False})
        if not action:
            e = lemon_embed("▶️ LemonTube Channel")
            e.add_field(name="Subscribers", value=str(ltu.get("subscribers", 0)), inline=True)
            e.add_field(name="Videos", value=str(ltu.get("videos", 0)), inline=True)
            e.add_field(name="Monetized", value="✅" if ltu.get("monetized") else "❌", inline=True)
            return await ctx.send(embed=e)
        if action == "upload":
            check = check_cooldown(user, "lemontube")
            if not check["ready"]:
                from utils.helpers import format_time
                return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
            set_cooldown(user, "lemontube", 3600)
            growth = get_random_int(5, 50)
            ltu["subscribers"] = ltu.get("subscribers", 0) + growth
            ltu["videos"] = ltu.get("videos", 0) + 1
            s["fame"] = s.get("fame", 0) + 8
            reward = get_random_int(100, 500) if ltu.get("monetized") else 0
            if reward:
                add_lemons(user, reward)
            await db.save_user(ctx.author.id, user)
            msg = f"+{growth} subscribers!"
            if reward:
                msg += f" Earned 🍋 {format_number(reward)}!"
            return await ctx.send(embed=success_embed("▶️ Video Uploaded", msg))
        if action == "monetize":
            if ltu.get("subscribers", 0) < 1000:
                return await ctx.send(embed=error_embed("❌ Need 1,000 subscribers!"))
            ltu["monetized"] = True
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("▶️ Monetized!", "You can now earn from videos!"))
        await ctx.send(embed=error_embed("❌ Actions: upload, collect, monetize"))

    @commands.command(name="lemontwitch")
    async def lemontwitch(self, ctx, action: str = None, game: str = None):
        user = await db.get_user(ctx.author.id)
        s = user.setdefault("social", {})
        ltw = s.setdefault("lemontwitch", {"followers": 0, "streams": 0, "partner": False})
        if not action:
            e = lemon_embed("🟣 LemonTwitch Channel")
            e.add_field(name="Followers", value=str(ltw.get("followers", 0)), inline=True)
            e.add_field(name="Streams", value=str(ltw.get("streams", 0)), inline=True)
            e.add_field(name="Partner", value="✅" if ltw.get("partner") else "❌", inline=True)
            return await ctx.send(embed=e)
        if action == "stream":
            check = check_cooldown(user, "lemontwitch")
            if not check["ready"]:
                from utils.helpers import format_time
                return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
            set_cooldown(user, "lemontwitch", 10800)
            growth = get_random_int(3, 30)
            ltw["followers"] = ltw.get("followers", 0) + growth
            ltw["streams"] = ltw.get("streams", 0) + 1
            s["fame"] = s.get("fame", 0) + 6
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("🟣 Stream Complete", f"+{growth} followers!"))
        if action == "partner":
            if ltw.get("followers", 0) < 5000:
                return await ctx.send(embed=error_embed("❌ Need 5,000 followers!"))
            ltw["partner"] = True
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("🟣 Partner!", "You are now a LemonTwitch partner!"))
        await ctx.send(embed=error_embed("❌ Actions: stream, collect, partner"))

    @commands.command(name="lemonx")
    async def lemonx(self, ctx, action: str = None):
        user = await db.get_user(ctx.author.id)
        s = user.setdefault("social", {})
        lx = s.setdefault("lemonx", {"followers": 0, "tweets": 0, "bluecheck": False})
        if not action:
            e = lemon_embed("𝕏 LemonX Profile")
            e.add_field(name="Followers", value=str(lx.get("followers", 0)), inline=True)
            e.add_field(name="Tweets", value=str(lx.get("tweets", 0)), inline=True)
            e.add_field(name="Blue Check", value="✅" if lx.get("bluecheck") else "❌", inline=True)
            return await ctx.send(embed=e)
        if action == "tweet":
            check = check_cooldown(user, "lemonx")
            if not check["ready"]:
                from utils.helpers import format_time
                return await ctx.send(embed=error_embed("⏰ Cooldown", f"Wait **{format_time(check['remaining'])}**"))
            set_cooldown(user, "lemonx", 600)
            growth = get_random_int(1, 15)
            lx["followers"] = lx.get("followers", 0) + growth
            lx["tweets"] = lx.get("tweets", 0) + 1
            s["fame"] = s.get("fame", 0) + 4
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("𝕏 Tweeted", f"+{growth} followers!"))
        if action == "bluecheck":
            if user["wallet"] < 5000:
                return await ctx.send(embed=error_embed("❌ Need 🍋 5,000!"))
            from utils.helpers import remove_lemons
            remove_lemons(user, 5000)
            lx["bluecheck"] = True
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("𝕏 Blue Check", "You're verified! 🍋 5,000 spent."))
        await ctx.send(embed=error_embed("❌ Actions: tweet, retweet, bluecheck"))


async def setup(bot):
    await bot.add_cog(SocialMedia(bot))
