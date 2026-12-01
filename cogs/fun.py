import random

from PIL import UnidentifiedImageError
from io import BytesIO
from typing import TYPE_CHECKING

from discord_http import (
    commands, Context, File, Forbidden, HTTPException,
    User, AllowedMentions, Embed
)

from utils import lists, image

if TYPE_CHECKING:
    from ..index import CustomClient


class Fun(commands.Cog):
    def __init__(self, bot):
        self.bot: "CustomClient" = bot

    async def send_image(
        self,
        ctx: Context,
        img: BytesIO | str,
        filename: str,
        content: str | None = None
    ):
        try:
            return ctx.response.send_message(
                content,
                file=File(img, filename=filename)
            )
        except Forbidden:
            return ctx.response.send_message(
                "I do not have permissions to send images to this channel ;-;"
            )
        except HTTPException as e:
            return ctx.response.send_message(
                f"Something went wrong ;-;\n> {e}"
            )

    async def api_image(self, ctx: Context, endpoint: str, filename: str, **params: str | int):
        """ Generate an image with api.alexflipnote.dev and send it. """
        r = await self.bot.state.http.request(
            "GET", f"https://api.alexflipnote.dev/{endpoint}",
            params=params, res_method="read"
        )

        if r.status != 200:
            return ctx.response.send_message(
                "I was unable to generate that image ;-;",
                ephemeral=True
            )

        return await self.send_image(ctx, BytesIO(r.response), filename)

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

    @commands.command(user_install=True)
    @commands.describe(text="Who do you want to pay respect for?")
    async def f(
        self,
        ctx: Context,
        text: commands.Range[str, 1, 128] | None = None
    ):
        """ Press F to pay respect. """
        hearts = ["❤", "💛", "💚", "💙", "💜"]

        response = f"**{ctx.user.display_name}** has paid their respects"
        if text:
            response += f" for **{text}**"
        response += f" {random.choice(hearts)}"

        return ctx.response.send_message(response)

    @commands.command(user_install=True)
    async def doot(self, ctx: Context):
        """ Doot doot doot. """
        return await self.send_image(
            ctx, "./assets/images/doot.gif", "doot.gif"
        )

    @commands.command(user_install=True)
    @commands.describe(
        user="Which 'pickle' do you want to measure?"
    )
    async def pickle(
        self,
        ctx: Context,
        user: commands.User | None = None
    ):
        """ Find out your pickle size! """
        user = user or ctx.user  # type: ignore
        random.seed(user.id)
        r = random.randint(1, 50)
        length = r / 1.17

        response = f"Your pickle size is **{length:.2f}cm** 🎀"
        if user.id != ctx.user.id:
            response = f"**{user}'s** pickle size is **{length:.2f}cm** 🎀"

        return ctx.response.send_message(response)

    @commands.command(user_install=True)
    @commands.describe(
        search="What do you want to search for?"
    )
    async def urban(self, ctx: Context, search: commands.Range[str, 1, 128]):
        """ Search for a word on Urban Dictionary. """
        async def call_after():
            try:
                r = await self.bot.state.http.request(
                    "GET",
                    "https://api.urbandictionary.com/v0/define",
                    params={"term": search},
                    res_method="json"
                )
            except Exception:
                return await ctx.edit_original_response(
                    content="Urban API returned invalid data, might be down atm."
                )

            if "error" in r.response:
                return await ctx.edit_original_response(
                    content="Nothing found on urban..."
                )
            if not r.response:
                return await ctx.edit_original_response(
                    content="I think the API broke... lol"
                )

            if not r.response.get("list"):
                return await ctx.edit_original_response(
                    content="Couldn't find your search in the dictionary..."
                )

            result = next(g for g in sorted(
                r.response["list"],
                reverse=True,
                key=lambda g: int(g["thumbs_up"])
            ))

            definition = result["definition"]
            if len(definition) >= 1000:
                definition = f"{definition[:1000].rsplit(' ', 1)[0]}..."

            return await ctx.edit_original_response(content=(
                f"## 📚 [{result['word']}](<{result['permalink']}>)\n"
                f"{definition}"
            ))

        return ctx.response.defer(thinking=True, call_after=call_after)

    @commands.command(user_install=True)
    @commands.describe(define="What do you want to define?")
    async def define(self, ctx: Context, define: commands.Range[str, 1, 128]):
        """ Find the definition of a word. """
        if not self.bot.config.get("API_RAPID"):
            return ctx.response.send_message(
                "This command is disabled due to no API token...\n"
                "-# Tell the developer lol",
                ephemeral=True
            )

        async def call_after():
            try:
                r = await self.bot.state.http.request(
                    "GET",
                    f"https://wordsapiv1.p.rapidapi.com/words/{define.lower()}",
                    res_method="json",
                    headers={
                        "X-RapidAPI-Key": self.bot.config["API_RAPID"],
                        "x-rapidapi-host": "wordsapiv1.p.rapidapi.com"
                    }
                )
            except Exception:
                return await ctx.edit_original_response(
                    content="Couldn't find anything from the API"
                )

            failed = f"Couldn't find anything on **{define.capitalize()}**"
            if r.response.get("success") is False:
                return await ctx.edit_original_response(content=failed)
            if not r.response.get("results", None):
                return await ctx.edit_original_response(content=failed)

            pron = ""
            pronunciation: str | dict | None = r.response.get("pronunciation", None)
            if isinstance(pronunciation, str):
                pron = f" | {pronunciation}"
            elif isinstance(pronunciation, dict):
                value = pronunciation.get("all") or next(iter(pronunciation.values()), None)
                if value:
                    pron = f" | {value}"

            message = [g["definition"].capitalize() for g in r.response["results"]]
            result = "\n".join([f"- {defines}" for i, defines in zip(range(5), message, strict=False)])
            return await ctx.edit_original_response(
                content=f"## 📚 {define.capitalize()} *( {pron} )*\n{result}"
            )

        return ctx.response.defer(thinking=True, call_after=call_after)

    @commands.command(user_install=True)
    @commands.guild_only()
    @commands.describe(
        user="Who shall receive the boot to the head?"
    )
    async def boot(self, ctx: Context, user: User):
        """ Throw a boot at someone >:3 """  # ruff: ignore[missing-terminal-punctuation]
        response = random.choice(lists.throwboot)
        return ctx.response.send_message(response.format(
            author=ctx.user.name, target=user.name
        ))

    @commands.command(user_install=True)
    @commands.guild_only()
    @commands.describe(
        user1="Who's the first lover?",
        user2="Who's the second lover?"
    )
    async def ship(
        self,
        ctx: Context,
        user1: User,
        user2: User
    ):
        """ Make a lovely ship <3 """  # ruff: ignore[missing-terminal-punctuation]
        if (user1 == ctx.user) and (user2 == ctx.user):
            return ctx.response.send_message(
                f"Lovely shi... Alone? Don't be like that {user1.name} ;-; *hugs you*"
            )

        firstpart, secondpart = (
            user1.name[:round(len(user1.name) / 2)],
            user2.name[round(len(user2.name) / 2):]
        )

        img = await image.gen_ship(
            self.bot,
            str(user1.display_avatar),
            str(user2.display_avatar)
        )

        return await self.send_image(
            ctx, img, "ship.png",
            f"## Lovely shipping~\nShip name: **{firstpart}{secondpart}**"
        )

    @commands.command(name="8ball", user_install=True)
    @commands.describe(
        question="What is your question for the 8ball?"
    )
    async def eightball(
        self,
        ctx: Context,
        question: commands.Range[str, 1, 256]
    ):
        """ Consult 8ball to receive an answer. """
        return ctx.response.send_message(
            f"🎱 **Question:** {question}\n"
            f"**Answer:** {random.choice(lists.ballresponse)}"
        )

    @commands.command(user_install=True)
    @commands.describe(
        user="Who shall receive the item?"
    )
    async def throw(self, ctx: Context, user: User):
        """ Throw something at someone >:3 """  # ruff: ignore[missing-terminal-punctuation]
        targetname = user.name
        authorname = ctx.user.name

        target = random.choice(lists.quotes)
        author = random.choice(lists.quotes2)
        item = random.choice(lists.throwitems)

        return ctx.response.send_message(
            f"**{authorname}** threw {item} at **{targetname}**\n\n"
            f"{targetname}: {target}\n"
            f"{authorname}: {author}"
        )

    @commands.command(user_install=True)
    @commands.describe(
        choices="Remember to use ',' to separate your choices"
    )
    async def choose(self, ctx: Context, choices: commands.Range[str, 1, 256]):
        """ Picks from a list of choices. Example: this, that, other. """
        if "," not in choices:
            return ctx.response.send_message(
                "You need to provide at least 2 choices...\n"
                "> **Hint:** separate them with a comma (,)",
                ephemeral=True
            )

        chosen = random.choice(choices.split(",")).strip()
        response = random.choice(lists.chooseresponse)
        return ctx.response.send_message(f"**{ctx.user.name}**, {response.format(c=chosen)}")

    @commands.command(user_install=True)
    @commands.describe(
        text="?desrever eb dluohs tahW"
    )
    async def reverse(self, ctx: Context, text: commands.Range[str, 1, 512]):
        """ !poow ,ffuts esreveR. """
        t_rev = text[::-1].replace("@", "@\u200B").replace("&", "&\u200B")
        return ctx.response.send_message(f"🔁 {t_rev}")

    @commands.command(user_install=True)
    @commands.describe(
        something="What do you want me to rate?"
    )
    async def ratewaifu(self, ctx: Context, something: commands.Range[str, 1, 128]):
        """ Rates what you desire, or your waifu. """
        big = random.randint(0, 100)
        smol = random.randint(0, 9)
        if big == 100:
            smol = 0

        return ctx.response.send_message(
            f"I'd rate {something} a **{big}.{smol} / 100**",
            allowed_mentions=AllowedMentions.none()
        )

    @commands.command(user_install=True)
    @commands.describe(
        achievement="So what achievement did we receive today?"
    )
    async def achievement(self, ctx: Context, achievement: commands.Range[str, 1, 512]):
        """ Get those achievements like in Minecraft! """
        return await self.api_image(
            ctx, "achievement", "achievement.png",
            text=achievement, icon=random.randint(1, 45)
        )

    async def give_user_item_cmd(
        self,
        ctx: Context,
        user: User,
        item: str,
        reason: str | None = None,
        add_sparkles: bool = False,
        file: File | None = None
    ):
        suffix = f"\n(ﾉ◕ヮ◕)ﾉ*:･ﾟ✧ {item}" if add_sparkles else ""
        reason_text = f"\n> {reason}\n" if reason else ""

        to_send = (
            f"{user.mention}, you got {item} from "
            f"{ctx.user.mention}{reason_text}{suffix}"
        )

        try:
            return ctx.response.send_message(to_send, file=file)
        except Forbidden:
            return ctx.response.send_message(to_send)

    @commands.command(user_install=True)
    @commands.describe(
        user="Who's getting the cookie? :D 🍪",
        reason="Why are you giving them a cookie?"
    )
    async def cookie(
        self,
        ctx: Context,
        user: User,
        reason: commands.Range[str, 1, 256] | None = None
    ):
        """ Give someone a cookie! 🍪 """  # ruff: ignore[missing-terminal-punctuation]
        return await self.give_user_item_cmd(
            ctx, user, "🍪", reason, add_sparkles=True
        )

    @commands.command(user_install=True)
    @commands.describe(
        user="Who's getting the fruitsnacks?",
        reason="Why are you giving them a fruitsnacks?"
    )
    async def fruitsnacks(
        self,
        ctx: Context,
        user: User,
        reason: commands.Range[str, 1, 256] | None = None
    ):
        """ Give someone a fruit. """
        fruit_choice = random.choice(["🍎", "🍍", "🍇", "🍊", "🍋", "🍓", "🍒", "🍉"])
        if (user.id == ctx.user.id):
            return ctx.response.send_message(
                f"**{ctx.user.name}**, you got a {fruit_choice}"
            )

        return await self.give_user_item_cmd(
            ctx, user, fruit_choice, reason,
            add_sparkles=True
        )

    @commands.command(user_install=True)
    @commands.describe(
        user="Who's getting the flower?",
        reason="Why are you giving them a flower?"
    )
    async def flower(
        self,
        ctx: Context,
        user: User,
        reason: commands.Range[str, 1, 256] | None = None
    ):
        """ Give someone a nice flower. """
        return await self.give_user_item_cmd(
            ctx, user, "🌻", reason,
            file=File("assets/images/flower.gif", filename="flower.gif")
        )

    @commands.command(user_install=True)
    @commands.describe(
        user="Who's getting the beer?",
        reason="Why are you giving them a beer?"
    )
    async def beer(
        self,
        ctx: Context,
        user: User,
        reason: commands.Range[str, 1, 256] | None = None
    ):
        """ Give someone a beer! 🍻 """  # ruff: ignore[missing-terminal-punctuation]
        if user.id == ctx.user.id:
            return await self.send_image(
                ctx, "assets/images/beer.gif", "beer.gif",
                f"**{ctx.user.name}**: paaaarty!🎉🍺"
            )

        if user.id == self.bot.user.id:
            return ctx.response.send_message("*drinks beer with you* 🍻")

        return await self.give_user_item_cmd(ctx, user, "🍺", reason)

    @commands.command(user_install=True)
    async def woop(self, ctx: Context):
        """ Woop woop! """
        return await self.send_image(ctx, "assets/images/woop.gif", "woop.gif")

    async def simple_api_request(self, ctx: Context, url: str, json_key: str):
        try:
            r = await self.bot.state.http.request("GET", url, res_method="json")
        except Exception:
            return ctx.response.send_message("The image API seems to be down atm ;-;")
        if r.status != 200 or not isinstance(r.response, dict) or json_key not in r.response:
            return ctx.response.send_message("Couldn't find any images ;-;")
        return ctx.response.send_message(r.response[json_key])

    @commands.command(user_install=True)
    async def cat(self, ctx: Context):
        """ Posts a random cat. """
        return await self.simple_api_request(ctx, "https://api.alexflipnote.dev/cats", "file")

    @commands.command(user_install=True)
    async def coffee(self, ctx: Context):
        """ Posts a random coffee image. """
        return await self.simple_api_request(ctx, "https://coffee.alexflipnote.dev/random.json", "file")

    @commands.command(user_install=True)
    async def neko(self, ctx: Context):
        """ Posts a random neko. """
        return await self.simple_api_request(ctx, "https://nekos.life/api/neko", "neko")

    @commands.command(user_install=True)
    async def dog(self, ctx: Context):
        """ Posts a random dog. """
        return await self.simple_api_request(ctx, "https://api.alexflipnote.dev/dogs", "file")

    @commands.command(user_install=True)
    async def sadcat(self, ctx: Context):
        """ Posts a random sadcat. """
        return await self.simple_api_request(ctx, "https://api.alexflipnote.dev/sadcat", "file")

    @commands.command(user_install=True)
    async def birb(self, ctx: Context):
        """ Posts a random birb. """
        return await self.simple_api_request(ctx, "https://api.alexflipnote.dev/birb", "file")

    @commands.command(user_install=True)
    @commands.describe(
        text="Now what is the fact today?"
    )
    async def facts(self, ctx: Context, text: commands.Range[str, 1, 130]):
        """ Boost your ego by making everything you say a fact. """
        return await self.api_image(ctx, "facts", "facts.png", text=text)

    @commands.command(user_install=True)
    @commands.describe(
        text="What are you calling? What happened???"
    )
    async def calling(self, ctx: Context, text: commands.Range[str, 1, 100]):
        """ Tom & Jerry calling meme generator. """
        return await self.api_image(ctx, "calling", "calling.png", text=text)

    @commands.command(user_install=True)
    @commands.describe(
        top="Top text",
        bottom="Bottom text"
    )
    async def drake(
        self, ctx: Context,
        top: commands.Range[str, 1, 50],
        bottom: commands.Range[str, 1, 50]
    ):
        """  That? Nah fam. """
        return await self.api_image(ctx, "drake", "drake.png", top=top, bottom=bottom)

    @commands.command(user_install=True)
    @commands.describe(
        user="The user who shall be shamed!!1"
    )
    async def shame(self, ctx: Context, user: User):
        """ Make someone walk the 'dock of shame'. """
        try:
            img = await image.create_shame(self.bot, str(user.display_avatar))
        except UnidentifiedImageError:
            return ctx.response.send_message(
                "I was unable to parse the target image..",
                ephemeral=True
            )

        return await self.send_image(ctx, img, "shame.png")

    @commands.command(user_install=True)
    @commands.choices(colour_choice={
        "red": "🟥⬜ Red background, white text",
        "black": "⬛⬜ Black background, white text",
        "white": "⬜⬛ White background, black text",
    })
    @commands.describe(
        text="What will the new Supreme logo say?",
        colour_choice="What colour should the background and text be?"
    )
    async def supreme(
        self,
        ctx: Context,
        text: commands.Range[str, 1, 256],
        colour_choice: commands.Choice[str]
    ):
        """ Supreme logo generator. """
        return await self.api_image(
            ctx, "supreme", "supreme.png",
            text=text, colour=colour_choice.key
        )

    @commands.command(user_install=True)
    @commands.describe(
        top_text="Top text",
        bottom_text="Bottom text"
    )
    async def didyoumean(
        self,
        ctx: Context,
        top_text: commands.Range[str, 1, 50],
        bottom_text: commands.Range[str, 1, 50]
    ):
        """ Make a fake Google 'Did you mean' image. """
        return await self.api_image(
            ctx, "didyoumean", "didyoumean.png",
            top=top_text, bottom=bottom_text
        )

    @commands.command(user_install=True)
    @commands.describe(
        text="What is the truth scroll saying?"
    )
    async def scroll(self, ctx: Context, text: commands.Range[str, 1, 256]):
        """  The sacred scroll has something to say! """
        return await self.api_image(ctx, "scroll", "scrolloftruth.png", text=text)

    @commands.command(user_install=True)
    @commands.describe(
        user1="First user to compare",
        user2="Second user to compare"
    )
    async def lovecalc(
        self,
        ctx: Context,
        user1: User,
        user2: User
    ):
        """ Calculate the love beetween two persons. """
        if user1.id == user2.id and user1.id == ctx.user.id:
            return await self.send_image(
                ctx, "assets/images/selfhug.gif", "selfhug.gif",
                "Sorry to see you alone..."
            )

        if user1.id == ctx.bot.user.id or user2.id == ctx.bot.user.id:
            return ctx.response.send_message("B-but I don't have feelings :(")

        if user1.id == user2.id:
            return ctx.response.send_message("I-I'm not sure that's possible...")

        random.seed(user1.id + user2.id)
        percent = random.randint(0, 100)
        em = Embed(
            title="❤ Love Calculator ❤",
            colour=self.bot.branding_colour
        )
        em.description = f"Love between {user1.name} and {user2.name} is at **{percent}%**"

        if percent == 100:
            em.description += "\n`Love is in the air\nOh, oh, oh, oh, uh`"

        return ctx.response.send_message(embed=em)


async def setup(bot: "CustomClient"):
    """ Setup the cog. """
    await bot.add_cog(Fun(bot))
