import discord
import config


def lemon_embed(title, description=None, color=None):
    e = discord.Embed(title=title, color=color or config.COLOR)
    if description:
        e.description = description
    e.set_footer(text="LemonBot", icon_url="https://cdn.discordapp.com/attachments/1234567890/lemon.png")
    return e


def success_embed(title, description=None):
    e = discord.Embed(title=f"✅ {title}", color=config.SUCCESS_COLOR)
    if description:
        e.description = description
    e.set_footer(text="LemonBot", icon_url="https://cdn.discordapp.com/attachments/1234567890/lemon.png")
    return e


def error_embed(title, description=None):
    e = discord.Embed(title=f"❌ {title}", color=config.ERROR_COLOR)
    if description:
        e.description = description
    e.set_footer(text="LemonBot", icon_url="https://cdn.discordapp.com/attachments/1234567890/lemon.png")
    return e


def info_embed(title, description=None):
    e = discord.Embed(title=f"ℹ️ {title}", color=config.INFO_COLOR)
    if description:
        e.description = description
    e.set_footer(text="LemonBot", icon_url="https://cdn.discordapp.com/attachments/1234567890/lemon.png")
    return e


def warning_embed(title, description=None):
    e = discord.Embed(title=f"⚠️ {title}", color=config.WARNING_COLOR)
    if description:
        e.description = description
    e.set_footer(text="LemonBot", icon_url="https://cdn.discordapp.com/attachments/1234567890/lemon.png")
    return e


def balance_embed(user, target):
    from utils.helpers import format_number
    e = lemon_embed(f"💰 {target.display_name}'s Balance")
    e.add_field(name="Wallet", value=f"🍋 {format_number(user['wallet'])}", inline=True)
    e.add_field(name="Bank", value=f"🍋 {format_number(user['bank'])}", inline=True)
    e.add_field(name="Total", value=f"🍋 {format_number(user['wallet'] + user['bank'])}", inline=True)
    e.set_thumbnail(url=target.display_avatar.url)
    return e


def profile_embed(user, target):
    from utils.helpers import format_number
    e = lemon_embed(f"📊 {target.display_name}'s Profile")
    e.add_field(name="Level", value=str(user["level"]), inline=True)
    e.add_field(name="Prestige", value=str(user["prestige"]), inline=True)
    e.add_field(name="Rebirths", value=str(user["rebirths"]), inline=True)
    e.add_field(name="Wallet", value=f"🍋 {format_number(user['wallet'])}", inline=True)
    e.add_field(name="Bank", value=f"🍋 {format_number(user['bank'])}", inline=True)
    e.add_field(name="Total Earned", value=f"🍋 {format_number(user['total_earned'])}", inline=True)
    e.set_thumbnail(url=target.display_avatar.url)
    return e


def cooldown_embed(remaining):
    from utils.helpers import format_time
    return error_embed("⏰ Cooldown", f"Wait **{format_time(remaining)}** before using this again.")


def confirm_embed(title, description=None):
    e = discord.Embed(title=f"🤔 {title}", color=config.WARNING_COLOR)
    if description:
        e.description = description
    e.set_footer(text="LemonBot • React with ✅ to confirm or ❌ to cancel")
    return e


def transaction_embed(title, amount, balance_after, emoji="🍋"):
    e = discord.Embed(title=title, color=config.SUCCESS_COLOR)
    e.add_field(name="Amount", value=f"{emoji} {amount:,}", inline=True)
    e.add_field(name="New Balance", value=f"{emoji} {balance_after:,}", inline=True)
    e.set_footer(text="LemonBot • Transaction complete")
    return e
