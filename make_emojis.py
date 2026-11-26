"""Rezon emoji pack generator. Made By Shiv / Zector"""
import math, os
from PIL import Image, ImageDraw

S = 512          # draw big, downscale to 128 for smooth edges
OUT = "emojis"
BG = (30, 30, 36, 255)
os.makedirs(OUT, exist_ok=True)


def canvas():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, S - 1, S - 1), radius=110, fill=BG)
    return im, d


def p(x, y):  # percent coords -> px
    return (x * S / 100, y * S / 100)


def pts(lst):
    return [p(x, y) for x, y in lst]


def save(name, im):
    im.resize((128, 128), Image.LANCZOS).save(f"{OUT}/{name}.png")


def shield(d):
    d.polygon(pts([(50, 15), (82, 27), (80, 58), (50, 86), (20, 58), (18, 27)]), fill=(250, 190, 20))
    d.polygon(pts([(50, 27), (70, 35), (68, 55), (50, 72), (32, 55), (30, 35)]), fill=(40, 40, 46))


def automod(d):
    d.rounded_rectangle((*p(18, 25), *p(82, 75)), radius=40, fill=(70, 80, 230))
    d.ellipse((*p(33, 38), *p(43, 50)), fill="white")
    d.ellipse((*p(57, 38), *p(67, 50)), fill="white")
    d.arc((*p(35, 42), *p(65, 68)), 20, 160, fill="white", width=14)


def cross(d):
    d.line((*p(24, 24), *p(76, 76)), fill=(235, 30, 30), width=60)
    d.line((*p(76, 24), *p(24, 76)), fill=(235, 30, 30), width=60)
    d.line((*p(24, 24), *p(76, 76)), fill=(255, 90, 90), width=18)
    d.line((*p(76, 24), *p(24, 76)), fill=(255, 90, 90), width=18)


def gear(d):
    c = p(50, 50)
    for a in range(0, 360, 45):
        x = c[0] + math.cos(math.radians(a)) * S * 0.30
        y = c[1] + math.sin(math.radians(a)) * S * 0.30
        d.line((*c, x, y), fill=(60, 230, 70), width=70)
    d.ellipse((*p(22, 22), *p(78, 78)), fill=(60, 230, 70))
    d.ellipse((*p(38, 38), *p(62, 62)), fill=BG)


def mic(d, col):
    d.rounded_rectangle((*p(38, 16), *p(62, 56)), radius=60, fill=col)
    d.arc((*p(26, 34), *p(74, 72)), 0, 180, fill=col, width=18)
    d.line((*p(50, 72), *p(50, 86)), fill=col, width=18)
    d.line((*p(36, 86), *p(64, 86)), fill=col, width=18)


def welcome(d):
    d.rounded_rectangle((*p(20, 20), *p(80, 80)), radius=30, fill=(40, 220, 130))
    d.polygon(pts([(34, 40), (52, 40), (52, 30), (72, 50), (52, 70), (52, 60), (34, 60)]), fill=BG)


def ticket(d):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    td = ImageDraw.Draw(im)
    td.rounded_rectangle((*p(15, 33), *p(85, 67)), radius=20, fill=(20, 170, 220))
    for i in range(6):
        td.rectangle((*p(58 + i * 0, 36 + i * 5), *p(61, 38 + i * 5)), fill=BG)
    return im.rotate(-35, resample=Image.BICUBIC)


def plus(d):
    d.rectangle((*p(42, 18), *p(58, 82)), fill=(30, 240, 40))
    d.rectangle((*p(18, 42), *p(82, 58)), fill=(30, 240, 40))


def polls(d):
    for x, h in ((22, 30), (42, 52), (62, 40)):
        d.rectangle((*p(x, 80 - h), *p(x + 16, 80)), fill=(250, 200, 20))
    d.line((*p(15, 82), *p(85, 82)), fill=(250, 200, 20), width=14)


def tools(d):
    d.line((*p(25, 75), *p(70, 28)), fill=(240, 120, 40), width=36)
    d.line((*p(75, 75), *p(30, 28)), fill=(220, 220, 225), width=26)
    d.ellipse((*p(58, 14), *p(84, 40)), fill=(240, 120, 40))
    d.ellipse((*p(66, 22), *p(76, 32)), fill=BG)


def music(d):
    c = (60, 130, 255)
    d.polygon(pts([(18, 40), (34, 40), (54, 22), (54, 78), (34, 60), (18, 60)]), fill=c)
    d.arc((*p(48, 34), *p(70, 66)), -50, 50, fill=c, width=14)
    d.arc((*p(46, 22), *p(82, 78)), -50, 50, fill=c, width=14)


def fun(d):
    d.rounded_rectangle((*p(12, 32), *p(88, 72)), radius=60, fill=(220, 60, 80))
    d.rectangle((*p(26, 44), *p(42, 52)), fill=BG)
    d.rectangle((*p(30, 40), *p(38, 56)), fill=BG)
    d.ellipse((*p(60, 42), *p(68, 50)), fill=BG)
    d.ellipse((*p(70, 50), *p(78, 58)), fill=BG)


def boost(d):
    d.polygon(pts([(50, 14), (80, 32), (80, 68), (50, 86), (20, 68), (20, 32)]), fill=(220, 90, 240))
    d.polygon(pts([(50, 30), (66, 40), (66, 60), (50, 70), (34, 60), (34, 40)]), fill=BG)


def giveaway(d):
    c = (250, 190, 20)
    d.rectangle((*p(24, 44), *p(76, 82)), fill=c)
    d.rectangle((*p(18, 32), *p(82, 48)), fill=c)
    d.rectangle((*p(45, 32), *p(55, 82)), fill=BG)
    d.ellipse((*p(28, 14), *p(50, 34)), fill=c)
    d.ellipse((*p(50, 14), *p(72, 34)), fill=c)


def home(d):
    c = (255, 150, 30)
    d.polygon(pts([(50, 14), (88, 50), (76, 50), (76, 84), (24, 84), (24, 50), (12, 50)]), fill=c)
    d.rectangle((*p(43, 58), *p(57, 84)), fill=BG)


def compass(d):
    d.ellipse((*p(12, 12), *p(88, 88)), fill=(255, 170, 40))
    d.ellipse((*p(22, 22), *p(78, 78)), fill=(245, 245, 250))
    d.polygon(pts([(50, 28), (58, 50), (42, 50)]), fill=(230, 50, 50))
    d.polygon(pts([(50, 72), (58, 50), (42, 50)]), fill=(70, 80, 110))


def browse(d):
    d.ellipse((*p(40, 36), *p(80, 76)), fill=(150, 90, 210))
    d.polygon(pts([(14, 20), (46, 44), (40, 56)]), fill=(120, 150, 255))
    d.polygon(pts([(24, 14), (52, 38), (46, 44)]), fill=(200, 220, 255))


def prefix(d):
    d.ellipse((*p(10, 10), *p(90, 90)), fill=(0, 0, 0))
    d.line((*p(46, 66), *p(56, 34)), fill="white", width=20)
    d.line((*p(32, 30), *p(24, 50), ), fill="white", width=16)
    d.line((*p(24, 50), *p(32, 70)), fill="white", width=16)
    d.line((*p(68, 30), *p(76, 50)), fill="white", width=16)
    d.line((*p(76, 50), *p(68, 70)), fill="white", width=16)


def help_(d):
    d.ellipse((*p(14, 14), *p(66, 66)), outline=(230, 40, 150), width=26)
    d.line((*p(58, 58), *p(84, 84)), fill=(230, 40, 150), width=30)


SIMPLE = {
    "antinuke": shield, "automod": automod, "moderation": cross, "general": gear,
    "welcome": welcome, "reactionroles": plus, "polls": polls, "staffapply": tools,
    "music": music, "fun": fun, "boost": boost, "giveaway": giveaway,
    "home": home, "compass": compass, "browse": browse, "prefix": prefix, "help": help_,
}

for name, fn in SIMPLE.items():
    im, d = canvas()
    fn(d)
    save(f"rz_{name}", im)

for name, col in (("utility", (80, 100, 240)), ("tempvc", (130, 90, 240))):
    im, d = canvas()
    mic(d, col)
    save(f"rz_{name}", im)

im, d = canvas()
t = ticket(d)
im.alpha_composite(t)
save("rz_ticket", im)

print(sorted(os.listdir(OUT)))
