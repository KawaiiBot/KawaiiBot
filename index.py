import logging
import os
import traceback

from aiohttp import web
from dotenvplus import DotEnv
from typing import overload

from discord_http import Client, AllowedMentions
from discord_http.commands import Command, SubCommand, SubGroup

config = DotEnv(".env")


class CustomClient(Client):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.config: DotEnv = config
        self.branding_colour: int = 0xC29FAF

        self.backend.router.add_get("/commands", self.commands_dump)

    def traceback_maker(self, err: Exception, advance: bool = True):
        """ Makes a traceback for the error. """
        traceback_ = "".join(traceback.format_tb(err.__traceback__))
        error = f"```py\n{traceback_}{type(err).__name__}: {err}\n```"
        return error if advance else f"{type(err).__name__}: {err}"

    @overload
    def get_all_commands(
        self,
        *,
        cogs: bool = True,
        remove: list[str] | None = None
    ) -> dict:
        ...

    @overload
    def get_all_commands(
        self,
        *,
        cogs: bool = False,
        remove: list[str] | None = None
    ) -> list[dict]:
        ...

    def get_all_commands(self, *, cogs: bool = True, remove: list[str] | None = None) -> dict | list[dict]:
        """ Gets all the commands on the bot in a neatly formatted way. """
        def parse_cmd(
            cmd: Command | SubCommand,
            name: str | None = None,
            user_install: bool = False
        ):
            id_ = cmd.id
            cmd_holder = cmd

            while cmd_holder.parent:
                cmd_holder = cmd_holder.parent
            id_ = cmd_holder.id

            payload = {
                "name": name or cmd.name,
                "id": id_,
                "mention": f"</{name or cmd.name}:{id_}>",
                "description": cmd.description or "No description provided...",
                "user_install": user_install or cmd.user_install,
                "parameters": {
                    g["name"]: {
                        "description": g.get("description", "..."),
                        "required": g.get("required", False)
                    }
                    for g in cmd.options
                }
            }

            if remove:
                for name in remove:
                    try:
                        del payload[name]
                    except Exception:
                        pass

            return payload

        def dig_cmd(
            cmd: Command | SubGroup,
            name: str | None = None,
            user_install: bool = False
        ) -> list[dict]:
            """
            Recursively digs through commands and subgroups.

            Building a list of parsed commands.
            """
            commands = []

            # If a name is provided, append the command name to it
            full_name = f"{name} {cmd.name}" if name else cmd.name
            is_user_install = user_install or cmd.user_install

            if isinstance(cmd, SubGroup):
                # If the command is a subgroup, recurse into each command within it
                for _, sub_cmd in cmd.subcommands.items():
                    commands.extend(dig_cmd(sub_cmd, full_name, is_user_install))
            else:
                # If it's a regular command, parse and append it
                commands.append(parse_cmd(cmd, full_name, is_user_install))

            return commands

        if cogs:
            command_collector = {}
            for _, cmd in self.commands.items():
                cog_name = str(type(cmd.cog).__name__)
                if cog_name not in command_collector:
                    command_collector[cog_name] = []

                if cmd.parent:
                    continue

                command_collector[cog_name].extend(dig_cmd(cmd))

        else:
            command_collector = []
            for _, cmd in self.commands.items():
                if cmd.parent:
                    continue
                command_collector.extend(dig_cmd(cmd))

        return command_collector

    async def commands_dump(self, _request: web.Request):
        return self.backend.jsonify(
            self.get_all_commands(remove=["id", "mention"])
        )

    async def setup_hook(self):
        for file in os.listdir("./cogs"):
            if not file.endswith(".py"):
                continue
            await self.load_extension(f"cogs.{file[:-3]}")


client = CustomClient(
    token=config["DISCORD_TOKEN"],
    sync=config["DISCORD_SYNC_COMMANDS"],
    debug_events=True,
    guild_id=config.get("DISCORD_GUILD_ID", None),
    logging_level=logging.DEBUG if config["HTTP_DEBUG"] else logging.INFO,
    allowed_mentions=AllowedMentions(
        everyone=False, users=True, roles=False
    ),
)

client.start(
    host=config["HTTP_HOST"],
    port=config["HTTP_PORT"],
)
