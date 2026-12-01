import logging
import time

from typing import TYPE_CHECKING

from discord_http import commands, errors, Context, InteractionType, User

if TYPE_CHECKING:
    from ..index import CustomClient

_log = logging.getLogger("discord_http")


class Events(commands.Cog):
    def __init__(self, bot):
        self.bot: "CustomClient" = bot

    @commands.listener()
    async def on_interaction_error(
        self,
        ctx: Context,
        error: errors.DiscordException
    ):
        # Library already replies to the user with an ephemeral message
        if isinstance(error, errors.CheckFailed):
            return

        # Interaction response is gone (dismissed/deleted), nothing to edit anymore
        if isinstance(error, errors.NotFound) and "10015" in str(error):
            _log.warning(f"Unknown Webhook while handling /{getattr(ctx.command, 'name', '?')}, ignoring")
            return

        error_timestamp = int(time.time())
        _log.error(f"ERROR:{error_timestamp}", exc_info=error)

        to_send = (
            f"> ⚠️ Error: `{error_timestamp}`\n"
            "I experienced an **unexpected error** while trying to do the command.\n"
            "Please report this issue to my server if you can~\n"
            f"{self.bot.config['DISCORD_INVITE']}"
        )

        try:
            await ctx.user.send(to_send)
        except Exception as e:
            _log.error("Failed to send error message to user", exc_info=e)

    def dig_options(self, data: dict) -> list[tuple[str, str]]:
        options = []

        for option in data.get("options", []):
            if option.get("options", None):
                options = self.dig_options(option)

            if option.get("name", None) and option.get("value", None):
                options.append((option["name"], option["value"]))

        return options

    def dig_command_name(self, data: dict):
        name = []

        def digging_recurse(d: dict):
            for option in d.get("options", []):
                if option.get("name", None) and not option.get("value", None):
                    name.append(option["name"])

                if option.get("options", None):
                    digging_recurse(option)

        digging_recurse(data)
        return " ".join(name)

    @commands.listener()
    async def on_event_error(self, _client: User, e: Exception):
        _log.error("An error happened", exc_info=e)

    @commands.listener()
    async def on_raw_interaction(self, data: dict):
        ctx = Context(self.bot, data)

        data = data.get("data", {})
        custom_id = data.get("custom_id", None)
        values = data.get("values", [])
        components = data.get("components", [])
        options = self.dig_options(data)
        cmd_name = data.get("name", None)

        guild_name = ctx.guild.id if ctx.guild else "Private message"

        print_start = (
            f"{guild_name} > {ctx.user} >"
        )

        print_end = None

        # Button
        if int(ctx.command_type) == 2:
            print_end = f"[button] {custom_id}"

        # Select
        elif int(ctx.command_type) in [3, 5, 6, 7, 8]:
            print_end = f"[select] {custom_id} {values}"

        # Modal
        elif components:
            pretty_answers = [
                g["components"][0]["value"]
                for g in components if g["type"] == 1
            ]
            print_end = f"[modal] {pretty_answers}"

        # Command
        elif cmd_name:
            if int(ctx.command_type) == InteractionType.application_command_autocomplete:
                return

            subcmd = self.dig_command_name(data)
            if subcmd:
                cmd_name = f"{cmd_name} {subcmd}"

            pretty_options = " ".join([
                f"<{name} value='{value}'>" for name, value in options
            ])
            print_end = f"/{cmd_name} {pretty_options}"

        if not print_end:
            return

        _log.info(f"{print_start} {print_end}")


async def setup(bot: "CustomClient"):
    """ Setup the cog. """
    await bot.add_cog(Events(bot))
