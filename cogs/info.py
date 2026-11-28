import random
import operator

from typing import TYPE_CHECKING

from discord_http import (
    commands, Context, View, TextDisplayComponent,
    SeparatorComponent, MessageFlags, ContainerComponent, SectionComponent
)

if TYPE_CHECKING:
    from ..index import CustomClient


class Information(commands.Cog):
    def __init__(self, bot):
        self.bot: "CustomClient" = bot

    @commands.command(user_install=True)
    async def ping(self, ctx: Context):
        """ Pong! Check if the bot is online! """
        return ctx.response.send_message(random.choice([
            "pong!", "pong", "...", "ping",
            "i-it's not like i wanted to say 'pong' or anything..."
        ]))

    @commands.command(user_install=True)
    async def support(self, ctx: Context):
        """Get an invite to our support server!"""
        return ctx.response.send_message(
            f"## Here you go {ctx.user.name} 🎀\n"
            f"{self.bot.config['DISCORD_INVITE']}"
        )

    @commands.command(user_install=True)
    async def invite(self, ctx: Context):
        """ Invite me to your server. """
        return ctx.response.send_message(
            "## Use this URL to invite me 🎀\n"
            "https://discord.com/oauth2/authorize?client_id=195244341038546948"
        )

    @commands.command(user_install=True)
    async def source(self, ctx: Context):
        """ View the source code of me. """
        return ctx.response.send_message(
            "## 📜 Source code\n"
            "https://github.com/KawaiiBot/KawaiiBot"
        )

    @commands.command(user_install=True)
    async def about(self, ctx: Context):
        """ About me~ """  # ruff: ignore[missing-terminal-punctuation]
        view = View(
            ContainerComponent(
                SectionComponent(
                    f"## ℹ️ About {ctx.bot.user.name}\n"  # ruff: ignore[ambiguous-unicode-character-string]
                    "Developer: [AlexFlipnote](<https://github.com/AlexFlipnote>)\n"
                    "Library: [discord.http](<https://github.com/AlexFlipnote/discord.http>)\n"
                    f"Support server: {self.bot.config['DISCORD_INVITE']}",
                    accessory=ctx.bot.user.display_avatar
                ),
                colour=self.bot.branding_colour
            )
        )

        return ctx.response.send_message(
            view=view,
            flags=MessageFlags.is_components_v2
        )

    @commands.command(name="help", user_install=True)
    @commands.describe(
        name="The name of the command you want to get help for"
    )
    async def help_command(
        self,
        ctx: Context,
        name: str | None = None
    ):
        """ Shows information about my lovely commands. """
        if not name:
            return ctx.response.send_message(
                "# 🔗 <https://kawaiibot.dev/commands/>\n"
                "-# Hint: You can type in the `name` argument to get more info about a specific command!"
            )

        raw_commands = self.bot.get_all_commands(cogs=False)
        command = next((g for g in raw_commands if g["name"] == name), None)

        if not command:
            return ctx.response.send_message(
                f"Could not find a command called **{name}**",
                ephemeral=True
            )

        user_install_promo = ""
        if command["user_install"]:
            user_install_promo = "\n-# > Also available with **user commands** ✨"

        view = View(TextDisplayComponent(
            f"# {command['mention']}\n{command['description']}"
            f"{user_install_promo}"
        ))

        if command["parameters"]:
            for k, v in command["parameters"].items():
                title = (
                    f"{k}"
                    if v.get("required", False)
                    else f"{k} (optional)"
                )

                desc = ""
                if v.get("description", ""):
                    desc = f"\n-# {v['description']}"

                view.add_item(SeparatorComponent())
                view.add_item(TextDisplayComponent(f"{title}{desc}"))

        return ctx.response.send_message(
            view=view,
            flags=MessageFlags.is_components_v2,
        )

    @help_command.autocomplete(name="name")
    async def help_autocomplete(self, ctx: Context, current: str):
        cmds = {}

        is_guild = False
        if ctx.guild:
            is_guild = bool(self.bot.get_guild(ctx.guild.id))

        for g in sorted(self.bot.get_all_commands(cogs=False), key=operator.itemgetter("name")):
            if not is_guild and not g["user_install"]:
                continue

            if (
                current.lower() in f"/{g['name'].lower()}" or
                current.lower() in g["description"].lower()
            ):
                cmds[g["name"]] = f"/{g['name']}"

        if not cmds:
            return ctx.response.send_autocomplete({
                "invalid": "No commands found with that name..."
            })

        return ctx.response.send_autocomplete(cmds)


async def setup(bot: "CustomClient"):
    """ Setup the cog. """
    await bot.add_cog(Information(bot))
