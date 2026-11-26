"""Rezon Bot  |  Made By Shivam / Zector
pip install -r requirements.txt   (copy .env.example -> .env and fill it)
"""
import os
import discord
from dotenv import load_dotenv
from discord.ext import commands

load_dotenv()
from rezon.engine.Bot import AutoShardedBot  # command engine (after .env is loaded)
TOKEN = os.getenv("DISCORD_TOKEN")
CLIENT_ID = os.getenv("CLIENT_ID", "")
OWNER_ID = int(os.getenv("OWNER_ID", "0") or 0)
NAME = os.getenv("BOT_NAME", "Rezon")
PREFIX = os.getenv("PREFIX", "&")
BRAND = "Made By Shivam / Zector"
COLOR = int(os.getenv("EMBED_COLOR", "FF6A00"), 16)
SUPPORT_URL = os.getenv("SUPPORT_URL", "https://discord.gg/yourserver")
INVITE_URL = f"https://discord.com/oauth2/authorize?client_id={CLIENT_ID}&scope=bot+applications.commands&permissions=8"
EMOJI_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "emojis")

# name -> (emoji key, fallback unicode, commands)
CATEGORIES = {
    "Antinuke":       ("antinuke",      "🛡️", ["antinuke enable", "antinuke disable", "whitelist add", "whitelist remove"]),
    "AutoMod":        ("automod",       "🤖", ["automod enable", "automod badwords", "automod antilink", "automod antispam"]),
    "Moderation":     ("moderation",    "❌", ["ban", "kick", "mute", "unmute", "warn", "purge", "lock", "unlock"]),
    "General":        ("general",       "🛠️", ["ping", "stats", "invite", "support"]),
    "Utility":        ("utility",       "🎙️", ["avatar", "banner", "serverinfo", "userinfo", "snipe"]),
    "Welcome":        ("welcome",       "📥", ["welcome enable", "welcome channel", "welcome message", "welcome test"]),
    "TempVc":         ("tempvc",        "🎙️", ["tempvc setup", "tempvc remove", "tempvc limit"]),
    "Ticket":         ("ticket",        "🎫", ["ticket setup", "ticket close", "ticket add", "ticket remove"]),
    "Reaction Roles": ("reactionroles", "➕", ["rr add", "rr remove", "rr list"]),
    "Polls":          ("polls",         "📊", ["poll create", "poll end"]),
    "Staff Apply":    ("staffapply",    "🛠️", ["apply setup", "apply questions", "apply review"]),
    "Music":          ("music",         "🔊", ["play", "pause", "skip", "queue", "volume", "loop"]),
    "Fun":            ("fun",           "🎮", ["meme", "8ball", "joke", "hug", "slap"]),
    "Boost":          ("boost",         "💎", ["boost setup", "boost message", "boost test"]),
    "Giveaway":       ("giveaway",      "🎁", ["gstart", "gend", "greroll"]),
}
NAMES = list(CATEGORIES)
FALLBACK = {"home": "🏠", "compass": "🧭", "browse": "☄️", "prefix": "🧩", "help": "🔍"}
EMO = {}  # filled on startup with uploaded custom emojis


def em(key: str) -> str:
    if key in EMO:
        return EMO[key]
    for _, (k, fb, _c) in CATEGORIES.items():
        if k == key:
            return fb
    return FALLBACK.get(key, "▫️")


def cat_em(name: str) -> str:
    return em(CATEGORIES[name][0])


# Reo-style emoji constants -> Rezon's own uploaded emoji (only where Rezon has a matching one)
RZ_MAP = {"ANTINUKE": "antinuke", "SECURITY": "antinuke", "AUTOMOD": "automod", "MODERATION": "moderation",
          "TICKET": "ticket", "MUSIC": "music", "FUN": "fun", "GIVEAWAY": "giveaway", "BOOST": "boost",
          "WELCOME": "welcome", "WELCOMER": "welcome", "HELP": "help", "HOME": "home", "GENERAL": "general",
          "UTILS": "utility"}


def use_rezon_emojis():
    from rezon.style import emoji as cmd_emoji
    for const, key in RZ_MAP.items():
        if key in EMO:
            setattr(cmd_emoji, const, EMO[key])


# cog name -> help category. Commands that Rezon's list above doesn't mention are added here.
COG_TO_CAT = {"Security": "Antinuke", "Automod": "AutoMod", "Moderation": "Moderation", "Utils": "Utility",
              "Welcomer": "Welcome", "Ticket": "Ticket", "Music": "Music", "Fun": "Fun",
              "Giveaway": "Giveaway", "Voice": "Voice"}
CATEGORIES.setdefault("Voice", ("voice", "🎤", []))
CATEGORIES.setdefault("More", ("more", "⚙️", []))


def extend_help(bot):
    covered = {c.split()[0] for v in CATEGORIES.values() for c in v[2]}
    for cog in bot.cogs.values():
        info = getattr(cog, "cog_info", None)
        if info is not None and getattr(info, "hidden", False):
            continue
        cat = COG_TO_CAT.get(cog.qualified_name, "More")
        for cmd in sorted(cog.get_commands(), key=lambda c: c.name):
            if cmd.hidden or cmd.name in covered:
                continue
            covered.add(cmd.name)
            CATEGORIES[cat][2].append(cmd.name)
    for name in [n for n, v in CATEGORIES.items() if not v[2]]:
        del CATEGORIES[name]
    NAMES[:] = list(CATEGORIES)


def pe(s: str):
    return discord.PartialEmoji.from_str(s)


def home_embed(bot, mode_label="Select Menu"):
    total = sum(len(v[2]) for v in CATEGORIES.values())
    lines = "\n".join(f"{cat_em(n)} **{n}**" for n in NAMES)
    e = discord.Embed(
        title=f"Hey, I'm {NAME}",
        description=f"Total Cmds: **{total}** • My Prefix is `{PREFIX}`\n\n"
                    f"> Pick a category to see its full command list.\n\n{lines}",
        color=COLOR,
    )
    e.set_thumbnail(url=bot.user.display_avatar.url)
    e.set_footer(text=f"Home • {mode_label} | {BRAND}")
    return e


def category_embed(name, mode_label):
    body = "\n".join(f"`{PREFIX}{c}`" for c in CATEGORIES[name][2])
    e = discord.Embed(title=f"{cat_em(name)} {name}", description=body, color=COLOR)
    e.set_footer(text=f"Home › {name} • {mode_label} | {BRAND}")
    return e


class HelpView(discord.ui.View):
    def __init__(self, bot, author_id, mode="select", index=-1):
        super().__init__(timeout=180)
        self.bot, self.author_id, self.mode, self.index = bot, author_id, mode, index
        self.build()

    @property
    def label(self):
        return {"select": "Select Menu", "button": "Button Menu", "nav": "Nav Menu"}[self.mode]

    def build(self):
        self.clear_items()
        if self.mode == "select":
            sel = discord.ui.Select(
                placeholder="Browse a category",
                options=[discord.SelectOption(label=n, emoji=pe(cat_em(n)), value=n) for n in NAMES],
            )
            sel.callback = self.on_select
            self.add_item(sel)
        elif self.mode == "button":
            for n in NAMES:
                b = discord.ui.Button(label=n, emoji=pe(cat_em(n)), style=discord.ButtonStyle.secondary)
                b.callback = self.cat_cb(n)
                self.add_item(b)
        else:
            prev = discord.ui.Button(emoji="◀️", style=discord.ButtonStyle.secondary)
            nxt = discord.ui.Button(emoji="▶️", style=discord.ButtonStyle.secondary)
            prev.callback, nxt.callback = self.on_prev, self.on_next
            self.add_item(prev)
            self.add_item(nxt)

        bm = discord.ui.Button(label="Button Menu", style=discord.ButtonStyle.secondary, row=4)
        nm = discord.ui.Button(label="Nav Menu", style=discord.ButtonStyle.secondary, row=4)
        hm = discord.ui.Button(emoji=pe(em("home")), style=discord.ButtonStyle.secondary, row=4)
        bm.callback, nm.callback, hm.callback = self.mode_cb("button"), self.mode_cb("nav"), self.on_home
        for b in (bm, nm, hm):
            self.add_item(b)

    async def interaction_check(self, i):
        if i.user.id != self.author_id:
            await i.response.send_message(f"Ye menu tumhara nahi hai. | {BRAND}", ephemeral=True)
            return False
        return True

    def current(self):
        return home_embed(self.bot, self.label) if self.index < 0 else category_embed(NAMES[self.index], self.label)

    async def refresh(self, i):
        self.build()
        await i.response.edit_message(embed=self.current(), view=self)

    async def on_select(self, i):
        self.index = NAMES.index(i.data["values"][0]); await self.refresh(i)

    def cat_cb(self, n):
        async def cb(i):
            self.index = NAMES.index(n); await self.refresh(i)
        return cb

    def mode_cb(self, m):
        async def cb(i):
            self.mode = m; await self.refresh(i)
        return cb

    async def on_prev(self, i):
        self.index = (self.index - 1) % len(NAMES); await self.refresh(i)

    async def on_next(self, i):
        self.index = (self.index + 1) % len(NAMES); await self.refresh(i)

    async def on_home(self, i):
        self.index = -1; await self.refresh(i)


class LinkView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(discord.ui.Button(label="Support ↗", url=SUPPORT_URL))
        self.add_item(discord.ui.Button(label="Invite Me ↗", url=INVITE_URL))


class Rezon(AutoShardedBot):
    async def setup_hook(self):
        """Auto-upload emoji pack (emojis/ folder) as application emojis, once."""
        try:
            existing = {e.name: e for e in await self.fetch_application_emojis()}
            for f in sorted(os.listdir(EMOJI_DIR)):
                if not f.endswith(".png"):
                    continue
                name = f[:-4]
                if name not in existing:
                    with open(os.path.join(EMOJI_DIR, f), "rb") as fh:
                        existing[name] = await self.create_application_emoji(name=name, image=fh.read())
                    print(f"Uploaded emoji: {name}")
            for name, emoji in existing.items():
                if name.startswith("rz_"):
                    EMO[name[3:]] = str(emoji)
            print(f"Emoji pack ready ({len(EMO)})")
        except Exception as ex:
            print("Emoji upload failed, using unicode fallback:", ex)

        # ---- load the command pack (database + all commands) ----
        from rezon.workflows.bootstrap import prepare_runtime
        await prepare_runtime()
        use_rezon_emojis()
        await self.load_extension("rezon.src")
        extend_help(self)


bot = Rezon(command_prefix=PREFIX, intents=discord.Intents.all(), help_command=None)


@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} | {BRAND}")


@bot.event
async def on_message(msg):
    if msg.author.bot:
        return
    if msg.content.strip() in (f"<@{bot.user.id}>", f"<@!{bot.user.id}>"):
        e = discord.Embed(
            title=f"Welcome To {NAME}",
            description=f"{em('home')} Hey {msg.author.mention}....\nYou called me?\n\n"
                        f"{em('prefix')} Prefix: `{PREFIX}`\n"
                        f"{em('help')} Try `{PREFIX}help` if you're confused.",
            color=COLOR,
        )
        e.set_footer(text=BRAND)
        return await msg.reply(embed=e, view=LinkView(), mention_author=False)
    await bot.process_commands(msg)


@bot.command(name="help")
async def help_cmd(ctx):
    await ctx.reply(embed=home_embed(bot), view=HelpView(bot, ctx.author.id), mention_author=False)


if not TOKEN:
    raise SystemExit("DISCORD_TOKEN missing. Copy .env.example to .env and fill it.")
bot.run(TOKEN)
