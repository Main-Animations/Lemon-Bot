import os
import sys
import time
import signal
import asyncio
import threading
import discord
from discord.ext import commands, tasks
import config
import database.db as db
from http.server import HTTPServer, BaseHTTPRequestHandler

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix=config.PREFIX, intents=intents, help_command=None)

START_TIME = time.time()


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, format, *args):
        pass


def start_health_server():
    port = int(os.getenv("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f"[HEALTH] Server running on port {port}")


def handle_shutdown(sig, frame):
    print(f"[BOT] Received signal {sig}, shutting down...")
    asyncio.get_event_loop().create_task(bot.close())


signal.signal(signal.SIGTERM, handle_shutdown)
signal.signal(signal.SIGINT, handle_shutdown)


@bot.event
async def on_ready():
    await db.connect()
    print(f"[BOT] Logged in as {bot.user} ({bot.user.id})")
    print(f"[BOT] Servers: {len(bot.guilds)}")
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.playing, name="L!help | 🍋"))
    load_metrics.start()


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(embed=discord.Embed(title="❌ Missing Argument", description=f"Usage: `L!{ctx.command.name} {ctx.command.signature}`", color=config.ERROR_COLOR))
    elif isinstance(error, commands.BadArgument):
        await ctx.send(embed=discord.Embed(title="❌ Bad Argument", description=str(error), color=config.ERROR_COLOR))
    elif isinstance(error, commands.CommandOnCooldown):
        remaining = int(error.retry_after)
        from utils.helpers import format_time
        await ctx.send(embed=discord.Embed(title="⏰ Cooldown", description=f"Wait **{format_time(remaining)}**", color=config.ERROR_COLOR))
    else:
        print(f"[ERROR] {ctx.command}: {error}")


@tasks.loop(seconds=30)
async def load_metrics():
    import psutil
    process = psutil.Process()
    mem = process.memory_info()
    metrics = {
        "ram_mb": round(mem.rss / 1024 / 1024, 2),
        "cpu_percent": process.cpu_percent(),
        "uptime": time.time() - START_TIME,
        "guilds": len(bot.guilds),
        "users": sum(g.member_count or 0 for g in bot.guilds),
        "latency": round(bot.latency * 1000, 2),
        "last_update": time.time(),
    }
    await db.db.bot_metrics.update_one({"_id": "main"}, {"$set": metrics}, upsert=True)

    # Store historical snapshot for dashboard averages
    history = {
        "ram_mb": metrics["ram_mb"],
        "cpu_percent": metrics["cpu_percent"],
        "latency": metrics["latency"],
        "guilds": metrics["guilds"],
        "users": metrics["users"],
        "timestamp": metrics["last_update"],
    }
    await db.db.bot_metrics_history.insert_one(history)

    # Cleanup old history (keep last 24h)
    day_ago = time.time() - 86400
    await db.db.bot_metrics_history.delete_many({"timestamp": {"$lt": day_ago}})


@bot.command(name="stop")
@commands.is_owner()
async def stop_bot(ctx):
    await ctx.send(embed=discord.Embed(title="🛑 Shutting down...", color=config.ERROR_COLOR))
    await bot.close()


@bot.command(name="start")
@commands.is_owner()
async def start_bot(ctx):
    await ctx.send(embed=discord.Embed(title="✅ Bot is already running!", color=config.SUCCESS_COLOR))


async def load_cogs():
    cogs = [
        "cogs.utility",
        "cogs.economy",
        "cogs.earning",
        "cogs.casino",
        "cogs.crime",
        "cogs.jobs",
        "cogs.castles",
        "cogs.kingdoms",
        "cogs.gangs",
        "cogs.skills_quests",
        "cogs.social_media",
        "cogs.finance",
        "cogs.pc_tech",
        "cogs.characters",
        "cogs.pets",
        "cogs.items_shop",
        "cogs.progression",
        "cogs.roleshop",
        "cogs.trading",
        "cogs.multiplayer",
    ]
    for cog in cogs:
        try:
            await bot.load_extension(cog)
            print(f"[COG] Loaded {cog}")
        except Exception as e:
            print(f"[COG] Failed to load {cog}: {e}")


async def main():
    start_health_server()
    async with bot:
        await load_cogs()
        await bot.start(config.BOT_TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
