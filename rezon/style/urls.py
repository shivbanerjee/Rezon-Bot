import os

_CLIENT_ID = os.getenv("DISCORD_CLIENT_ID") or os.getenv("CLIENT_ID") or ""
_PLACEHOLDER_IMG = "https://cdn.discordapp.com/embed/avatars/0.png"

SUPPORT_SERVER = os.getenv("SUPPORT_URL", "https://discord.gg/yourserver")
WEBSITE = SUPPORT_SERVER
PRIVACY_POLICY = SUPPORT_SERVER
TERMS_OF_SERVICE = SUPPORT_SERVER
VOTE = SUPPORT_SERVER
INVITE = f"https://discord.com/oauth2/authorize?client_id={_CLIENT_ID}&scope=bot+applications.commands&permissions=8"

ANTINUKE = _PLACEHOLDER_IMG
GIVEAWAY = _PLACEHOLDER_IMG
TICKET = _PLACEHOLDER_IMG
DEFAULT_MUSIC_BANNER = _PLACEHOLDER_IMG
