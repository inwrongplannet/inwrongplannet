#!/usr/bin/env python3
"""Generate the animated terminal SVGs for README.md (GitHub strips CSS/JS; SVG SMIL survives inside <img>)."""
import textwrap
from html import escape

CW, FS, LH, PAD = 7.8, 13, 21, 22
G, GR, W, T, B, S, P, O, Y, R, C = ("#3fb950", "#8b949e", "#e6edf3", "#c9d1d9", "#79c0ff", "#a5d6ff",
                                   "#d2a8ff", "#f0883e", "#e3b341", "#ff7b72", "#56d4dd")
PROMPT = [("abhishek@inwrongplannet", G), (":~$ ", GR)]
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def esc(s): return escape(s, quote=True)


def txt(x, y, s, color, fs=FS, cw=CW, extra=""):
    return (f'<text x="{x:.1f}" y="{y}" fill="{color}" font-family="{FONT}" font-size="{fs}" xml:space="preserve" '
            f'textLength="{len(s)*cw:.1f}" lengthAdjust="spacingAndGlyphs" {extra}>{esc(s)}</text>')


def reveal(t, inner): return f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/>{inner}</g>'


def cursor_el(x, y, t):
    return reveal(t, f'<rect x="{x:.1f}" y="{y-FS+1}" width="{CW}" height="{FS+2}" fill="{W}">'
                     f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" dur="1.1s" repeatCount="indefinite"/></rect>')


def cmd(text, prompt=True): return ("cmd", text, prompt)
def out(*segs, gap=0.12): return ("out", list(segs), gap)
def blank(): return ("out", [], 0.1)
def bar(label, color, dur=1.4): return ("bar", label, color, dur)


def chrome(width, height, title):
    dots = "".join(f'<circle cx="{22+k*20}" cy="20" r="6" fill="{c}"/>' for k, c in enumerate(["#ff5f56", "#ffbd2e", "#27c93f"]))
    return (f'<rect x="0.5" y="0.5" width="{width-1}" height="{height-1}" rx="10" fill="#0d1117" stroke="#30363d"/>'
            f'<path d="M0.5 10.5a10 10 0 0 1 10-10h{width-21}a10 10 0 0 1 10 10V36H0.5z" fill="#161b22"/>'
            f'<line x1="0.5" y1="36.5" x2="{width-0.5}" y2="36.5" stroke="#30363d"/>{dots}'
            f'<text x="{width/2}" y="24" text-anchor="middle" fill="{GR}" font-family="{FONT}" font-size="12">{esc(title)}</text>')


def build(items, width, title, end_cursor=True, speed=0.04, start=0.5, min_lines=0, link=None):
    top = 44
    nlines = max(len(items) + (1 if end_cursor else 0), min_lines)
    height = top + nlines * LH + 18
    t, body = start, []
    for i, it in enumerate(items):
        y = top + (i + 1) * LH - 6
        kind = it[0]
        if kind == "cmd":
            x, grp = PAD, []
            if it[2]:
                for s, c in PROMPT:
                    grp.append(txt(x, y, s, c)); x += len(s) * CW
            n = len(it[1]); dur = max(n * speed, 0.2)
            vals = ";".join(f"{k*CW:.1f}" for k in range(n + 1))
            body.append(f'<defs><clipPath id="c{i}"><rect x="{x:.1f}" y="{y-FS-2}" width="0" height="{LH}"><animate attributeName="width" '
                        f'values="{vals}" calcMode="discrete" begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath></defs>')
            grp.append(f'<g clip-path="url(#c{i})">{txt(x, y, it[1], W)}</g>')
            body.append(reveal(t, "".join(grp)))
            t += dur + 0.35
        elif kind == "out":
            x, grp = PAD, []
            for s, c in it[1]:
                grp.append(txt(x, y, s, c)); x += len(s) * CW
            if grp: body.append(reveal(t, "".join(grp)))
            t += it[2]
        elif kind == "bar":
            _, label, color, dur = it
            lab = f"{label:<20}"
            x0 = PAD + len(lab) * CW
            body.append(reveal(t, txt(PAD, y, lab, T) + f'<rect x="{x0:.1f}" y="{y-10}" width="280" height="10" rx="2" fill="#21262d"/>'))
            body.append(f'<rect x="{x0:.1f}" y="{y-10}" width="0" height="10" rx="2" fill="{color}"><animate attributeName="width" from="0" to="280" '
                        f'begin="{t:.2f}s" dur="{dur}s" fill="freeze"/></rect>')
            body.append(reveal(t + dur, txt(x0 + 292, y, "done", G)))
            t += 0.45
    if end_cursor:
        y = top + (len(items) + 1) * LH - 6
        x = PAD
        parts = []
        for s, c in PROMPT:
            parts.append(txt(x, y, s, c)); x += len(s) * CW
        body.append(reveal(t, "".join(parts)) + cursor_el(x, y, t))
    inner = chrome(width, height, title) + "".join(body)
    if link:
        inner = f'<a href="{esc(link)}" target="_blank">{inner}</a>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(title)}">{inner}</svg>')


def save(name, svg): open(f"assets/{name}.svg", "w").write(svg)


# 1. hero: boot log, glitching name, typed tagline
def hero():
    width, height = 880, 250
    body, t = [], 0.4
    for i, s in enumerate(["mounting /home/abhishek", "loading retrieval-engine", "starting backend services"]):
        y = 30 + i * LH
        body.append(reveal(t, txt(PAD, y, "[", GR) + txt(PAD + CW, y, "  OK  ", G) + txt(PAD + 7 * CW, y, "]", GR) + txt(PAD + 9 * CW, y, s, T)))
        t += 0.35
    name, fs, cw = "ABHISHEK MURALIDHARAN", 44, 26.4
    ny = 125
    layers = (txt(PAD, ny, name, "#ff2d6f", fs, cw, 'font-weight="bold"') + txt(PAD, ny, name, "#00e5ff", fs, cw, 'font-weight="bold"'))
    glitch = lambda d: (f'<animate attributeName="x" values="{PAD};{PAD+d};{PAD-d};{PAD};{PAD}" keyTimes="0;0.02;0.04;0.06;1" '
                        f'dur="4s" begin="{t+0.5:.2f}s" repeatCount="indefinite"/>')
    pink = txt(PAD, ny, name, "#ff2d6f", fs, cw, 'font-weight="bold"').replace("</text>", glitch(5) + "</text>")
    cyan = txt(PAD, ny, name, "#00e5ff", fs, cw, 'font-weight="bold"').replace("</text>", glitch(-5) + "</text>")
    main = txt(PAD, ny, name, W, fs, cw, 'font-weight="bold"')
    body.append(reveal(t, pink + cyan + main))
    t += 0.5
    tag = "Backend Engineer  |  AI Systems  |  Retrieval Engineering"
    n, dur = len(tag), len(tag) * 0.035
    vals = ";".join(f"{k*CW*1.15:.1f}" for k in range(n + 1))
    body.append(f'<defs><clipPath id="tg"><rect x="{PAD}" y="150" width="0" height="26"><animate attributeName="width" values="{vals}" '
                f'calcMode="discrete" begin="{t:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath></defs>')
    body.append(reveal(t, f'<g clip-path="url(#tg)">{txt(PAD, 168, tag, G, 15, CW*1.15)}</g>'))
    t += dur + 0.3
    body.append(reveal(t, txt(PAD, 215, "systems > models. always.", GR)))
    body.append(cursor_el(PAD + 26 * CW + 4, 215, t + 0.2))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" '
            f'aria-label="Abhishek Muralidharan, backend engineer, AI systems, retrieval engineering"><rect width="{width}" height="{height}" rx="10" fill="#0d1117" stroke="#30363d"/>'
            + "".join(body) + "</svg>")


save("01-hero", hero())

# 2. neofetch
art = ["  ┌────────────┐  ", "  │ >_         │  ", "  │            │  ", "  │  ▓▓▓▓▓▓▓▓  │  ", "  │  ▒▒▒▒▒▒▒▒  │  ", "  └──────┬─────┘  ", "     ───────────  "]
info = [
    [("abhishek", G), ("@", GR), ("inwrongplannet", G)],
    [("──────────────────────────────────────────", GR)],
    [("Role       ", B), ("Backend engineer, AI systems", T)],
    [("Focus      ", B), ("RAG, agents, production infra", T)],
    [("Education  ", B), ("B.E. CSE, Acharya Institute of Tech", T)],
    [("Class of   ", B), ("2027  ·  CGPA 8.4/10", T)],
    [("Now        ", B), ("neuromorphic computing, agent arch", T)],
    [("Motto      ", B), ("systems > models. always.", Y)],
]
nf = [cmd("neofetch")]
for i in range(max(len(art), len(info))):
    a = art[i] if i < len(art) else " " * 18
    nf.append(out((a, C), *(info[i] if i < len(info) else []), gap=0.18))
save("02-neofetch", build(nf, 880, "abhishek@inwrongplannet: ~", True))

# 3. stack install with progress bars
stack = [
    cmd("pip install --upgrade stack"),
    out(("Resolving dependencies...", GR), gap=0.4),
    bar("languages", G, 1.2),
    out(("  Python · C++ · C · Java", S), gap=0.3),
    bar("backend & systems", B, 1.6),
    out(("  FastAPI · Flask · Docker · Neo4j · MariaDB · MongoDB · MySQL · Azure · Linux · Git", S), gap=0.3),
    bar("ai & ml", P, 1.4),
    out(("  RAG · CAG · LangChain · LangGraph · XGBoost · Groq · Gemini", S), gap=0.3),
    out(("Successfully installed 3 groups, 21 packages", G)),
]
save("03-stack", build(stack, 880, "abhishek@inwrongplannet: ~/stack", True))

# 4. highlights as git log
log = [
    cmd("git log --oneline --decorate"),
    out(("a3f9c21 ", Y), ("(", Y), ("HEAD -> main", B), (") ", Y), ("4x hackathon wins", W), gap=0.3),
    out(("7be41d0 ", Y), ("2x ideathon wins", W), gap=0.3),
    out(("5c08e93 ", Y), ("6+ technical competitions", W), gap=0.3),
    out(("e19ab62 ", Y), ("Event Head, Tech Habba '25: 2000+ participants, 150+ volunteers", W), gap=0.3),
    out(("2d7f5a8 ", Y), ("Founding member & executive lead, The Big O Tech Club", W), gap=0.3),
]
save("04-highlights", build(log, 880, "abhishek@inwrongplannet: ~/achievements", True))

# 5. repo cards (static GitHub-style cards with a tech stack row)
cards = [
    ("link-forge", "URL shortener API with analytics and rate limits. Load-tested until it broke, then fixed: 50 to 1,646 redirects/sec.",
     ["FastAPI", "Redis", "PostgreSQL", "Docker"]),
    ("Srujana_hackathon2026_Vouch", "Vouch: explainable, community-powered credit scoring for thin-file borrowers, with stress testing.",
     ["FastAPI", "React", "OR-Tools"]),
    ("RAG-implementation", "Self-hosted RAG framework: SSE streaming, pluggable FAISS + Gemini connectors, async ingestion, OpenTelemetry.",
     ["FastAPI", "FAISS", "Gemini", "Redis", "Docker"]),
    ("causal_rs", "Research pipeline combining causal models and PPO to recommend news that is both relevant and diverse.",
     ["PyTorch", "DoWhy", "SB3"]),
]
for i, (n, d, tags) in enumerate(cards):
    w, h = 430, 168
    el = [f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="8" fill="#161b22" stroke="#30363d"/>',
          f'<path d="M18 18.5v13a1.5 1.5 0 0 0 1.5 1.5H31v-3H20v-1.5h11V17H19.5A1.5 1.5 0 0 0 18 18.5z" fill="none" stroke="{GR}" stroke-width="1.3"/>',
          txt(40, 31, "inwrongplannet / " + n, "#58a6ff", 14, 8.4, 'font-weight="bold"') if len(n) < 24 else txt(40, 31, "inwrongplannet / " + n, "#58a6ff", 12, 7.2, 'font-weight="bold"')]
    for k, ln in enumerate(textwrap.wrap(d, 56)[:3]):
        el.append(txt(18, 58 + k * 18, ln, GR, 12, 7.0))
    x, y = 18, 118
    for tg in tags:
        cw_ = len(tg) * 7.0 + 16
        el.append(f'<rect x="{x}" y="{y}" width="{cw_:.1f}" height="22" rx="11" fill="#1f6feb" fill-opacity="0.15" stroke="#1f6feb" stroke-opacity="0.5"/>')
        el.append(txt(x + 8, y + 15, tg, B, 11, 7.0))
        x += cw_ + 6
    el.append(f'<circle cx="24" cy="{h-18}" r="5" fill="#3572a5"/>' + txt(36, h - 14, "Python", GR, 12, 7.2))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(n)}">'
           f'<g opacity="0"><set attributeName="opacity" to="1" begin="{0.2+i*0.25:.2f}s" fill="freeze"/>{"".join(el)}</g></svg>')
    save(f"05-card-{i+1}", svg)

# 6. footer: ping + status
foot = [
    cmd("ping -c 3 abhishek"),
    out(("64 bytes from abhishek: icmp_seq=1 ttl=64 time=0.4 ms", T), gap=0.5),
    out(("64 bytes from abhishek: icmp_seq=2 ttl=64 time=0.3 ms", T), gap=0.5),
    out(("64 bytes from abhishek: icmp_seq=3 ttl=64 time=0.3 ms", T), gap=0.3),
    out(("--- abhishek is up: 3 packets received, 0% loss ---", G)),
    cmd("cat now.log"),
    out(("Building AI systems that bridge retrieval, agents, and production infrastructure.", T), gap=0.3),
    out(("Exploring neuromorphic computing and next-gen agent architectures.", T)),
    cmd("./contact.sh --help"),
    out(("links below", GR)),
]
save("06-footer", build(foot, 880, "abhishek@inwrongplannet: ~", True))
