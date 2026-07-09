import discord
from discord.ext import commands
import database.db as db
import config
from utils.helpers import format_number, add_lemons, remove_lemons, parse_amount
from utils.embeds import lemon_embed, success_embed, error_embed


class ItemsShop(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="shop")
    async def shop(self, ctx, category: str = None):
        if not category:
            e = lemon_embed("🛒 Item Shop")
            for cat in config.SHOP_ITEMS:
                e.add_field(name=cat.replace("_", " ").title(), value=f"{len(config.SHOP_ITEMS[cat])} items", inline=True)
            e.set_footer(text="Use L!shop <category> to browse")
            return await ctx.send(embed=e)
        category = category.lower().replace(" ", "_")
        if category not in config.SHOP_ITEMS:
            return await ctx.send(embed=error_embed("❌ Invalid category!"))
        e = lemon_embed(f"🛒 {category.replace('_', ' ').title()}")
        for item in config.SHOP_ITEMS[category]:
            e.add_field(
                name=f"`{item['id']}` {item['name']}",
                value=f"🍋 {format_number(item['cost'])} — {item['desc']}",
                inline=True,
            )
        e.set_footer(text="Use L!buy <item_id> to buy")
        await ctx.send(embed=e)

    @commands.command(name="inv")
    async def inv(self, ctx, target: discord.Member = None):
        target = target or ctx.author
        user = await db.get_user(target.id)
        inv = user.get("inventory", {})
        if not inv:
            return await ctx.send(embed=error_embed("❌ Empty inventory!"))
        e = lemon_embed(f"🎒 {target.display_name}'s Inventory")
        for item_id, count in inv.items():
            if count > 0:
                e.add_field(name=item_id.replace("_", " ").title(), value=f"x{count}", inline=True)
        await ctx.send(embed=e)

    @commands.command(name="buy")
    async def buy(self, ctx, item_id: str = None, amount: int = 1):
        if not item_id:
            return await ctx.send(embed=error_embed("❌ Usage: L!buy <item_id> [amount]"))
        user = await db.get_user(ctx.author.id)
        item = None
        for cat_items in config.SHOP_ITEMS.values():
            for i in cat_items:
                if i["id"] == item_id:
                    item = i
                    break
        if not item:
            return await ctx.send(embed=error_embed("❌ Item not found!"))
        total_cost = item["cost"] * amount
        if user["wallet"] < total_cost:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(total_cost)}"))
        remove_lemons(user, total_cost)
        user.setdefault("inventory", {})[item_id] = user.get("inventory", {}).get(item_id, 0) + amount
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🛒 Bought", f"Bought {amount}x **{item['name']}** for 🍋 {format_number(total_cost)}!"))

    @commands.command(name="sell")
    async def sell(self, ctx, item_id: str = None, amount: int = 1):
        if not item_id:
            return await ctx.send(embed=error_embed("❌ Usage: L!sell <item_id> [amount]"))
        user = await db.get_user(ctx.author.id)
        inv = user.get("inventory", {})
        if inv.get(item_id, 0) < amount:
            return await ctx.send(embed=error_embed("❌ Not enough items!"))
        item = None
        for cat_items in config.SHOP_ITEMS.values():
            for i in cat_items:
                if i["id"] == item_id:
                    item = i
                    break
        if not item:
            return await ctx.send(embed=error_embed("❌ Item not found!"))
        sell_price = int(item["cost"] * 0.5) * amount
        inv[item_id] -= amount
        if inv[item_id] <= 0:
            del inv[item_id]
        add_lemons(user, sell_price)
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("💰 Sold", f"Sold {amount}x **{item['name']}** for 🍋 {format_number(sell_price)}!"))

    @commands.command(name="use")
    async def use(self, ctx, item_id: str = None):
        if not item_id:
            return await ctx.send(embed=error_embed("❌ Usage: L!use <item_id>"))
        user = await db.get_user(ctx.author.id)
        inv = user.get("inventory", {})
        if inv.get(item_id, 0) <= 0:
            return await ctx.send(embed=error_embed("❌ You don't have this item!"))
        if item_id == "fake_id":
            if user.get("wanted", 0) <= 0:
                return await ctx.send(embed=error_embed("❌ You're not wanted!"))
            user["wanted"] = max(0, user["wanted"] - 1)
            inv[item_id] -= 1
            if inv[item_id] <= 0:
                del inv[item_id]
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("🗑️ Fake ID", "Removed 1 wanted star!"))
        if item_id == "getaway_car":
            inv[item_id] -= 1
            if inv[item_id] <= 0:
                del inv[item_id]
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("🚗 Getaway Car", "Auto-escape activated!"))
        if item_id == "burner_phone":
            inv[item_id] -= 1
            if inv[item_id] <= 0:
                del inv[item_id]
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("📱 Burner Phone", "Bribe success chance increased!"))
        await ctx.send(embed=error_embed("❌ This item can't be used directly."))

    @commands.command(name="open")
    async def open(self, ctx, crate: str = None):
        if not crate:
            return await ctx.send(embed=error_embed("❌ Usage: L!open <crate>"))
        user = await db.get_user(ctx.author.id)
        inv = user.get("inventory", {})
        if inv.get(crate, 0) <= 0:
            return await ctx.send(embed=error_embed("❌ No crates!"))
        inv[crate] -= 1
        if inv[crate] <= 0:
            del inv[crate]
        import random
        prizes = [
            ("lemon_treat", 30),
            ("citrus_snack", 25),
            ("golden_feast", 10),
            ("xp_treat", 20),
            ("common_egg", 10),
            ("rare_egg", 4),
            ("epic_egg", 1),
        ]
        total = sum(w for _, w in prizes)
        roll = random.randint(1, total)
        cumulative = 0
        prize = prizes[0][0]
        for item_id, weight in prizes:
            cumulative += weight
            if roll <= cumulative:
                prize = item_id
                break
        inv[prize] = inv.get(prize, 0) + 1
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("📦 Opened Crate!", f"You got **{prize.replace('_', ' ').title()}**!"))

    @commands.group(name="market", invoke_without_command=True)
    async def market(self, ctx):
        items = await db.get_market()
        if not items:
            return await ctx.send(embed=error_embed("❌ No items on market!"))
        e = lemon_embed("🏪 Market")
        for item in items[:10]:
            e.add_field(
                name=f"[{item['_id']}] {item['item_name']}",
                value=f"🍋 {format_number(item['price'])} — Seller: <@{item['seller']}>",
                inline=True,
            )
        e.set_footer(text="Use L!market buy <id> to buy")
        await ctx.send(embed=e)

    @market.command(name="list")
    async def market_list(self, ctx, item_id: str = None, price: str = None):
        if not item_id or not price:
            return await ctx.send(embed=error_embed("❌ Usage: L!market list <item_id> <price>"))
        user = await db.get_user(ctx.author.id)
        inv = user.get("inventory", {})
        if inv.get(item_id, 0) <= 0:
            return await ctx.send(embed=error_embed("❌ You don't have this item!"))
        val = parse_amount(price, 0)
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid price!"))
        inv[item_id] -= 1
        if inv[item_id] <= 0:
            del inv[item_id]
        item_name = item_id.replace("_", " ").title()
        await db.save_market_item({
            "item_id": item_id,
            "item_name": item_name,
            "price": val,
            "seller": str(ctx.author.id),
        })
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=success_embed("🏪 Listed", f"Listed **{item_name}** for 🍋 {format_number(val)}!"))

    @market.command(name="buy")
    async def market_buy(self, ctx, item_id: str = None):
        if not item_id:
            return await ctx.send(embed=error_embed("❌ Usage: L!market buy <id>"))
        user = await db.get_user(ctx.author.id)
        items = await db.get_market()
        item = None
        for i in items:
            if str(i["_id"]) == str(item_id):
                item = i
                break
        if not item:
            return await ctx.send(embed=error_embed("❌ Item not found!"))
        if item["seller"] == str(ctx.author.id):
            return await ctx.send(embed=error_embed("❌ Can't buy your own item!"))
        if user["wallet"] < item["price"]:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(item['price'])}"))
        remove_lemons(user, item["price"])
        user.setdefault("inventory", {})[item["item_id"]] = user.get("inventory", {}).get(item["item_id"], 0) + 1
        await db.save_user(ctx.author.id, user)
        await db.remove_market_item(item["_id"])
        await ctx.send(embed=success_embed("🏪 Bought", f"Bought **{item['item_name']}** for 🍋 {format_number(item['price'])}!"))


async def setup(bot):
    await bot.add_cog(ItemsShop(bot))
