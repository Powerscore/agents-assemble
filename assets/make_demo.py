"""Draw demo.gif: an illustration of the commander next to other sessions in Herdr.

All sessions and text are made up. Needs Pillow and Windows fonts.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG, BAR, LINE, FOCUS = "#1e1f24", "#18191d", "#4a4d57", "#6ea8fe"
TEXT, DIM, WHITE = "#c9ccd3", "#737782", "#f2f3f5"
ORANGE, GREEN, YELLOW, TEAL, PURPLE, RED = (
    "#d97757", "#7ccf8a", "#e5c07b", "#56b6c2", "#a78bfa", "#e06c75")
SPIN = "⠋⠙⠹⠸⠼⠴⠦⠧"


def font(name, size):
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


MONO, SMALL = font("CascadiaMono.ttf", 16), font("CascadiaMono.ttf", 14)
SYMBOL = font("seguisym.ttf", 16)
CAPTION, WHO = font("segoeui.ttf", 28), font("segoeuib.ttf", 15)
CHAR = MONO.getlength("m")


def write(d, x, y, text, color=TEXT, f=MONO):
    for c in text:
        symbol = c in "✔✓✻⎿●○" and f is MONO
        d.text((x, y + (-2 if symbol else 0)), c, font=SYMBOL if symbol else f, fill=color)
        x += f.getlength("m") if f is MONO else f.getlength(c)


def wrap(text, width):
    lines = [""]
    for word in text.split():
        if lines[-1] and len(lines[-1]) + len(word) + 1 > width:
            lines.append("")
        lines[-1] += (" " if lines[-1] else "") + word
    return lines


def pane(d, x0, x1, log, prompt, footer, focused, tick):
    """A Claude Code session. log is a list of (kind, text); the newest lines stay in view."""
    y0, y1 = 48, 590
    d.rectangle((x0, y0, x1, y1), outline=FOCUS if focused else LINE, width=2 if focused else 1)
    cols = int((x1 - x0 - 28) / CHAR)
    rows = []
    for kind, text in log:
        mark, color = {"you": ("❯ ", WHITE), "tool": ("● ", TEXT), "out": ("  ⎿ ", DIM),
                       "voice": ("● ", WHITE), "say": ("● ", TEXT), "work": (SPIN[tick % 8] + " ", ORANGE),
                       "done": ("✻ ", DIM)}[kind]
        if kind == "voice":
            text = "Claude (voice): " + text
        for i, line in enumerate(wrap(text, cols - len(mark))):
            rows.append((kind, (mark if i == 0 else " " * len(mark)) + line, color, i == 0))
        rows.append(None)
    y = y0 + 14
    for row in rows[-20:]:
        if row:
            kind, line, color, first = row
            if kind == "you":
                d.rectangle((x0 + 4, y - 2, x1 - 4, y + 21), fill="#2c2e36")
            write(d, x0 + 14, y, line, color)
            if first and kind in ("tool", "voice", "say"):
                write(d, x0 + 14, y, "●", {"tool": GREEN, "voice": PURPLE, "say": WHITE}[kind])
        y += 22
    for edge in (y1 - 70, y1 - 36):
        d.line((x0 + 10, edge, x1 - 10, edge), fill=LINE)
    write(d, x0 + 14, y1 - 63, "❯ " + prompt, WHITE)
    d.rectangle((x0 + 14 + CHAR * (len(prompt) + 2), y1 - 61,
                 x0 + 14 + CHAR * (len(prompt) + 3), y1 - 43), fill=DIM)
    write(d, x0 + 14, y1 - 28, footer[0], footer[1], MONO)


def frame(s, tick):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 36), fill=BAR)
    for i, color in enumerate((RED, YELLOW, GREEN)):
        d.ellipse((16 + i * 20, 12, 28 + i * 20, 24), fill=color)
    write(d, 90, 9, "herdr", WHITE)
    write(d, W - 250, 10, "illustration, made-up data", DIM, SMALL)

    # Sidebar: spaces on top, agents below.
    d.rectangle((0, 36, 210, 600), fill=BAR)
    marks = {"working": (SPIN[tick % 8], YELLOW), "done": ("●", TEAL), "idle": ("✓", GREEN)}
    spaces = [("commander", "~/commander", "working"), ("paper", "main", s["paper_state"]),
              ("website", "mobile-menu", "done"), ("game", "main", "idle")]
    for i, (name, branch, state) in enumerate(spaces):
        y = 50 + i * 52
        if name in ("commander", s["shown"]):
            d.rectangle((6, y - 6, 204, y + 40), fill="#2a2c34")
        write(d, 14, y, str(i + 1), DIM)
        write(d, 40, y, name, WHITE)
        write(d, 182, y, *marks[state])
        write(d, 40, y + 20, branch, PURPLE if name == s["shown"] else DIM, SMALL)
    d.line((8, 300, 202, 300), fill=LINE)
    write(d, 14, 312, "agents", DIM)
    for i, (name, _, state) in enumerate(spaces):
        y = 344 + i * 50
        write(d, 14, y, *marks[state])
        write(d, 40, y, name, TEXT)
        write(d, 40, y + 20, state, marks[state][1], SMALL)

    pane(d, 220, 745, s["left"], s["typing"],
         ("✔ Call · listening · ctrl+x h to hang up", GREEN), True, tick)
    pane(d, 755, 1270, s[s["shown"]], "", ("» " + s["shown"] + " · claude", DIM), False, tick)

    # What is said on the call goes on top, where the eye starts.
    screen = im.crop((0, 0, W, H - 120))
    im.paste(screen, (0, 120))
    d.rectangle((0, 0, W, 119), fill="#0b0c0f")
    who, said = s["caption"]
    color = PURPLE if who == "COMMANDER" else GREEN
    d.rectangle((0, 116, W, 119), fill=color)
    d.rounded_rectangle((24, 39, 176, 81), radius=21, fill=color)
    d.text((100, 60), who, font=WHO, fill="#0b0c0f", anchor="mm")
    for i, h in enumerate((10, 22, 34, 18, 28, 12)):
        h = h if (i + tick) % 3 else h // 2
        d.rounded_rectangle((196 + i * 10, 60 - h / 2, 201 + i * 10, 60 + h / 2), radius=2, fill=color)
    lines = wrap(said, 68)
    for i, line in enumerate(lines):
        d.text((276, 60 + (i - (len(lines) - 1) / 2) * 36), line, font=CAPTION, fill=WHITE, anchor="lm")
    return im


frames, times = [], []
s = {
    "shown": "website", "paper_state": "idle", "typing": "", "left": [], "caption": ("YOU", ""),
    "website": [("you", "The menu does not open on phones. Fix it."),
                ("tool", "Update(src/menu.js)"), ("out", "Added 6 lines, removed 2"),
                ("tool", "Bash(npm test)"), ("out", "18 passed"),
                ("say", "Fixed. The menu button now responds to touch, and all 18 tests pass."),
                ("done", "Worked for 2m 10s")],
    "paper": [("you", "Check the references."), ("tool", "Read(paper.tex)"),
              ("say", "All 31 references resolve."), ("done", "Worked for 48s")],
}


def hold(ms):
    for _ in range(max(1, ms // 200)):
        frames.append(frame(s, len(frames)))
        times.append(200)


def speak(who, text, ms=1200):
    words = text.split()
    for i in range(2, len(words) + 2, 2):
        said = " ".join(words[:i])
        s["caption"] = (who, said)
        if who == "YOU":
            s["typing"] = said[-44:]
        frames.append(frame(s, len(frames)))
        times.append(220)
    hold(ms)
    if who == "YOU":
        s["typing"] = ""
        s["left"].append(("you", text))


def log(kind, text, ms=600, where="left"):
    s[where].append((kind, text))
    hold(ms)


def answer(text, ms=1800):
    s["left"].append(("voice", text))
    speak("COMMANDER", text, ms)


speak("YOU", "What's open?", 400)
log("tool", "Bash(hc ls --json)", 800)
answer("Three sessions. The paper and the game are idle, and the website one is done.")
speak("YOU", "What did the website one do?", 400)
log("tool", "Bash(hc read t3)", 900)
answer("It fixed the menu on phones, and all 18 tests pass.")
speak("YOU", "Tell the paper one to shorten the abstract.", 400)
s["shown"] = "paper"
hold(800)
log("tool", 'Bash(hc send t2 "Shorten the abstract.")', 700)
s["paper_state"] = "working"
log("you", '<hc from="t1">Shorten the abstract.', 700, "paper")
log("tool", "Read(paper.tex)", 500, "paper")
s["paper"].append(("work", "Tightening…"))
answer("Sent. I'll tell you when it's done.", 1000)
s["paper"].pop()
log("tool", "Update(paper.tex)", 600, "paper")
log("say", "The abstract is now 152 words, down from 248.", 500, "paper")
log("done", "Worked for 41s", 200, "paper")
s["paper_state"] = "done"
hold(800)
answer("The paper one is done. The abstract went from 248 words to 152.", 3500)

palette = frames[-1].quantize(colors=128, method=Image.Quantize.MEDIANCUT)
frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
out = Path(__file__).with_name("demo.gif")
frames[0].save(out, save_all=True, append_images=frames[1:], duration=times, loop=0, optimize=True)
print(len(frames), "frames,", sum(times) / 1000, "s,", out.stat().st_size // 1024, "KB")
