# KawaiiBot
A fun, reaction-packed Discord bot, running entirely on HTTP interactions.

[![Invite KawaiiBot](https://img.shields.io/badge/Invite-KawaiiBot-ff69b4?logo=discord&logoColor=white)](https://discord.com/oauth2/authorize?client_id=195244341038546948)
[![Website](https://img.shields.io/badge/Website-kawaiibot.dev-ff69b4)](https://kawaiibot.dev/)
[![Built with discord.http](https://img.shields.io/badge/Built%20with-discord.http-5865F2)](https://github.com/AlexFlipnote/discord.http)

## Built with discord.http
KawaiiBot is powered by [discord.http](https://github.com/AlexFlipnote/discord.http), a Python library for Discord bots that use
HTTP interactions instead of a gateway connection. There's no websocket to keep alive and no shards to manage: Discord sends
each interaction to a web server, and the bot replies.

If you are curious what a real, production bot looks like on discord.http, this repository is meant to be read.

## Contributing
Issues and pull requests are welcome. If your question is about the library itself rather than the bot,
please open it on [discord.http](https://github.com/AlexFlipnote/discord.http/issues) instead.

## License
KawaiiBot is licensed under the [GNU Affero General Public License v3.0](LICENSE).
If you run a modified version of this bot as a service, you must make your source code available under the same license.
