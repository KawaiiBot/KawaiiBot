import random

from discord_http import commands, Context
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..index import CustomClient


class Gamble(commands.Cog):
    def __init__(self, bot):
        self.bot: "CustomClient" = bot

    @commands.command(user_install=True)
    async def coinflip(self, ctx: Context):
        """ Flip a coin! """
        coinsides = ["Heads", "Tails"]
        return ctx.response.send_message(
            f"**{ctx.user}** flipped a coin\n"
            f"> 🪙 **{random.choice(coinsides)}**"
        )

    def rps_engine(self, user_choice: str, bot_choice: str) -> bool | None:
        """
        Check if the user won or lost the game.

            True        User won
            False       User lost
            None        Draw
        """
        losing_against = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
        if user_choice == bot_choice:
            return None
        return user_choice != losing_against[bot_choice]

    @commands.command(user_install=True)
    @commands.choices(choice={
        "rock": "🪨 Rock",
        "paper": "📄 Paper",
        "scissors": "✂️ Scissors",
    })
    @commands.describe(
        choice="Choose between Rock, Paper or Scissors against me >:3"
    )
    async def rps(self, ctx: Context, choice: commands.Choice[str]):
        """ Play Rock, Paper, Scissors. """
        emojis = {"rock": "🪨", "paper": "📄", "scissors": "✂️"}
        bot_choice_val = random.choice(["rock", "paper", "scissors"])
        check_winner = self.rps_engine(choice.key, bot_choice_val)

        battle_text = (
            f"**{ctx.user}** {emojis[choice.key]}\tvs"
            f"\t{emojis[bot_choice_val]} **{self.bot.user}**\n"
        )

        if check_winner is True:
            battle_text += f"> **{ctx.user}** won 🎉"
        elif check_winner is False:
            battle_text += f"> **{self.bot.user}** won, you lost..."
        else:
            battle_text += "> It's a draw 🍃"

        return ctx.response.send_message(battle_text)

    @commands.command(user_install=True)
    async def slot(self, ctx: Context):
        """ Spin the slot machine. """
        a, b, c = [
            random.choice("🍎🍊🍐🍋🍉🍇🍓🍒")
            for _ in range(3)
        ]

        if (a == b == c):
            message = "You won 🎉"
        elif a in (b, c) or b == c:
            message = "You got two in a row, almost there (2/3)"
        else:
            message = "You lost..."

        return ctx.response.send_message(
            f"# [ {a} {b} {c} ]\n"
            f"> {message}"
        )


async def setup(bot: "CustomClient"):
    """ Setup the cog. """
    await bot.add_cog(Gamble(bot))
