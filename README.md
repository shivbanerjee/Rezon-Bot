# Rezon Bot

<p align="center">
  <strong>A feature-rich Discord bot built with Python</strong><br>
  Moderation • Security • Automation • Tickets • Music • Community tools
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Discord.py" src="https://img.shields.io/badge/Discord.py-2.x-5865F2?logo=discord&logoColor=white">
  <img alt="Database" src="https://img.shields.io/badge/Database-PostgreSQL-4169E1?logo=postgresql&logoColor=white">
  <img alt="Status" src="https://img.shields.io/badge/Status-Development-orange">
</p>

Rezon is a customizable Discord bot project with modular commands and community-management features. Configure your own Discord application and PostgreSQL database to run your instance.

## Features

- **Moderation:** ban, kick, mute, warn, purge, channel locking and related tools
- **Server security:** antinuke and whitelist controls
- **Auto moderation:** configurable automod tools
- **Tickets:** ticket setup and ticket management
- **Music:** playback controls and queue management (requires a compatible Lavalink node)
- **Welcome system:** configurable member welcome messages
- **Temporary voice channels:** create and manage temporary voice channels
- **Giveaways, polls and reaction roles**
- **Utility, fun and server-information commands**
- **PostgreSQL storage** with async database support

> Feature availability and configuration depend on the current source code and your Discord server setup.

## Project structure

```text
Rezon_Bot/
├── bot.py                 # Main entry point
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
├── emojis/                # Custom emoji assets
├── rezon/
│   ├── commands/          # Bot command modules
│   ├── config/            # Configuration
│   ├── engine/            # Bot engine
│   ├── events/             # Discord event handlers
│   ├── modules/            # Feature modules
│   ├── startup/            # Startup tasks
│   ├── style/              # Styling and image assets
│   └── workflows/          # Internal workflows
└── storage/                # Database/storage modules
```

## Requirements

- Python 3.10 or newer
- A Discord application and bot token
- A PostgreSQL database
- A Lavalink server for music functionality

## Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/YOUR_USERNAME/Rezon-Bot.git
   cd Rezon-Bot
   ```

2. **Create and activate a virtual environment** (recommended)

   ```bash
   python -m venv .venv
   ```

   Windows:
   ```bash
   .venv\Scripts\activate
   ```

   macOS / Linux:
   ```bash
   source .venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Copy `.env.example` to `.env`, then fill in your own values.

   Linux / macOS:
   ```bash
   cp .env.example .env
   ```

   Windows:
   ```powershell
   copy .env.example .env
   ```

   At minimum, configure:
   - `DISCORD_TOKEN`
   - `CLIENT_ID`
   - `OWNER_ID`
   - `NEON_DATABASE_URL`

   Keep `.env` private. Never commit bot tokens, database passwords, API keys, or webhook URLs.

5. **Run the bot**

   ```bash
   python bot.py
   ```

## Discord setup

In the Discord Developer Portal:

1. Create an application and add a bot.
2. Copy the bot token into your private `.env` file.
3. Enable the privileged intents required by the features you use (such as Server Members and Message Content).
4. Invite the bot to your server with only the permissions it needs.

## Database

The project uses PostgreSQL through `asyncpg`. You can use a PostgreSQL provider such as Neon and place its connection string in `NEON_DATABASE_URL`.

Make sure your database is configured before starting the bot. Review the storage modules for the tables and schema expected by this version of the project.

## Configuration

See `.env.example` for the available environment variables. Do not put real credentials in that file; use `.env` locally.

## Contributing

Issues and pull requests are welcome. Please describe changes clearly and avoid committing secrets, generated files, or private server data.

## Security

If you discover a security issue, do not publish tokens or exploit details in a public issue. Rotate any credential that may have been exposed and report the issue privately to the repository owner.

## Credits

Created by **Shivam / Zector**.

---

<p align="center">Made with ❤️ for Discord communities</p>
