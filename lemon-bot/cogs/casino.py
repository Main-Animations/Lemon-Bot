import discord
from discord.ext import commands
import random
import database.db as db
import config
from utils.helpers import (
    format_number, add_lemons, remove_lemons, get_random_int, chance,
    get_skill_bonus, parse_amount
)
from utils.embeds import lemon_embed, success_embed, error_embed

SLOTS_SYMBOLS = ["🍋", "🍊", "🍇", "💎", "7️⃣"]
ROULETTE_NUMS = list(range(37))


class Casino(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="gamble", aliases=["flip"])
    async def gamble(self, ctx, amount: str = None):
        if not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!gamble <amount>"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        luck = get_skill_bonus(user, "gamble_luck")
        if chance(50 + luck * 100):
            win = val
            add_lemons(user, win)
            e = success_embed("🪙 You Won!", f"+🍋 {format_number(win)}")
        else:
            remove_lemons(user, val)
            e = error_embed("🪙 You Lost!", f"-🍋 {format_number(val)}")
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=e)

    @commands.command(name="slots")
    async def slots(self, ctx, amount: str = None):
        if not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!slots <amount>"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        reels = [get_random_int(0, len(SLOTS_SYMBOLS) - 1) for _ in range(3)]
        display = " | ".join(SLOTS_SYMBOLS[r] for r in reels)
        multiplier = 0
        if reels[0] == reels[1] == reels[2]:
            multiplier = 10 if reels[0] == 4 else 5 if reels[0] == 3 else 3
        elif reels[0] == reels[1] or reels[1] == reels[2]:
            multiplier = 1.5
        e = lemon_embed("🎰 Slot Machine", f"**{display}**")
        if multiplier > 0:
            win = int(val * multiplier)
            add_lemons(user, win)
            e.add_field(name="Won", value=f"+🍋 {format_number(win)}")
            e.set_footer(text=f"x{multiplier} payout!")
        else:
            remove_lemons(user, val)
            e.add_field(name="Lost", value=f"-🍋 {format_number(val)}")
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=e)

    @commands.command(name="blackjack", aliases=["bj"])
    async def blackjack(self, ctx, amount: str = None):
        if not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!blackjack <amount>"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))

        def card_val(hand):
            total = sum(min(c, 10) for c in hand)
            aces = sum(1 for c in hand if c == 11)
            while total > 21 and aces:
                total -= 10
                aces -= 1
            return total

        player = [get_random_int(2, 11), get_random_int(2, 11)]
        dealer = [get_random_int(2, 11), get_random_int(2, 11)]
        card_names = {11: "A", 10: "10", 9: "9", 8: "8", 7: "7", 6: "6", 5: "5", 4: "4", 3: "3", 2: "2"}

        def show_cards():
            p = " ".join(card_names.get(c, str(c)) for c in player)
            d = " ".join(card_names.get(dealer[0], str(dealer[0])) for c in ["?"])
            return f"**You:** {p} ({card_val(player)})\n**Dealer:** {card_names.get(dealer[0], str(dealer[0]))} ?"

        if card_val(player) == 21:
            win = int(val * 1.5)
            add_lemons(user, win)
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=success_embed("🃏 Blackjack!", f"**Blackjack!** Won 🍋 {format_number(win)}"))

        e = lemon_embed("🃏 Blackjack", show_cards() + "\n\nType `hit` or `stand`")
        msg = await ctx.send(embed=e)

        def check(m):
            return m.author.id == ctx.author.id and m.channel.id == ctx.channel.id and m.content.lower() in ["hit", "stand", "double"]

        while card_val(player) < 21:
            try:
                response = await self.bot.wait_for("message", check=check, timeout=30)
            except:
                break
            if response.content.lower() == "hit":
                player.append(get_random_int(2, 11))
            elif response.content.lower() == "double":
                if user["wallet"] >= val * 2:
                    val *= 2
                    player.append(get_random_int(2, 11))
                break
            else:
                break

        pval = card_val(player)
        if pval > 21:
            remove_lemons(user, val)
            await db.save_user(ctx.author.id, user)
            return await ctx.send(embed=error_embed("🃏 Bust!", f"You busted with {pval}! Lost 🍋 {format_number(val)}"))

        while card_val(dealer) < 17:
            dealer.append(get_random_int(2, 11))
        dval = card_val(dealer)

        final = f"**You:** {' '.join(card_names.get(c, str(c)) for c in player)} ({pval})\n**Dealer:** {' '.join(card_names.get(c, str(c)) for c in dealer)} ({dval})"
        if dval > 21 or pval > dval:
            add_lemons(user, val)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=success_embed("🃏 You Win!", f"{final}\n\nWon 🍋 {format_number(val)}"))
        elif pval == dval:
            await ctx.send(embed=lemon_embed("🃏 Push", f"{final}\n\nIt's a tie!"))
        else:
            remove_lemons(user, val)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=error_embed("🃏 Dealer Wins!", f"{final}\n\nLost 🍋 {format_number(val)}"))

    @commands.command(name="cf")
    async def cf(self, ctx, choice: str = None, amount: str = None):
        if not choice or not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!cf <h|t> <amount>"))
        if choice.lower() not in ["h", "t", "heads", "tails"]:
            return await ctx.send(embed=error_embed("❌ Choose `h` (heads) or `t` (tails)"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        coin = random.choice(["h", "t"])
        picked = "h" if choice.lower().startswith("h") else "t"
        if coin == picked:
            add_lemons(user, val)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=success_embed("🪙 You Won!", f"{'Heads' if coin == 'h' else 'Tails'}! +🍋 {format_number(val)}"))
        else:
            remove_lemons(user, val)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=error_embed("🪙 You Lost!", f"{'Heads' if coin == 'h' else 'Tails'}! -🍋 {format_number(val)}"))

    @commands.command(name="rps")
    async def rps(self, ctx, choice: str = None, amount: str = None):
        if not choice or not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!rps <rock|paper|scissors> <amount>"))
        choice = choice.lower()
        if choice not in ["rock", "paper", "scissors", "r", "p", "s"]:
            return await ctx.send(embed=error_embed("❌ Choose rock, paper, or scissors"))
        choice_map = {"r": "rock", "p": "paper", "s": "scissors", "rock": "rock", "paper": "paper", "scissors": "scissors"}
        choice = choice_map[choice]
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        bot_choice = random.choice(["rock", "paper", "scissors"])
        emojis = {"rock": "🪨", "paper": "📄", "scissors": "✂️"}
        wins = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
        if choice == bot_choice:
            await ctx.send(embed=lemon_embed("✂️ Draw!", f"You: {emojis[choice]} vs Bot: {emojis[bot_choice]}"))
        elif wins[choice] == bot_choice:
            add_lemons(user, val)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=success_embed("✂️ You Win!", f"{emojis[choice]} beats {emojis[bot_choice]}! +🍋 {format_number(val)}"))
        else:
            remove_lemons(user, val)
            await db.save_user(ctx.author.id, user)
            await ctx.send(embed=error_embed("✂️ You Lose!", f"{emojis[bot_choice]} beats {emojis[choice]}! -🍋 {format_number(val)}"))

    @commands.command(name="dice")
    async def dice(self, ctx, amount: str = None):
        if not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!dice <amount>"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        player_roll = get_random_int(1, 6)
        bot_roll = get_random_int(1, 6)
        e = lemon_embed("🎲 Dice Roll", f"You: **{player_roll}** | Bot: **{bot_roll}**")
        if player_roll > bot_roll:
            add_lemons(user, val)
            e.add_field(name="Won", value=f"+🍋 {format_number(val)}")
        elif player_roll < bot_roll:
            remove_lemons(user, val)
            e.add_field(name="Lost", value=f"-🍋 {format_number(val)}")
        else:
            e.add_field(name="Tie", value="No change!")
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=e)

    @commands.command(name="roulette")
    async def roulette(self, ctx, bet_type: str = None, amount: str = None):
        if not bet_type or not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!roulette <type> <amount>\nTypes: red, black, green, odd, even, 1-18, 19-36, 0-36"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        result = get_random_int(0, 36)
        red = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
        is_red = result in red
        is_green = result == 0
        color = "🟢 Green" if is_green else ("🔴 Red" if is_red else "⚫ Black")
        multiplier = 0
        bt = bet_type.lower()
        if bt in ["red", "r"] and is_red:
            multiplier = 2
        elif bt in ["black", "b"] and not is_red and not is_green:
            multiplier = 2
        elif bt in ["green", "g"] and is_green:
            multiplier = 14
        elif bt in ["odd", "o"] and result % 2 == 1 and result != 0:
            multiplier = 2
        elif bt in ["even", "e"] and result % 2 == 0 and result != 0:
            multiplier = 2
        elif bt in ["1-18", "low"] and 1 <= result <= 18:
            multiplier = 2
        elif bt in ["19-36", "high"] and 19 <= result <= 36:
            multiplier = 2
        else:
            try:
                num = int(bt)
                if num == result:
                    multiplier = 35
            except:
                pass
        e = lemon_embed("🎡 Roulette", f"Result: **{result}** {color}")
        if multiplier > 0:
            win = int(val * multiplier)
            add_lemons(user, win)
            e.add_field(name="Won", value=f"+🍋 {format_number(win)} (x{multiplier})")
        else:
            remove_lemons(user, val)
            e.add_field(name="Lost", value=f"-🍋 {format_number(val)}")
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=e)

    @commands.command(name="scratch")
    async def scratch(self, ctx):
        user = await db.get_user(ctx.author.id)
        if user.get("inventory", {}).get("scratch_card", 0) <= 0:
            return await ctx.send(embed=error_embed("❌ No scratch cards! Buy from shop."))
        user["inventory"]["scratch_card"] -= 1
        prizes = [0, 100, 200, 500, 1000, 2500, 5000, 10000]
        prize = random.choice(prizes)
        if prize > 0:
            add_lemons(user, prize)
            e = success_embed("🎟️ Scratch Card!", f"You won 🍋 {format_number(prize)}!")
        else:
            e = error_embed("🎟️ Scratch Card", "Nothing this time!")
        await db.save_user(ctx.author.id, user)
        await ctx.send(embed=e)

    @commands.group(name="jackpot", invoke_without_command=True)
    async def jackpot(self, ctx):
        jp = await db.get_jackpot()
        e = lemon_embed("🎰 Jackpot", f"Current pot: 🍋 {format_number(jp['pot'])}\nEntries: {len(jp.get('entries', []))}\nType `L!jackpot enter <amount>` to enter!")
        await ctx.send(embed=e)

    @jackpot.command(name="enter")
    async def jackpot_enter(self, ctx, amount: str = None):
        if not amount:
            return await ctx.send(embed=error_embed("❌ Usage: L!jackpot enter <amount>"))
        user = await db.get_user(ctx.author.id)
        val = parse_amount(amount, user["wallet"])
        if val is None or val <= 0:
            return await ctx.send(embed=error_embed("❌ Invalid amount"))
        if val > user["wallet"]:
            return await ctx.send(embed=error_embed("❌ Not enough!"))
        jp = await db.get_jackpot()
        jp["pot"] = jp.get("pot", 0) + val
        jp.setdefault("entries", []).append({"user_id": str(ctx.author.id), "amount": val})
        remove_lemons(user, val)
        await db.save_user(ctx.author.id, user)
        await db.save_jackpot(jp)
        await ctx.send(embed=success_embed("🎰 Entered Jackpot!", f"Added 🍋 {format_number(val)} to pot!\nTotal: 🍋 {format_number(jp['pot'])}"))

    @commands.command(name="lottery")
    async def lottery(self, ctx, tickets: int = 1):
        user = await db.get_user(ctx.author.id)
        cost = tickets * 100
        if user["wallet"] < cost:
            return await ctx.send(embed=error_embed("❌ Not enough!", f"Need 🍋 {format_number(cost)}"))
        remove_lemons(user, cost)
        lot = await db.get_lottery()
        for _ in range(tickets):
            lot.setdefault("entries", []).append({"user_id": str(ctx.author.id)})
        lot["pot"] = lot.get("pot", 0) + cost
        await db.save_user(ctx.author.id, user)
        await db.save_lottery(lot)
        await ctx.send(embed=success_embed("🎟️ Lottery", f"Bought {tickets} ticket(s)! Pot: 🍋 {format_number(lot['pot'])}"))


async def setup(bot):
    await bot.add_cog(Casino(bot))
