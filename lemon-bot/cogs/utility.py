import discord
from discord.ext import commands
from discord.ui import Select, View, Button
import time
import database.db as db
import config
from utils.embeds import lemon_embed, success_embed, error_embed

START_TIME = time.time()
BOT_ID = "1495106465512554678"
INVITE_LINK = f"https://discord.com/api/oauth2/authorize?client_id=1495106465512554678&permissions=8&scope=bot"
VOTE_LINK = "https://top.gg/bot/1495106465512554678"
SUPPORT_LINK = "https://discord.com/invite/y323db5UQG"
DASHBOARD_LINK = "http://localhost:3000"
BOT_AVATAR = "https://cdn.discordapp.com/embed/avatars/0.png"


COMMANDS_BY_CATEGORY = {
    "📋 Utility": {
        "help": "Show all commands or details for a specific command",
        "ping": "Check bot latency and connection quality",
        "info": "About LemonBot, ToS, Privacy Policy",
        "invite": "Get the bot invite link",
        "vote": "Vote for LemonBot on Top.gg",
        "support": "Join the support server",
        "dashboard": "Open the web dashboard",
        "stats": "View your stats",
    },
    "💰 Economy": {
        "bal": "Check your lemon balance",
        "dep": "Deposit lemons into your bank",
        "with": "Withdraw lemons from your bank",
        "pay": "Send lemons to another user",
        "daily": "Claim your daily reward",
        "weekly": "Claim your weekly reward",
        "streak": "Check your daily streak",
        "lb": "View the global leaderboard",
        "baltop": "Top balances leaderboard",
        "upgradebank": "Upgrade your bank storage",
        "cooldowns": "Check all active cooldowns",
    },
    "⛏️ Earning": {
        "fish": "Go fishing for lemons",
        "mine": "Mine lemons from the ground",
        "hunt": "Hunt for wild lemons",
        "dig": "Dig for buried lemons",
        "scavenge": "Scavenge the streets",
        "beg": "Beg for spare lemons",
        "squeeze": "Squeeze lemons for profit",
        "explore": "Explore the wilderness",
    },
    "🕵️ Crime": {
        "rob": "Rob another user",
        "bankheist": "Organize a bank heist",
        "crime": "Commit a random crime",
        "smuggle": "Smuggle contraband",
        "wanted": "View the wanted list",
        "wantedlb": "Top wanted criminals",
        "laylow": "Lay low to reduce wanted level",
        "bribe": "Bribe the authorities",
        "scanner": "Scan for vulnerabilities",
        "jail": "View jail status",
        "bail": "Pay bail to get out of jail",
    },
    "💼 Jobs": {
        "jobs": "View available jobs",
        "apply": "Apply for a job",
        "work": "Work your shift",
        "resign": "Quit your job",
    },
    "🎰 Casino": {
        "gamble": "Gamble your lemons",
        "slots": "Spin the slot machine",
        "blackjack": "Play blackjack",
        "cf": "Coinflip against someone",
        "rps": "Rock Paper Scissors",
        "dice": "Roll the dice",
        "roulette": "Play roulette",
        "scratch": "Scratch a lottery ticket",
        "jackpot": "View the jackpot pool",
        "lottery": "Buy a lottery ticket",
    },
    "⚔️ Multiplayer": {
        "duel": "Duel another player",
        "race": "Race against others",
    },
    "📈 Progression": {
        "rank": "View your rank and XP",
        "prestige": "Prestige for bonuses",
        "rebirth": "Rebirth for permanent boosts",
        "skills": "View your skill levels",
        "quests": "View and claim quests",
        "factory": "Manage your factory",
        "achievements": "View unlocked achievements",
        "battlepass": "Check battlepass progress",
    },
    "🏰 Castles": {
        "castle": "View your castle",
        "gather": "Gather resources",
        "upgrade": "Upgrade your castle",
        "army": "Manage your army",
        "kingdom": "View kingdom info",
        "alliance": "Manage alliances",
        "siege": "Attack another castle",
        "castlewar": "Start a castle war",
    },
    "⚔️ Gangs": {
        "gang": "View/create your gang",
        "gshop": "Gang shop",
        "gdeposit": "Deposit to gang vault",
        "ganglist": "List all gangs",
        "ganglb": "Gang leaderboard",
        "heist": "Organize a gang heist",
        "gangwar": "Start a gang war",
        "raid": "Raid another gang",
        "bounty": "Set/steal bounties",
        "territory": "Claim territory",
        "gquest": "Gang quests",
    },
    "📱 Social Media": {
        "social": "View your social media stats",
        "lemontok": "Post on LemonTok",
        "lemongram": "Post on LemonGram",
        "lemontube": "Upload to LemonTube",
        "lemontwitch": "Stream on LemonTwitch",
        "lemonx": "Post on LemonX",
        "fame": "View your fame level",
        "beef": "Start beef with someone",
    },
    "💳 Finance": {
        "loan": "Take out a loan",
        "repay": "Repay a loan",
        "invest": "View investments",
    },
    "💻 PC & Tech": {
        "pc": "View your PC",
        "pcshop": "Browse the PC shop",
        "buypc": "Buy a PC component",
        "collectpc": "Collect PC earnings",
        "repairpc": "Repair your PC",
        "upgradepc": "Upgrade your PC",
        "minecrypto": "Mine cryptocurrency",
        "benchmark": "Benchmark your PC",
        "games": "View available games",
        "play": "Play a game",
    },
    "🎒 Items & Shop": {
        "shop": "Browse the item shop",
        "inv": "View your inventory",
        "buy": "Buy an item",
        "sell": "Sell an item",
        "use": "Use an item",
        "open": "Open a crate/box",
        "market": "Player market",
    },
    "🎴 Characters": {
        "gacha": "Summon a character",
        "characters": "View your characters",
        "deletecharacter": "Delete a character",
    },
    "🐾 Pets": {
        "pets": "View your pets",
        "eggs": "View your eggs",
        "hatch": "Hatch an egg",
        "feed": "Feed your pet",
        "train": "Train your pet",
        "rename": "Rename your pet",
        "releasepet": "Release a pet",
    },
    "🛒 Role Shop": {
        "roleshop": "Browse roles for sale",
        "buyrole": "Buy a role",
    },
    "🌍 Kingdoms & Alliances": {
        "kingdom": "Kingdom commands",
        "alliance": "Alliance commands",
    },
}


class HelpSelect(Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Main Menu", description="Back to overview", emoji="🏠", value="main"),
            discord.SelectOption(label="📋 Utility", description="Bot utility commands", value="📋 Utility"),
            discord.SelectOption(label="💰 Economy", description="Money & banking", value="💰 Economy"),
            discord.SelectOption(label="⛏️ Earning", description="Farm, fish, mine", value="⛏️ Earning"),
            discord.SelectOption(label="🕵️ Crime", description="Rob & heist", value="🕵️ Crime"),
            discord.SelectOption(label="💼 Jobs", description="Work & earn", value="💼 Jobs"),
            discord.SelectOption(label="🎰 Casino", description="Gambling games", value="🎰 Casino"),
            discord.SelectOption(label="⚔️ Multiplayer", description="PvP & races", value="⚔️ Multiplayer"),
            discord.SelectOption(label="📈 Progression", description="Ranks & levels", value="📈 Progression"),
            discord.SelectOption(label="🏰 Castles", description="Build & conquer", value="🏰 Castles"),
            discord.SelectOption(label="⚔️ Gangs", description="Create a gang", value="⚔️ Gangs"),
            discord.SelectOption(label="📱 Social Media", description="Go viral", value="📱 Social Media"),
            discord.SelectOption(label="💳 Finance", description="Loans & investing", value="💳 Finance"),
            discord.SelectOption(label="💻 PC & Tech", description="Build a PC", value="💻 PC & Tech"),
            discord.SelectOption(label="🎒 Items & Shop", description="Buy & sell", value="🎒 Items & Shop"),
            discord.SelectOption(label="🎴 Characters", description="Gacha system", value="🎴 Characters"),
            discord.SelectOption(label="🐾 Pets", description="Adopt & train", value="🐾 Pets"),
            discord.SelectOption(label="🛒 Role Shop", description="Buy roles", value="🛒 Role Shop"),
        ]
        super().__init__(placeholder="Select a category...", options=options, min_values=1, max_values=1)

    async def callback(self, interaction: discord.Interaction):
        view = HelpView(self.values[0])
        embed = view.build_embed(interaction.user)
        await interaction.response.edit_message(embed=embed, view=view)


class HelpView(View):
    def __init__(self, category="main"):
        super().__init__(timeout=120)
        self.category = category
        self.add_item(HelpSelect())

    def build_embed(self, user):
        if self.category == "main":
            return self._main_embed(user)
        return self._category_embed(user)

    def _main_embed(self, user):
        e = discord.Embed(
            title="🍋 LemonBot Help Center",
            description=(
                "Welcome to **LemonBot** — a feature-rich economy bot with "
                "castles, gangs, casino, social media simulation, and much more.\n\n"
                "**Prefix:** `L!`  •  **Commands:** 100+  •  **Categories:** 18\n\n"
                "Use the dropdown below to explore commands by category, "
                "or use `L!help <command>` for details on a specific command."
            ),
            color=0xFACC15
        )
        e.set_thumbnail(url=BOT_AVATAR)

        categories_text = ""
        for cat_name, cmds in COMMANDS_BY_CATEGORY.items():
            count = len(cmds)
            categories_text += f"{cat_name} — **{count}** commands\n"
        e.add_field(name="📂 Categories", value=categories_text, inline=False)

        e.add_field(
            name="🔗 Quick Links",
            value=(
                f"[➕ Invite]({INVITE_LINK}) • [🗳️ Vote]({VOTE_LINK})\n"
                f"[💬 Support]({SUPPORT_LINK}) • [📊 Dashboard]({DASHBOARD_LINK})"
            ),
            inline=False
        )

        e.set_footer(text=f"Requested by {user.display_name} • Use the dropdown below to navigate", icon_url=user.display_avatar.url)
        return e

    def _category_embed(self, user):
        cmds = COMMANDS_BY_CATEGORY.get(self.category, {})
        e = discord.Embed(
            title=f"{self.category} Commands",
            color=0xFACC15
        )
        e.set_thumbnail(url=BOT_AVATAR)

        cmd_list = ""
        for cmd_name, desc in cmds.items():
            cmd_list += f"`L!{cmd_name}` — {desc}\n"

        e.description = cmd_list
        e.set_footer(text=f"Requested by {user.display_name} • Use L!help <command> for details", icon_url=user.display_avatar.url)
        return e


class Utility(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="help", aliases=["h"])
    async def help(self, ctx, command_name: str = None):
        if command_name:
            cmd = self.bot.get_command(command_name)
            if not cmd:
                return await ctx.send(embed=error_embed("Command not found! Use `L!help` to see all commands."))

            e = discord.Embed(
                title=f"L!{cmd.name}",
                description=cmd.help or "No description available.",
                color=0xFACC15
            )

            if cmd.aliases:
                e.add_field(name="Aliases", value=", ".join(f"`{a}`" for a in cmd.aliases), inline=False)

            if cmd.signature:
                e.add_field(name="Usage", value=f"`L!{cmd.name} {cmd.signature}`", inline=False)

            e.set_footer(text=f"Requested by {ctx.author.display_name}", icon_url=ctx.author.display_avatar.url)
            return await ctx.send(embed=e)

        view = HelpView("main")
        embed = view.build_embed(ctx.author)
        await ctx.send(embed=embed, view=view)

    @commands.command(name="ping")
    async def ping(self, ctx):
        start = time.perf_counter()
        msg = await ctx.send(embed=lemon_embed("Pinging..."))
        end = time.perf_counter()
        api_latency = round((end - start) * 1000)
        gateway_latency = round(self.bot.latency * 1000)
        round_trip = api_latency + gateway_latency

        e = discord.Embed(title="📡 Pong!", color=0xFACC15)
        e.add_field(name="🌐 Gateway", value=f"**{gateway_latency}ms**", inline=True)
        e.add_field(name="📤 API Round Trip", value=f"**{api_latency}ms**", inline=True)
        e.add_field(name="🔄 Total Round Trip", value=f"**{round_trip}ms**", inline=True)
        e.add_field(name="📊 Status", value=self._ping_status(gateway_latency), inline=True)
        e.add_field(name="📶 Connection", value=self._connection_quality(gateway_latency), inline=True)
        e.set_footer(text=f"Requested by {ctx.author.display_name}", icon_url=ctx.author.display_avatar.url)
        await msg.edit(embed=e)

    def _ping_status(self, ms):
        if ms < 100:
            return "🟢 **Excellent**"
        elif ms < 200:
            return "🟢 **Good**"
        elif ms < 400:
            return "🟡 **Fair**"
        elif ms < 600:
            return "🟠 **Poor**"
        else:
            return "🔴 **Bad**"

    def _connection_quality(self, ms):
        if ms < 100:
            return "```\n[█████████░] 90%+```\nStellar connection"
        elif ms < 200:
            return "```\n[███████░░░] 70%+```\nSolid connection"
        elif ms < 400:
            return "```\n[█████░░░░░] 50%+```\nAverage connection"
        else:
            return "```\n[███░░░░░░░] 30%+```\nWeak connection"

    @commands.command(name="info")
    async def info(self, ctx):
        e = discord.Embed(
            title="🍋 LemonBot",
            description=(
                "A feature-rich economy bot with castles, gangs, "
                "casino, social media simulation, and much more."
            ),
            color=0xFACC15
        )
        e.set_thumbnail(url=self.bot.user.display_avatar.url)
        e.set_footer(text=f"Requested by {ctx.author.display_name}", icon_url=ctx.author.display_avatar.url)

        e.add_field(
            name="📌 About",
            value=(
                "**Version:** 1.0.0\n"
                "**Prefix:** `L!`\n"
                "**Commands:** 100+ across 18 categories\n"
                "**Database:** MongoDB Atlas\n"
                "**Framework:** discord.py"
            ),
            inline=False
        )

        e.add_field(
            name="📜 Terms of Service",
            value=(
                "By using LemonBot, you agree to:\n"
                "• Use the bot in compliance with Discord's [Terms of Service](https://discord.com/terms)\n"
                "• Not exploit, abuse, or attempt to manipulate bot systems\n"
                "• Not use the bot for spam, harassment, or illegal activities\n"
                "• Understand that virtual currencies have no real-world value\n"
                "• Accept that the developers may modify or discontinue features at any time"
            ),
            inline=False
        )

        e.add_field(
            name="🔒 Privacy Policy",
            value=(
                "**We collect:**\n"
                "• Your Discord User ID (for data persistence)\n"
                "• Server IDs where the bot is used\n\n"
                "**We do NOT collect:**\n"
                "• Messages or message content (beyond command handling)\n"
                "• Personal information beyond what Discord provides\n"
                "• Payment or financial data\n\n"
                "Data is stored in MongoDB and can be deleted upon request."
            ),
            inline=False
        )

        e.add_field(
            name="⚠️ Disclaimer",
            value=(
                "• LemonBot is not affiliated with Discord Inc.\n"
                "• Virtual currencies (Lemons) have no real-world value\n"
                "• The bot is provided 'as is' without warranty\n"
                "• Developers are not responsible for data loss"
            ),
            inline=False
        )

        e.add_field(
            name="🔗 Links",
            value=(
                f"[➕ Invite]({INVITE_LINK}) • [🗳️ Vote]({VOTE_LINK})\n"
                f"[💬 Support]({SUPPORT_LINK}) • [📊 Dashboard]({DASHBOARD_LINK})"
            ),
            inline=False
        )

        await ctx.send(embed=e)

    @commands.command(name="invite")
    async def invite(self, ctx):
        e = discord.Embed(title="➕ Invite LemonBot", color=0xFACC15)
        e.set_thumbnail(url=self.bot.user.display_avatar.url)
        e.description = "Add LemonBot to your server!"
        e.add_field(name="🔗 Invite Link", value=f"[Click Here]({INVITE_LINK})", inline=False)
        e.add_field(name="📋 Permissions", value="All permissions required for full functionality", inline=False)
        e.set_footer(text=f"Requested by {ctx.author.display_name}", icon_url=ctx.author.display_avatar.url)
        await ctx.send(embed=e)

    @commands.command(name="vote")
    async def vote(self, ctx):
        e = discord.Embed(title="🗳️ Vote for LemonBot", color=0xFACC15)
        e.set_thumbnail(url=self.bot.user.display_avatar.url)
        e.description = "Vote daily to support the bot!"
        e.add_field(name="🔗 Vote Link", value=f"[Click Here to Vote]({VOTE_LINK})", inline=False)
        e.add_field(name="🎁 Benefits", value="• Helps the bot grow\n• Supports development\n• Use `L!votelb` to check leaderboard", inline=False)
        e.set_footer(text=f"Requested by {ctx.author.display_name}", icon_url=ctx.author.display_avatar.url)
        await ctx.send(embed=e)

    @commands.command(name="votecheck")
    async def votecheck(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        e = discord.Embed(title="🗳️ Vote Status", color=0xFACC15)
        e.add_field(name="User", value=target.mention, inline=True)
        e.add_field(name="Votes", value="**0**", inline=True)
        e.add_field(name="Next Vote", value="Available now!", inline=True)
        e.set_footer(text=f"Vote at {VOTE_LINK}")
        await ctx.send(embed=e)

    @commands.command(name="votelb")
    async def votelb(self, ctx):
        e = discord.Embed(title="🏆 Top Voters", color=0xFACC15)
        e.description = "No voters yet! Be the first to vote!"
        e.add_field(name="🔗 Vote Now", value=f"[Click Here]({VOTE_LINK})", inline=False)
        e.set_footer(text="Top.gg leaderboard updates every hour")
        await ctx.send(embed=e)

    @commands.command(name="support")
    async def support(self, ctx):
        e = discord.Embed(title="💬 Support Server", color=0xFACC15)
        e.set_thumbnail(url=self.bot.user.display_avatar.url)
        e.description = "Join our support server for help and updates!"
        e.add_field(name="🔗 Discord", value=f"[Click Here to Join]({SUPPORT_LINK})", inline=False)
        e.add_field(name="📋 What you get", value="• Bug reports\n• Feature requests\n• Community chat\n• Bot updates", inline=False)
        e.set_footer(text=f"Requested by {ctx.author.display_name}", icon_url=ctx.author.display_avatar.url)
        await ctx.send(embed=e)

    @commands.command(name="dashboard")
    async def dashboard(self, ctx):
        e = discord.Embed(title="📊 Dashboard", color=0xFACC15)
        e.set_thumbnail(url=self.bot.user.display_avatar.url)
        e.description = "View bot stats and control the bot!"
        e.add_field(name="🔗 Dashboard", value=f"[Click Here]({DASHBOARD_LINK})", inline=False)
        e.add_field(name="📋 Features", value="• Live bot stats\n• RAM/CPU monitoring\n• Server count\n• On/Off control", inline=False)
        e.set_footer(text=f"Requested by {ctx.author.display_name}", icon_url=ctx.author.display_avatar.url)
        await ctx.send(embed=e)


async def setup(bot):
    await bot.add_cog(Utility(bot))
