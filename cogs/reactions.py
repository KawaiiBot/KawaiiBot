import random
import os
import secrets

from typing import TYPE_CHECKING
from discord_http import commands, Context, File, AllowedMentions, User, Forbidden

if TYPE_CHECKING:
    from ..index import CustomClient


class Reactions(commands.Cog):
    def __init__(self, bot):
        self.bot: "CustomClient" = bot

    async def wolke_api(
        self,
        ctx: Context,
        user: commands.User | None,
        reaction: str,
        content: str | None = None,
        custom_desc: str | None = None
    ):
        """ Reaction type for API. """
        image_files = os.listdir(f"./assets/reactions/{reaction}")
        random_image = random.choice(image_files)
        random_name = secrets.token_hex(12)
        image_extension = random_image.split(".")[-1]

        if user:
            content = f"{user.mention}, you got a {reaction} from {ctx.user.mention}"
            if custom_desc:
                content = custom_desc.format(
                    target=user.mention,
                    reaction=reaction,
                    author=ctx.user.mention
                )

        try:
            return ctx.response.send_message(
                content,
                file=File(
                    f"./assets/reactions/{reaction}/{random_image}",
                    filename=f"{random_name}.{image_extension}"
                ),
                allowed_mentions=AllowedMentions(
                    users=True, everyone=False, roles=False
                )
            )
        except Forbidden:
            return ctx.response.send_message(
                "I need **Embed Links** and **Attatch Files** "
                "permission to execute this command..."
            )

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to hug",
    )
    async def hug(self, ctx: Context, user: User):
        """ Give someone a hug. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message(f"*hugs {ctx.user.name} back* ❤")
        if user.id == ctx.user.id:
            return ctx.response.send_message("aww.. don't be alone *hugs you*")
        return await self.wolke_api(ctx, user, "hug")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to pat :3",
    )
    async def pat(self, ctx: Context, user: User):
        """ Give someone a pat. """
        if user.id == ctx.bot.user.id:
            try:
                return ctx.response.send_message(file=File(
                    "assets/images/kawaiipat.gif",
                    filename="kawaiipat.gif"
                ))
            except Exception:
                return ctx.response.send_message(
                    "I need **Attach Files** permission to execute this command..."
                )

        if user.id == ctx.user.id:
            return ctx.response.send_message("aww.. don't be alone *pats you*")
        return await self.wolke_api(ctx, user, "pat")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to tuck in bed",
    )
    async def tuck(self, ctx: Context, user: User):
        """ Tuck someone in bed. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("*tucks you in bed* ❤")
        if user.id == ctx.user.id:
            return ctx.response.send_message("aww.. don't be alone *tucks you in bed* ❤")
        return await self.wolke_api(
            ctx, user, "tuck",
            custom_desc="{author} tucked {target} in bed"
        )

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to kiss",
    )
    async def kiss(self, ctx: Context, user: User):
        """ Give someone a kiss. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("I'm not single, smh...")
        if user.id == ctx.user.id:
            return ctx.response.send_message("how")
        return await self.wolke_api(ctx, user, "kiss")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to bite :3c",
    )
    async def bite(self, ctx: Context, user: User):
        """ Bite someone :3c. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("nope nope nope nope not bite me no no nope nop")
        if user.id == ctx.user.id:
            return ctx.response.send_message("no no, don't bite yourself ;-;")
        return await self.wolke_api(ctx, user, "bite")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to call a baka",
    )
    async def baka(self, ctx: Context, user: User):
        """ Call someone a baka. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message(";-; i-i'm not... a baka..")
        if user.id == ctx.user.id:
            return ctx.response.send_message(f"No, you're sweet, **{ctx.user.display_name}**~")
        return await self.wolke_api(
            ctx, user, "baka",
            custom_desc="{author} called {target} a baka"
        )

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to slap",
    )
    async def slap(self, ctx: Context, user: User):
        """ Give someone a slap. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("You want to be banned? Don't test me.")
        if user.id == ctx.user.id:
            return ctx.response.send_message("Slap yourself, slap yourself, slap yourself!")
        return await self.wolke_api(ctx, user, "slap")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to lick",
    )
    async def lick(self, ctx: Context, user: User):
        """ Lick someone. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("eeeeeew!")
        if user.id == ctx.user.id:
            return ctx.response.send_message(f"Are you a cat **{ctx.user.name}**?")
        return await self.wolke_api(ctx, user, "lick")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you wish to cuddle with <3"
    )
    async def cuddle(self, ctx: Context, user: User):
        """ Cuddle someone. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("*cuddles back* ❤")
        if user.id == ctx.user.id:
            return ctx.response.send_message("nonono, don't be alone *cuddles you* ❤")
        return await self.wolke_api(ctx, user, "cuddle")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to nom nom~"
    )
    async def nom(self, ctx: Context, user: User):
        """ Nom someone. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("ehehehe..")
        if user.id == ctx.user.id:
            return ctx.response.send_message("Don't eat yourself..")
        return await self.wolke_api(ctx, user, "nom")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to poke"
    )
    async def poke(self, ctx: Context, user: User):
        """ Poke someone. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("*pokes back*")
        if user.id == ctx.user.id:
            return ctx.response.send_message("uhm, ok poking yourself, cool")
        return await self.wolke_api(ctx, user, "poke")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to boop"
    )
    async def boop(self, ctx: Context, user: User):
        """ Boop someone for fun :3c """  # ruff: ignore[missing-terminal-punctuation]
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("*boops back at you~*")
        if user.id == ctx.user.id:
            return ctx.response.send_message("naaw, funny booping yourself?~")
        return await self.wolke_api(ctx, user, "boop")

    @commands.command(user_install=True)
    async def lewd(self, ctx: Context):
        """ Whenever someone is just lewd. """
        return await self.wolke_api(ctx, None, "lewd")

    @commands.command(user_install=True)
    async def nani(self, ctx: Context):
        """ NANI?!?!?! """
        return await self.wolke_api(ctx, None, "nani")

    @commands.command(user_install=True)
    async def dab(self, ctx: Context):
        """ Dab on haters~~ """  # ruff: ignore[missing-terminal-punctuation]
        titles = ["Dabbing is so 2016", "Dab is not dead", "Dabs on haters"]
        return await self.wolke_api(ctx, None, "dab", content=random.choice(titles))

    @commands.command(user_install=True)
    async def cry(self, ctx: Context):
        """ sob sob ;-; """  # ruff: ignore[first-word-uncapitalized, missing-terminal-punctuation]
        return await self.wolke_api(ctx, None, "cry")

    @commands.command(user_install=True)
    async def discordmeme(self, ctx: Context):
        """ Displays a random discord meme. """
        return await self.wolke_api(ctx, None, "discord_memes")

    @commands.command(user_install=True)
    async def dance(self, ctx: Context):
        """ Dance till you're dead! """
        return await self.wolke_api(ctx, None, "dance")

    @commands.command(user_install=True)
    async def wag(self, ctx: Context):
        """ Wag the tail, yes. """
        return await self.wolke_api(ctx, None, "wag")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to highfive"
    )
    async def highfive(self, ctx: Context, user: User):
        """ Highfive someone. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("*highfives back*")
        if user.id == ctx.user.id:
            return ctx.response.send_message(f"Are you clapping or something **{ctx.user.name}**?")
        return await self.wolke_api(ctx, user, "highfive")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to tickle"
    )
    async def tickle(self, ctx: Context, user: User):
        """ Tickle someone. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("Don't you dare..")
        if user.id == ctx.user.id:
            return ctx.response.send_message("uuuhm, ok?")
        return await self.wolke_api(ctx, user, "tickle")

    @commands.command(user_install=True)
    @commands.describe(
        user="The user you want to hold hands with"
    )
    async def handhold(self, ctx: Context, user: User):
        """ Hold someone's hand. """
        if user.id == ctx.bot.user.id:
            return ctx.response.send_message("*holds hand with you* ❤")
        if user.id == ctx.user.id:
            return ctx.response.send_message("Shaking hands alone are we?")
        return await self.wolke_api(ctx, user, "handholding")


async def setup(bot: "CustomClient"):
    """ Setup the cog. """
    await bot.add_cog(Reactions(bot))
