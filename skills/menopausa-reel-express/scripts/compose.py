"""Stage 2: beats.json + data.json -> hf/index.html (from engine.html), sfx_cues.json, splits.json, B-roll and base assets.

beats.json is the only per-video file. Times are numbers (output seconds) or strings:
  "memória@7.4"   start of the spoken word nearest 7.4 s (output time; see words_out.txt)
  "corre@58.1+0.05" / "cut:2" / "cut:14-0.07" / "end" (last frame)
Panel types: title, chart, stack, typing, fridge, counter, toasts, fly. Lower zone: live, cta, end. See SKILL.md.

Captions (L1), face-safe placement and SFX are derived automatically; the build aborts on any text/face overlap.
Run from edit/:  python compose.py
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

from PIL import ImageFont

EDIT = Path.cwd()
SKILL = Path(__file__).resolve().parent.parent
D = json.load(open(EDIT / "data.json", encoding="utf-8"))
B = json.load(open(EDIT / "beats.json", encoding="utf-8"))
TAIL = 0.0  # no frozen tail: videos arrive with the exact length (FB-20261210-01)
WORDS, FACE, C, TOTAL = D["words"], D["face"], D["cuts_out"], D["total"] + TAIL


def deglitch(fs):
    """Haar sometimes locks onto a hand for one sample (IMG_4465 29.8 s: face 'jumps' 280 px down and back). A sample whose top
    AND bottom both sit >150 px from the median of its 12 neighbours is replaced by that median; real moves span several samples.
    12, not 6: in 24.11 Reels 1 a light flash put the 'face' on the chest for 4 samples in a row, which outvoted 6 neighbours."""
    out = []
    for i, f in enumerate(fs):
        nb = fs[max(0, i - 6):i] + fs[i + 1:i + 7]
        med = [sorted(n[k] for n in nb)[len(nb) // 2] for k in range(1, 5)] if nb else f[1:]
        out.append([f[0]] + (med if abs(f[2] - med[1]) > 150 and abs(f[4] - med[3]) > 150 else f[1:]))
    return out


FACE = deglitch(FACE)
FONT = {"L1": SKILL / "fonts/Poppins-SemiBold.ttf", "E": SKILL / "fonts/Montserrat-ExtraBold.ttf"}
TEXT_W, UI_BOTTOM, FACE_MARGIN, L1, EMPH = 900, 1248, 36, 84, 128
SAFE_L, SAFE_R, ICON_X, ICON_Y = 65, 1015, 853, 1152  # IG safe zone (2026-11-11 image): sides 6%, icon column = right 21% below 40% from the bottom
UI_TOP = 269  # Instagram Reels safe zone (FB-20261110-01): top ~250 px = app header, bottom ~400 px = name/description/audio
SAFE = bool(B.get("safe_zone"))  # FB-20261111-02: the IG safe-zone layout was dropped ("não é para usar mais") -> opt-in only
if not SAFE:
    TEXT_W, UI_BOTTOM, UI_TOP = 960, 1820, 150
    SAFE_L, SAFE_R, ICON_X, ICON_Y = 0, 1080, 1080, 1920
BROLL_DIR = Path.home() / "Downloads/Brolls - Menopausa"
GENERIC_EMPHASIS = [  # spoken tokens -> on-screen; per-video additions come from beats.json "emphasis"
    "agora mesmo", "agora", "hoje", "amanhã", "obrigatória", "menopausa", "não vai parar", "na ponta da língua",
]


def norm(s):
    return re.sub(r"[^\wà-úÀ-Ú%-]", "", s.lower())


# ---------------- time specs ----------------
SPEC = re.compile(r"^(?:cut:(\d+)|(end)|(.+?)@([\d.]+))([+-][\d.]+)?$")


def at(word, near):
    c = [w for w in WORDS if norm(w["text"]) == norm(word)]
    if not c:
        raise SystemExit(f"word not in transcript: {word!r}")
    return min(c, key=lambda w: abs(w["start"] - near))["start"]


def resolve(x):
    if isinstance(x, dict):
        return {k: resolve(v) for k, v in x.items()}
    if isinstance(x, list):
        return [resolve(v) for v in x]
    if isinstance(x, str):
        m = SPEC.match(x)
        if m:
            cut, end, word, near, off = m.groups()
            t = C[int(cut)] if cut else TOTAL if end else at(word, float(near))
            return round(t + float(off or 0), 3)
    return x


B = resolve(B)
RAW_FACE = [list(f) for f in FACE]  # the inset card shows the untouched frame
CAP_TOP = B.get("cap_top")  # fixed caption band (FB-20261111: captions must not jump around)
REFRAME = []  # (t, shift px): camera glides up so the chin never reaches the fixed caption band
if CAP_TOP:
    lim = CAP_TOP - 14
    need = [(f[0], max(0, f[4] - lim)) for f in FACE]
    keys = []
    for k in range(int(D["total"] / 0.5) + 2):  # every 0.5 s, the worst need within +-0.8 s: smooth and conservative
        t = k * 0.5
        keys.append((t, min(320, max([n for s, n in need if abs(s - t) <= 0.8] or [0]))))
    REFRAME = keys
    def shift_at(t):
        for (t0, d0), (t1, d1) in zip(REFRAME, REFRAME[1:]):
            if t0 <= t <= t1:
                return max(d0, d1)  # conservative between keys
        return REFRAME[-1][1]
    FACE = [[f[0], f[1], f[2] - shift_at(f[0]), f[3], f[4] - shift_at(f[0])] for f in FACE]
PULL = B.get("pullback")  # close selfie: whole camera scaled toward the top (blurred fill on the sides) so the chin clears the IG safe zone
if PULL:
    FACE = [[f[0], 540 + (f[1] - 540) * PULL, f[2] * PULL, 540 + (f[3] - 540) * PULL, f[4] * PULL] for f in FACE]
SPLITS = sorted([(p["id"], p["from"], p["to"], p) for p in B.get("splits", [])], key=lambda s: s[1])
for _i in range(len(SPLITS) - 1):  # B-roll trocando direto: emenda exata, senão sobra 1 quadro da Gio em tela cheia entre os dois (FB-20261203-03)
    if abs(SPLITS[_i + 1][1] - SPLITS[_i][2]) < 0.15:
        SPLITS[_i] = (SPLITS[_i][0], SPLITS[_i][1], SPLITS[_i + 1][1], SPLITS[_i][3])


def group(i):
    a = b = i
    while a > 0 and abs(SPLITS[a - 1][2] - SPLITS[a][1]) < 1e-6:
        a -= 1
    while b + 1 < len(SPLITS) and abs(SPLITS[b][2] - SPLITS[b + 1][1]) < 1e-6:
        b += 1
    return SPLITS[a][1], SPLITS[b][2]


def crop_y(a, b):
    y0 = sorted(f[2] for f in FACE if a <= f[0] <= b)
    if not y0:  # plano aberto: rosto não detectado na janela, usa a amostra mais próxima
        y0 = [min(FACE, key=lambda f: min(abs(f[0] - a), abs(f[0] - b)))[2]]
    return max(0, min(960, y0[len(y0) // 2] - 40))


GROUPS = sorted({group(i) for i in range(len(SPLITS))})
GROUP_CY = {g: crop_y(*g) for g in GROUPS}


INSET_CARD, INSET_S = (209, 275, 709, 735), 0.463  # FB-20261111: card bigger; column centred at x=459, clear of the IG icons
INSET_CX = 459  # close selfie: presenter shrinks into this card, content goes below it
INSETS = []  # (a, b, video_top) windows
if not SAFE:  # FB-20261111-03: lots on screen -> she jumps into a big card on top (still showing the action), content + caption below
    INSET_CARD, INSET_S, INSET_CX = (100, 130, 980, 930), 0.815, 540
UNFIT = []   # caption windows with no safe room under the chin -> become insets


def in_inset(t):
    return next((w for w in INSETS if w[0] <= t < w[1]), None)


def inset_top(a, b, focus=None):
    cy = [focus] if focus else (sorted((f[2] + f[4]) / 2 for f in RAW_FACE if a <= f[0] <= b) or [900])  # focus: source y to centre (face + hands)
    top = (INSET_CARD[1] + INSET_CARD[3]) / 2 - cy[len(cy) // 2] * INSET_S  # face centre lands on the card centre
    return round(min(INSET_CARD[1], max(INSET_CARD[3] - 1920 * INSET_S, top)))


def add_inset(a, b, focus=None):
    a, b = resolve(a), resolve(b)
    for i, (x, y, _) in enumerate(INSETS):
        if a < y + 0.8 and x < b + 0.8:  # merge near windows: no flicker between layouts
            a, b = min(a, x), max(b, y); INSETS.pop(i); return add_inset(a, b, focus)
    INSETS.append((round(a, 3), round(b, 3), inset_top(a, b, focus))); INSETS.sort()


def in_split(t):
    return next((s for s in SPLITS if s[1] <= t < s[2]), None)


def face_bottom(a, b):
    ys = [f[4] for f in FACE if a - 0.1 <= f[0] <= b + 0.1]
    return max(ys) if ys else 1405


# ---------------- panels: HTML + auto SFX ----------------
def bg(p, default="plum"):
    if p.get("full"):
        return ""  # tela cheia: sem sombra roxa no topo
    if p.get("broll"):
        return '<div class="%s"></div>' % ("shade-left" if p.get("shade") == "left" else "shade")
    return f'<div class="{p.get("bg", default)}bg"></div>'.replace("plumbg", "plum")


def stack_html(c, top0=150, gap=150):
    h = "".join(f'<div class="stack item o0" style="top:{top0 + i * gap}px"><span class="box">{it["text"]}</span></div>'
                for i, it in enumerate(c.get("items", [])))
    if c.get("stamp"):
        h += (f'<div class="stack stamp o0" data-rot="-6" style="top:{top0 + len(c.get("items", [])) * gap + 30}px">'
              f'<span class="box">{c["stamp"]["text"]}</span></div>')
    return h


def panel(p, sfx, big):
    t, c, a = p["type"], p, p["from"]
    if c.get("whoosh"):
        sfx.append(("whoosh", a + 0.15, -10))
    if t == "title":
        big += [c["title"]] + [b["label"] for b in c.get("badges", [])]
        n = len(c.get("badges", []))
        badges = "".join(f'<div class="badge o0" style="left:{round(1080 * (i + 1) / (n + 1) - 150)}px"><div class="ic">{b["icon"]}</div>'
                         f'<div class="lb">{b["label"]}</div></div>' for i, b in enumerate(c.get("badges", [])))
        for b in c.get("badges", []):
            sfx.append(("heartbeat", b["at"] + 0.1, -6) if b.get("pulse") else ("pop", b["at"] + 0.05, -9))
        letters = "".join(f"<span>{'&nbsp;' if ch == ' ' else ch}</span>" for ch in c["title"])
        sub = f'<div class="t-sub center o0">{c["sub"]["text"]}</div>' if c.get("sub") else ""
        return bg(c) + f'<div class="t-title center">{letters}</div>' + sub + badges
    if t == "chart":
        big += [c["marker"]["text"], c["end"]["text"].replace(" ↓", "")]
        then = c.get("then") or {}
        big += [i["text"] for i in then.get("items", [])] + ([then["stamp"]["text"]] if then.get("stamp") else [])
        if then.get("stamp"):
            sfx.append(("stamp", then["stamp"]["at"] + 0.12, -6))
        return bg(c) + (
            f'<div class="c-graph"><div class="c-label o0">{c["label"]}</div><svg class="c-svg" viewBox="0 0 1080 960">'
            '<line x1="90" y1="640" x2="990" y2="640" stroke="rgba(255,255,255,.35)" stroke-width="4" />'
            '<line class="c-mline" x1="470" y1="200" x2="470" y2="640" stroke="#CFB5E2" stroke-width="5" stroke-dasharray="14 12" opacity="0" />'
            '<path class="c-pre" d="M90,300 C220,280 360,282 470,290" fill="none" stroke="#fff" stroke-width="12" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" />'
            '<path class="c-post" d="M470,290 C610,300 760,520 990,600" fill="none" stroke="#FF5A52" stroke-width="12" stroke-linecap="round" pathLength="1" stroke-dasharray="1 1.2" stroke-dashoffset="1.1" />'
            '<circle class="c-dot" cx="990" cy="600" r="20" fill="#FF5A52" opacity="0" /></svg>'
            f'<div class="c-marker o0"><span class="box">{c["marker"]["text"]}</span></div><div class="c-end o0">{c["end"]["text"]}</div></div>'
            + stack_html(then))
    if t == "stack":
        big += [i["text"] for i in c.get("items", [])] + ([c["stamp"]["text"]] if c.get("stamp") else [])
        if c.get("stamp"):
            sfx.append(("stamp", c["stamp"]["at"] + 0.12, -6))
        return bg(c) + stack_html(c)
    if t == "typing":
        sfx += [("typing", c["at"] - 0.1, -12), ("pop", c["slot"] + 0.05, -10)]
        word = f'<div class="ty-word o0">{c["word"]["text"]}</div>' if c.get("word") else ""
        return (bg(c, "lilac") + '<div class="ty-bubble o0"><span class="ty-text"></span><span class="ty-cursor"></span></div>'
                '<div class="ty-slot o0"><div class="ty-q">?</div></div>' + word)
    if t == "fridge":
        sfx += [("fridge", c["open"], -9), ("pop", c["q"] + 0.05, -8)]
        return (bg(c) + '<div class="fr-glow o0"></div><div class="fr-body o0"><div class="fr-in">'
                + "".join(f'<div class="shelf" style="top:{y}px"></div>' for y in (170, 330, 480))
                + '</div><div class="fr-door"><div class="seam"></div><div class="h1"></div><div class="h2"></div></div></div>'
                  '<div class="fr-dots o0">...</div><div class="fr-q o0">?</div>')
    if t == "counter":
        sfx.append(("ticks", c["at"] + 0.3, -9))
        items = "".join(f'<div class="forget o0" style="top:{400 + i * 130}px">{it["icon"]}&nbsp; {it["text"]}</div>'
                        for i, it in enumerate(c.get("items", [])))
        return bg(c) + f'<div class="k-pre center o0">{c.get("pre", "")}</div><div class="k-num center o0">{c["count_from"]}</div>' + items
    if t == "toasts":
        sfx += [("ding", x, g) for x, g in zip(c["times"][::2][:2], (-4, -6))]
        head = f'<div class="ts-head center o0"><span class="dot"></span>{c["head"]}</div>' if c.get("head") else ""
        return bg(c) + head
    if t == "fly":
        if c.get("stamp"):
            big.append(c["stamp"]["text"]); sfx.append(("stamp", c["stamp"]["at"] + 0.08, -7))
        if c.get("whoosh_at"):
            sfx.append(("whoosh", c["whoosh_at"], -10))
        stamp = f'<div class="bigbox center o0"><span class="box">{c["stamp"]["text"]}</span></div>' if c.get("stamp") else ""
        return bg(c) + stamp
    if t == "broll":  # plain B-roll in the top half (Grupos 2, 12.11): "senti falta de brolls, metade metade da tela"
        return bg(c)
    raise SystemExit(f"unknown panel type {t}")


# panel fields read by engine.html use these names (not "from"/"to", which are the window)
def panel_cfg(p):
    c = dict(p)
    if p["type"] == "counter":
        c["from"], c["to"] = p["count_from"], p["count_to"]
    return c


def lower(sfx):
    L, html, nocap, boxes = B.get("lower", {}), "", [], []
    if L.get("live"):
        c = L["live"]; a, b = c["at"] - 0.05, c["until"]
        html += (f'<section id="live" class="clip lower" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="3">'
                 f'<div class="pill center o0" style="top:192px"><span class="box"><span class="dot"></span>{c.get("text", "AO VIVO")}</span></div>'
                 f'<div class="pill alt center o0" style="top:192px"><span class="box">{c.get("switch_text", "LIVE ENCERRADA ✓")}</span></div></section>\n')
        boxes.append((a, b, 330, 1590, 750, 1680, "live pill"))
    if L.get("cta"):
        c = L["cta"]; a, b = c["from"], c["to"]
        html += (f'<section id="cta" class="clip lower" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="3">'
                 + (f'<div class="cta-corre center o0" style="top:70px"><span class="box">{c.get("corre_text", "CORRE!")}</span></div>' if c.get("corre") else "")
                 + f'<div class="cta-btn center o0" style="top:70px"><span class="box">{c["button"]["text"]}</span></div>'
                   '<div class="cta-arrow center o0" style="top:200px">▼</div>'
                 + (f'<div class="cta-tag center o0" style="top:205px"><span class="box">{c["tag"]["text"]}</span></div>' if c.get("tag") else "")
                 + '</section>\n')
        nocap.append((a - 0.07, b)); boxes.append((a, b, 120, 1290, 960, 1520, "cta"))
        if c.get("corre"):
            sfx += [("riser", c["corre"], -10), ("stamp", c["corre"] + 0.05, -7)]
    if L.get("end"):
        c = L["end"]; a = c["at"] - 0.2
        html += (f'<section id="endcta" class="clip lower" data-start="{a:.3f}" data-duration="{TOTAL - a:.3f}" data-track-index="3">'
                 f'<div class="cta-btn center o0" style="top:80px"><span class="box">{c["text"]}</span></div>'
                 '<div class="cta-arrow center o0" style="top:205px">▼</div></section>\n')
        nocap.append((a - 0.05, TOTAL)); boxes.append((a, TOTAL, 150, 1470, 930, 1660, "end cta"))
        sfx.append(("pop", c["at"] - 0.15, -8))
    return html, nocap, boxes


# ---------------- floats: presenter stays full frame, elements float under the chin ----------------
# (look of the refs DeA2TqVtXDs / DZ6uW5fBWkw: face lens, two-tone big word, floating cards, top checklist)
ZONE_BOTTOM = 1260 if SAFE else 1440  # floats live between the chin and the caption band
LOWCAP_TOP = 1420 if SAFE else 1580   # a float that needs more room grows down to here and the caption shrinks into the band below it
BIGCAP = []         # (a, b) windows where a list fills the chest: the caption sits under it, at BIGCAP_TOP
BIGCAP_TOP = 1700
LOWCAP = []         # (a, b) windows where captions sit at LOWCAP_TOP, max 72 px
FLOAT_VIDS = []     # (id, src, start, dur, w, h) cut by assets()
FG_CUTS = []        # (id, start, dur, downsample): presenter cut-outs for depth / frame floats, made by assets()
LENS_AT = {"eye": (0.30, 0.40), "forehead": (0.50, 0.20), "mouth": (0.50, 0.80)}  # point inside the Haar face box


def zone(a, b):
    top = face_bottom(a, b) + 34
    return top, ZONE_BOTTOM - top


def face_at(a, b):
    fs = [f for f in FACE if a <= f[0] <= b] or FACE
    x0, y0, x1, y1 = (sorted(f[k] for f in fs)[len(fs) // 2] for k in (1, 2, 3, 4))
    w, h = (x1 - x0) / 1.1, (y1 - y0) / 1.23  # undo the margin face_track adds around the Haar box
    return x0 + 0.05 * w, y0 + 0.15 * h, w, h


YUNET = SKILL / "models/face_detection_yunet_2023mar.onnx"  # OpenCV zoo, 5 points: eyes, nose, mouth corners


def feature_track(a, b, feature):
    """Per-frame circle (t, cx, cy) + diameter so the photo's feature sits on the presenter's own one (ref DZ6uW5fBWkw).
    d = eye distance. The photo offsets assume the supplied close-ups: eye centred, brows at 75% height, lips at (42%, 48%)."""
    import cv2
    det = cv2.FaceDetectorYN.create(str(YUNET), "", (540, 960))
    cap, pts, i = cv2.VideoCapture(str(EDIT / "base.mp4")), [], 0
    while i / 30 < b - 1e-6:
        ok, fr = cap.read()
        if not ok:
            break
        if i / 30 >= a - 1e-6:
            _, fs = det.detect(cv2.resize(fr, (540, 960)))
            if fs is not None and len(fs):
                r = max(fs, key=lambda f: f[2] * f[3])[4:14] * 2
                (ex, ey), (fx, fy), (mlx, mly), (mrx, mry) = r[0:2], r[2:4], r[6:8], r[8:10]
                d = ((fx - ex) ** 2 + (fy - ey) ** 2) ** 0.5
                if feature == "eye":
                    p = (ex, ey, 1.9 * d)
                elif feature == "forehead":
                    D = 1.8 * d; p = ((ex + fx) / 2, (ey + fy) / 2 - 0.35 * d - 0.25 * D, D)  # photo brows on her brows (measured 0.35 d above the eyes)
                else:
                    D = 2.0 * ((mrx - mlx) ** 2 + (mry - mly) ** 2) ** 0.5; p = ((mlx + mrx) / 2 + 0.075 * D, (mly + mry) / 2 + 0.02 * D, D)
                pts.append((i / 30, *p))
        i += 1
    cap.release()
    if not pts:
        raise SystemExit(f"no face landmarks for lens {feature} {a}-{b}")
    D = sorted(p[3] for p in pts)[len(pts) // 2]
    sm = [(t, sum(q[1] for q in pts[max(0, k - 2):k + 3]) / len(pts[max(0, k - 2):k + 3]),  # 5-frame average: sticks, no jitter
           sum(q[2] for q in pts[max(0, k - 2):k + 3]) / len(pts[max(0, k - 2):k + 3])) for k, (t, *_) in enumerate(pts)]
    return [[round(t, 3), round(float(x), 1), round(float(y), 1)] for t, x, y in sm], round(float(D))


def fit_w(txt, style, size, width):
    while size > 28 and tw(txt, style, size) > width:
        size -= 2
    return size


def vid(fid, p, a, b, w, h, x, y, track):
    src = BROLL_DIR / p["broll"] if not Path(p["broll"]).is_absolute() else Path(p["broll"])
    FLOAT_VIDS.append((fid, src, p.get("broll_in", 0), b - a, w - 16, h - 16))
    return (f'  <video id="{fid}" class="clip fcard" src="assets/{fid}.mp4" muted playsinline data-start="{a:.3f}" data-duration="{b - a:.3f}" '
            f'data-track-index="{track}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></video>\n')


def need(f):
    """Height (px) a float needs between the chin and the caption band; 0 = never takes the band."""
    t = f["type"]
    if t == "word":
        return (fit_w(f["word"], "E", f.get("size", 150), 980) * 1.08 + 20
                + sum(fit_w(f[k]["text"], "E", 60, 980) * 1.2 for k in ("pre", "sub") if f.get(k)))
    if t == "boxes":
        return sum(fit_w(it["text"], "E", it.get("size", 80), 900) * 1.25 + 48 for it in f["items"]) - 18
    return {"card": 260, "study": 330, "bf": 220, "trio": 270}.get(t, 0)  # bf/card heights shrink to the room they get


def shrink(f, k):
    """Same float with its text k times smaller (k >= 0.75), so it fits above a caption instead of hiding it (IMG_4465)."""
    f = json.loads(json.dumps(f))
    if f["type"] == "boxes":
        for it in f["items"]:
            it["size"] = int(it.get("size", 80) * k)
    elif f["type"] == "word":
        f["size"] = int(fit_w(f["word"], "E", f.get("size", 150), 980) * k)
    return f


def bonus_html(f, st, its):
    lab = f.get("label", {"gift": "PRESENTE", "coupon": "BÔNUS"}.get(st, ""))
    if st == "grid":  # ingredient chips in 2 columns under a title, each pops in when it goes in (11.11 Reels 3)
        cells = "".join(f'<div class="bn-it{" wide" if i.get("wide") else ""}"><b>{i.get("n", k + 1)}</b><span>{i["text"]}</span></div>' for k, i in enumerate(its))
        return f'<div class="gh">{f.get("title", "")}</div><div class="gg">{cells}</div>'
    if st == "checklist":
        return "".join(f'<div class="bn-it"><i>✓</i><span>{i["text"]}</span></div>' for i in its)
    if st == "price":
        return "".join(f'<div class="bn-it"><b>{i["text"]}</b><s>de {i.get("price", "")}<em></em></s><u>{i.get("tag", "GRÁTIS")}</u></div>' for i in its)
    if st == "notify":
        return "".join(f'<div class="bn-it"><div class="ic">{i.get("icon", "🎁")}</div><div class="tx"><b>{i.get("title", f.get("title", "Bônus desbloqueado"))}</b>{i["text"]}</div><div class="tm">agora</div></div>' for i in its)
    if st == "gift":
        return "".join(f'<div class="bn-it"><i>🎀</i><small>{i.get("label") or f"{lab} {n + 1}"}</small>{i["text"]}</div>' for n, i in enumerate(its))
    if st == "coupon":
        return "".join(f'<div class="bn-it"><div class="cs">{lab}<b>#{i.get("num", n + 1)}</b></div><div class="bd"><small>{i.get("sub", "")}</small>{i["text"]}</div></div>' for n, i in enumerate(its))
    if st == "receipt":
        lines = "".join(f'<div class="l"><span>{i["text"]}</span><s>{i.get("price", "")}</s></div>' for i in its)
        return (f'<div class="rc"><h4>{f.get("title", "SEU PEDIDO • BLACK")}</h4>{lines}'
                f'<div class="tt"><span>{f.get("total_label", "VOCÊ PAGA")}</span><span>{f.get("total", "R$ 0,00")}</span></div></div>')
    if st == "fan":
        return "".join(f'<div class="bn-it"><div class="e">{i.get("icon", "✨")}</div>{i["text"]}</div>' for i in its)
    raise SystemExit(f"unknown bonus style {st}")


def walk_at(x):
    """Every ("at"/"title_at", time) pair inside a float spec."""
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ("at", "title_at"):
                yield k, v
            else:
                yield from walk_at(v)
    elif isinstance(x, list):
        for v in x:
            yield from walk_at(v)


def floats(sfx):
    html, nocap, boxes, cfg = "", [], [], []
    for f in B.get("floats", []):
        fid, t, a, b = f["id"], f["type"], f["from"], f["to"]
        if not B.get("cap_with_cards") and t not in ("spot", "comment", "score"):  # card enters when its first item is spoken, so the caption runs until then
            ats = [v for k, v in walk_at(f) if isinstance(v, (int, float))]
            if ats and min(ats) - 0.35 > a:
                a = round(min(ats) - 0.35, 3); f = dict(f, **{"from": a})
        if not B.get("cap_with_cards") and t not in ("spot", "score"):  # FB-20261112-02 (score: a tally up top for the whole video, the speech still needs its caption): a card on screen says the same as her speech -> no caption under it
            nocap.append((a - 0.05, b))
        if t == "cutouts":  # cards cut out of the team's art (transparent PNGs) floating over the video (Lara 16.11): not full screen
            from PIL import Image
            hfa = EDIT / "hf/assets"; hfa.mkdir(parents=True, exist_ok=True)
            for k, it in enumerate(f["items"]):
                shutil.copyfile(EDIT / it["img"], hfa / Path(it["img"]).name)
                w0, h0 = Image.open(EDIT / it["img"]).size
                x, y, w = it["x"], it["y"], it["w"]; h = w * h0 / w0
                html += (f'  <img id="{fid}-{k}" class="ct o0{" flat" if it.get("flat") else ""}" src="assets/{Path(it["img"]).name}" '
                         f'style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px">' + chr(10))
                if not it.get("flat"):
                    boxes.append((a, b, x, y, x + w, y + h, f"cutout {k}"))
            cfg.append({"id": fid, "type": "cutouts", "a": a, "b": b, "cfg": {"items": [
                {"at": it["at"], "out": it.get("out"), "enter": it.get("enter", "up"), "pulse": it.get("pulse")} for it in f["items"]]}})
            continue
        top, zh = zone(a, b)
        if f.get("top") is not None:  # explicit placement (graphic layouts)
            top, zh = f["top"], f.get("h", zh)
        elif in_inset(a + 0.01):  # inset layout: content under the card's caption, column left of the IG icons
            top = INSET_CARD[3] + 100; zh = UI_BOTTOM - 8 - top
        room = LOWCAP_TOP - 20 - top
        if need(f) > room and t in ("boxes", "word") and need(shrink(f, 0.75)) <= room:  # a bit smaller beats no caption
            lo, hi = 0.75, 1.0
            for _ in range(8):
                lo, hi = ((lo + hi) / 2, hi) if need(shrink(f, (lo + hi) / 2)) <= room else (lo, (lo + hi) / 2)
            f = shrink(f, lo)
        if need(f) > zh:  # presenter sits low / leans in (IMG_4421, IMG_4463): the float grows down; captions stay on screen
            if need(f) <= room:  # (FB-20261103-03: she spoke with no caption under cards and boxes)
                zh = LOWCAP_TOP - 20 - top; LOWCAP.append((a - 0.05, b))
            else:
                zh = UI_BOTTOM - 40 - top; nocap.append((a - 0.05, b))
        c = dict(f)
        shift = f' style="transform:translateX({INSET_CX - 540}px)"' if in_inset(a + 0.01) else ""
        FW = 760 if shift else 900  # inset column: narrower, left of the icons
        XL, XR = (INSET_CX - FW / 2 - 4, INSET_CX + FW / 2 + 4) if shift else (SAFE_L + 5, SAFE_R - 5)
        sec = lambda inner, tr=7: (f'  <section id="{fid}" class="clip float" data-start="{a:.3f}" data-duration="{b - a:.3f}" '
                                   f'data-track-index="{tr}"{shift}>{inner}</section>\n')
        if t == "bonus":  # approved list styles (mockups 2026-11-11): checklist, price, notify, gift, coupon, receipt, fan
            st, its = f["style"], f["items"]
            if not SAFE and f.get("top") is None and not in_inset(a + 0.01):  # lists take the chest area; the caption drops into the band under them
                top = face_bottom(a, b) + 30; zh = BIGCAP_TOP - 24 - top; BIGCAP.append((a - 0.05, b))
            n = len(its)
            nh = {"grid": 96 + 112 * ((n + 1) // 2) + 16 * ((n + 1) // 2), "checklist": 104 * n + 16 * (n - 1), "price": 132 * n + 16 * (n - 1), "notify": 134 + 170 * (n - 1), "gift": 124 * n + 16 * (n - 1),
                    "coupon": 168 * n + 16 * (n - 1), "receipt": 190 + 62 * n, "fan": 520}[st]
            k = min(1.0, zh / nh)  # the whole list scales down to the room it gets
            k = f.get("scale", k)  # "scale": força o tamanho (cards do leque maiores, daqui a pouco 10.12); confira o rosto no snap
            inner = bonus_html(f, st, its)
            html += sec(f'<div class="bn bn-{st}" style="top:{top}px;height:{zh}px;transform:scale({k:.3f})">{inner}</div>', 6)
            half = 400 * k if not in_inset(a + 0.01) else min(400 * k, ICON_X - 10 - INSET_CX)
            cxb = INSET_CX if in_inset(a + 0.01) else 540
            boxes.append((a, b, cxb - half, top, cxb + half, top + zh, f"bonus {st}"))
            kind = {"grid": ("pop", -10), "checklist": ("pop", -9), "price": ("stamp", -8), "notify": ("ding", -6), "gift": ("whoosh", -11),
                    "coupon": ("pop", -9), "receipt": ("ticks", -12), "fan": ("whoosh", -11)}[st]
            for it in its:
                sfx.append((kind[0], it["at"] + (0.5 if st == "price" else 0.05), kind[1]))
            cfg.append({"id": fid, "type": "bonus", "a": a, "b": b, "cfg": {"style": st, "items": its, "total_at": f.get("total_at"), "h": zh}})
            continue
        if t == "comment":  # IG-style comment card for live testimonials (Depoimentos Shot, 11.11): "DEPOIMENTO AO VIVO" pill + comment
            y, s_ = f.get("top", 150), f.get("size", 40)
            lines = max(1, round(tw(f["text"], "L1", s_) / 700 + 0.45))
            h = 66 + 20 + 64 + 48 + lines * s_ * 1.3 + 44
            html += (f'  <section id="{fid}" class="clip float" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="12">'
                     f'<div class="cm" style="top:{y}px"><div class="cm-live o0"><i></i>{f.get("label", "DEPOIMENTO AO VIVO")}</div>'
                     f'<div class="cm-card o0"><div class="cm-av"><svg viewBox="0 0 24 24"><circle cx="12" cy="9" r="4.2" fill="#fff"/>'
                     f'<path d="M3.5 21c1.2-4.2 4.6-6.4 8.5-6.4s7.3 2.2 8.5 6.4z" fill="#fff"/></svg></div>'
                     f'<div class="cm-body"><div class="cm-user">{f.get("user", "cliente.menofarma")}<span> · agora</span></div>'
                     f'<div class="cm-text" style="font-size:{s_}px">{f["text"]}</div><div class="cm-meta">Responder</div></div>'
                     f'<div class="cm-heart"><b>♡</b><b class="on">♥</b></div></div></div></section>' + chr(10))
            boxes.append((a, b, 60, y, 1020, y + h, "comment"))
            sfx.append(("pop", a + 0.33, -9))
            cfg.append({"id": fid, "type": "comment", "a": a, "b": b, "cfg": {"at": f.get("at", a), "like": f.get("like", min(b - 1.0, a + 2.5))}})
            continue
        if t == "score":  # tally of votes up top ("ir marcando pontos pra cada suplemento", Karina 18.11): a point lands on the word that names it
            y, n = f.get("y", 272), len(f["items"])  # 272..~430: under the IG header (UI_TOP), above standing heads
            cols = ""
            for it in f["items"]:
                digits = "".join(f'<span class="sc-d">{k}</span>' for k in range(len(it["hits"]) + 1))
                dots = '<i class="sc-dot"></i>' * len(it["hits"])
                cols += (f'<div class="sc-c"><div class="sc-l">{it["label"]}</div><div class="sc-n">{digits}<span class="sc-plus o0">+1</span></div>'
                         f'<div class="sc-dots">{dots}</div><div class="sc-crown o0">👑</div></div>')
            html += (f'  <section id="{fid}" class="clip float" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="12">'
                     f'<div class="sc" style="top:{y}px">{cols}</div></section>\n')
            boxes.append((a, b, 65, y, 1015, y + 160, "score"))
            hits = [it["hits"] for it in f["items"]]
            win = {"at": f["winner"]["at"], "idx": max(range(n), key=lambda j: len(hits[j]))} if f.get("winner") else None
            sfx += [("pop", h + 0.05, -10) for hs in hits for h in hs] + ([("ding", win["at"] + 0.1, -10)] if win else [])
            cfg.append({"id": fid, "type": "score", "a": a, "b": b, "cfg": {"at": f.get("at", a), "hits": hits, "win": win}})
            continue
        if t == "note":  # trend-style static label (ref DbGYSn4hQVj): black serif text in a plain white box, placed by hand
            x, y = f["x"], f["y"]; s = f.get("size", 56)
            html += (f'  <section id="{fid}" class="clip float" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="12">'
                     f'<div class="note o0" style="left:{x}px;top:{y}px;font-size:{s}px;max-width:{f.get("w", 760)}px">{f["text"]}</div></section>\n')
            lines = f["text"].count("<br>") + 1
            wbox = max(tw(l, "L1", s) for l in f["text"].split("<br>")) * 0.95 + s * 1.1  # Georgia ~ Poppins width; padding .55em each side
            boxes.append((a, b, x - wbox / 2, y, x + wbox / 2, y + s * 1.25 * lines + 30, "note"))
            cfg.append({"id": fid, "type": "note", "a": a, "b": b, "cfg": {"at": f.get("at", a)}})
            continue
        if t == "spot":  # "saltar da tela" (10.11 Black November): the named card lifts off the art toward the viewer
            x0, y0, x1, y1 = f["rect"]
            html += (f'  <section id="{fid}" class="clip float" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="8" style="z-index:4">'  # under captions (5) and boxes (6)
                     '<div class="sp-dim o0"></div></section>\n'
                     f'  <div id="{fid}-pop" class="sp-pop o0" style="left:{x0}px;top:{y0}px;width:{x1 - x0}px;height:{y1 - y0}px">'
                     f'<video id="{fid}-v" class="clip" src="assets/base.mp4" muted playsinline data-start="{a:.3f}" data-duration="{b - a:.3f}" '
                     f'data-media-start="{a:.3f}" data-track-index="9" style="left:{-x0}px;top:{-y0}px"></video></div>\n')
            for k, (kx0, ky0, kx1, ky1) in enumerate(f.get("keep", [])):  # also lit: e.g. the presenter's inset (FB-20261110-03)
                html += (f'  <div id="{fid}-keep{k}" class="sp-keep o0" style="left:{kx0}px;top:{ky0}px;width:{kx1 - kx0}px;height:{ky1 - ky0}px">'
                         f'<video id="{fid}-kv{k}" class="clip" src="assets/base.mp4" muted playsinline data-start="{a:.3f}" data-duration="{b - a:.3f}" '
                         f'data-media-start="{a:.3f}" data-track-index="{10 + k}" style="left:{-kx0}px;top:{-ky0}px"></video></div>\n')
            sfx.append(("whoosh", f["at"] + 0.1, -12))
            cfg.append({"id": fid, "type": "spot", "a": a, "b": b, "cfg": {"at": f["at"]}})
            continue
        if t == "depth":  # giant text on the wall BEHIND the presenter: her cut-out (fg webm) sits on top, so the face is never covered (IMG_4467)
            a0 = round(a * 30) / 30; dur = round((b - a0) * 30) / 30
            FG_CUTS.append((fid, a0, dur, 0.25))
            html += (f'  <section id="{fid}" class="clip depth" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="12">'
                     f'<div class="dp o0" style="top:{max(UI_TOP, f.get("y", UI_TOP))}px;font-size:{f.get("size", 900)}px;text-align:{f.get("align", "center")};padding:0 30px">'
                     f'{f["text"]}</div></section>\n'  # a lone narrow glyph hides behind her head: "align": "left" puts it beside her
                     f'  <video id="{fid}-fg" class="clip fgcut" src="assets/{fid}-fg.webm" muted playsinline data-start="{a0:.3f}" '
                     f'data-duration="{dur:.3f}" data-track-index="13"></video>\n')
            sfx.append(("whoosh", f["at"] - 0.05, -13))
            cfg.append({"id": fid, "type": t, "a": a, "b": b, "cfg": c})
            continue
        if t == "frame":  # frame break (IMG_4467): she shrinks into a card at the bottom, her head breaks out over its top edge,
            # an explainer diagram fills the top ("diagram": "net" | "skin", below).
            a0 = round(a * 30) / 30; dur = round((b - a0) * 30) / 30
            FG_CUTS.append((fid, a0, dur, 0.375))  # her hair edge is on screen against flat purple here: finer matte
            L, T, R, Bt = f.get("box", [100, 560, 980, 1500])  # source rect kept inside the frame (top edge crosses her forehead)
            s = f.get("scale", 0.72)
            sx, sy = 540 - (R - L) * s / 2, 1680 - (Bt - T) * s  # frame lands bottom-centre; explainer gets y 110..~760
            c.update(tx=round(sx - s * L, 1), ty=round(sy - s * T, 1), s=s, clip=[T, 1080 - R, 1920 - Bt, L])
            c["diagram"] = dg = f.get("diagram", "net")
            lab = lambda cls, k: f'<div class="{cls} center o0"><span class="box">{f[k]["text"]}</span></div>'
            if dg == "net":  # bladder resting on a collagen net that sags when collagen drops (IMG_4467)
                q = lambda t_, y0, cy: (1 - t_) ** 2 * y0 + 2 * t_ * (1 - t_) * cy + t_ ** 2 * y0  # quadratic sag, x runs 220..860
                rows = [(380 + k * 24, 500 + k * 24, 620 + k * 24) for k in range(3)]
                c["net"].update(curves=[[f"M220,{y0} Q540,{cy} 860,{y0}", f"M220,{y0} Q540,{cs} 860,{y0}"] for y0, cy, cs in rows],
                                strands=[[f"M{220 + 640 * u:.0f},{q(u, rows[0][0], rows[0][1]):.0f} L{220 + 640 * u:.0f},{q(u, rows[-1][0], rows[-1][1]):.0f}",
                                          f"M{220 + 640 * u:.0f},{q(u, rows[0][0], rows[0][2]):.0f} L{220 + 640 * u:.0f},{q(u, rows[-1][0], rows[-1][2]):.0f}"]
                                         for u in (i / 8 for i in range(1, 8))])
                net = "".join(f'<path class="fr-net" d="{d[0]}" pathLength="1" />' for d in c["net"]["curves"] + c["net"]["strands"])
                svg = (f'<g class="fr-netg">{net}</g><g class="fr-blad o0"><path d="M540,190 C640,190 690,280 670,350 C655,405 600,440 540,440 '
                       f'C480,440 425,405 410,350 C390,280 440,190 540,190 Z" fill="url(#{fid}-g)" stroke="#fff" stroke-width="8" />'
                       '<text x="540" y="330" text-anchor="middle" class="fr-bt">BEXIGA</text></g>')
                labels, pops = lab("fr-label", "label") + lab("fr-sag", "sag"), [f["bladder"]["at"], f["label"]["at"]]
            else:  # "skin": the cream's collagen molecule is too big, bounces off the skin, only hydrates; it has to come from inside (IMG_4465)
                balls = [(540, 330, 46), (480, 300, 36), (600, 300, 36), (470, 365, 32), (610, 365, 32), (540, 262, 32), (540, 392, 30)]
                svg = ('<g class="fr-skin o0">'
                       '<path d="M140,440 C300,425 420,455 540,440 C660,425 780,455 940,440 L940,480 L140,480 Z" fill="#F6CDBF" />'
                       '<rect x="140" y="480" width="800" height="90" fill="#E8A497" /><rect x="140" y="570" width="800" height="70" fill="#F3D9A6" />'
                       + "".join(f'<path d="M150,{y} C300,{y - 16} 420,{y + 16} 560,{y} C700,{y - 16} 820,{y + 16} 930,{y}" fill="none" '
                                 'stroke="#fff" stroke-opacity=".55" stroke-width="5" />' for y in (500, 525, 550))
                       + '<text x="160" y="470" class="fr-sk">PELE</text></g>'
                       '<g class="fr-drops">' + "".join(f'<circle class="fr-drop o0" cx="{x}" cy="428" r="13" />' for x in (250, 340, 720, 810, 890)) + '</g>'
                       '<path class="fr-arr" d="M540,640 L540,478" pathLength="1" /><polygon class="fr-arrh o0" points="540,440 508,490 572,490" />'
                       f'<g class="fr-mol o0">' + "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#{fid}-g)" stroke="#fff" stroke-width="6" />'
                                                          for x, y, r in balls) + '</g>')
                labels = lab("fr-label", "label") + lab("fr-hyd", "hydrate") + lab("fr-inside", "inside")
                pops = [f["molecule"]["at"] + 0.55, f["label"]["at"], f["hydrate"]["at"], f["inside"]["at"]]
            html += (f'  <section id="{fid}" class="clip frame" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="14">'
                     f'<div class="frbg o0"></div><div class="fr-title center o0"><span class="box">{f["title"]["text"]}</span></div>'
                     f'<svg class="fr-svg" viewBox="120 150 840 500"><defs><radialGradient id="{fid}-g" cx="40%" cy="35%" r="70%">'
                     '<stop offset="0" stop-color="#F7EFFB"/><stop offset=".55" stop-color="#CFB5E2"/><stop offset="1" stop-color="#8A4A9E"/></radialGradient></defs>'
                     f'{svg}</svg>{labels}</section>\n'
                     f'  <div id="{fid}-w" class="frw">'
                     f'<video id="{fid}-v" class="clip frv" src="assets/base.mp4" muted playsinline data-start="{a:.3f}" data-media-start="{a:.3f}" '
                     f'data-duration="{b - a:.3f}" data-track-index="15"></video>'
                     f'<div class="frb o0" style="left:{L}px;top:{T}px;width:{R - L}px;height:{Bt - T}px"></div>'
                     f'<video id="{fid}-fg" class="clip frv frfg" src="assets/{fid}-fg.webm" muted playsinline data-start="{a0:.3f}" '
                     f'data-duration="{dur:.3f}" data-track-index="16"></video></div>\n')
            sfx += [("whoosh", a + 0.05, -11), ("pop", f["title"]["at"] + 0.03, -10), ("whoosh", b - 0.45, -13)] + [("pop", x + 0.03, -10) for x in pops]
            cfg.append({"id": fid, "type": t, "a": a, "b": b, "cfg": c})
            continue
        if t == "lens":  # magnifier over the presenter's own face (no text on the face)
            fx, fy, w, h = face_at(a, b)
            px, py = LENS_AT[f["feature"]]
            cx, cy, z, r = round(fx + px * w), round(fy + py * h), f.get("zoom", 2.0), f.get("r", 210)
            c.update(cx=cx, cy=cy, z=z, r=r)
            pic = ""
            if f.get("img"):  # a photo inside the circle, locked frame by frame onto the presenter's own feature
                (EDIT / "hf/assets").mkdir(parents=True, exist_ok=True)
                shutil.copyfile(EDIT / f["img"], EDIT / f"hf/assets/{fid}.jpg")
                c["track"], D = feature_track(a, b, f["feature"])
                r = f.get("r_img") or round(D / 2); cx, cy = round(c["track"][0][1]), round(c["track"][0][2])
                c.update(cx=cx, cy=cy, r=r)
                pic = f'<div class="lens-pic" style="background:url(assets/{fid}.jpg) center/cover"></div>'
            else:
                html += (f'  <video id="{fid}-v" class="clip lensv" src="assets/base.mp4" muted playsinline data-start="{a:.3f}" '
                         f'data-media-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="4" '
                         f'style="transform-origin:{cx}px {cy}px;transform:scale({z});clip-path:circle(0px at {cx}px {cy}px)"></video>\n')
            html += sec(f'<div class="lens-ring o0" style="left:{cx - r}px;top:{cy - r}px;width:{2 * r}px;height:{2 * r}px">{pic}</div>', 5)
            sfx.append(("pop", f["at"] + 0.02, -9))
        elif t == "word":  # big two-tone word (gradient + gold line), replaces the caption while up
            size = fit_w(f["word"], "E", f.get("size", 150), FW)
            pre = f'<div class="fw-pre o0" style="font-size:{fit_w(f["pre"]["text"], "E", 60, FW)}px">{f["pre"]["text"]}</div>' if f.get("pre") else ""
            sub = f'<div class="fw-sub o0" style="font-size:{fit_w(f["sub"]["text"], "E", 60, FW)}px">{f["sub"]["text"]}</div>' if f.get("sub") else ""
            html += sec(f'<div class="fw" style="top:{top}px;height:{zh}px">{pre}<div class="fw-word o0" style="font-size:{size}px">{f["word"]}</div>{sub}</div>')
            boxes.append((a, b, XL, top, XR, top + zh, f["word"]))
            sfx.append(("pop", f["at"] + 0.03, -8))
        elif t == "card":  # floating video card + label chip; captions keep running below
            h =min(f.get("h", 460), zh - 40); w = min(round(h * 1.4), 820)
            x, y = 540 - w // 2, top + (zh - 40 - h) // 2
            html += vid(f"{fid}-v", f, a, b, w, h, x, y, 6)
            chip = f'<div class="chip o0" style="top:{y + h - 50}px"><span class="box">{f["chip"]["text"]}</span></div>' if f.get("chip") else ""
            html += sec(chip)
            c["rot"] = f.get("rot", -2)
            sfx.append(("whoosh", a + 0.05, -14))
            if f.get("chip"):
                sfx.append(("pop", f["chip"]["at"] + 0.03, -10)); boxes.append((f["chip"]["at"], b, 160, y + h - 50, 920, y + h + 30, f["chip"]["text"]))
        elif t == "boxes":  # stacked brand boxes (red stamp / plum / white / gold), replaces the caption
            sizes = [fit_w(it["text"], "E", it.get("size", 80), FW) for it in f["items"]]
            hs = [s * 1.25 + 30 for s in sizes]
            y = top + max(0, (zh - sum(hs) - 18 * (len(hs) - 1)) / 2)
            inner = ""
            for it, s, hh in zip(f["items"], sizes, hs):
                inner += f'<div class="bx s-{it.get("style", "plum")} o0" style="top:{y:.0f}px"><span class="box" style="font-size:{s}px">{it["text"]}</span></div>'
                sfx.append(("stamp", it["at"] + 0.12, -7) if it.get("style") == "red" else ("pop", it["at"] + 0.03, -9))
                y += hh + 18
            html += sec(inner)
            boxes.append((a, b, XL, top, XR, y - 18, "boxes"))  # y has one trailing gap
        elif t == "study":  # clinical study card: counter + two bars
            h = min(380, zh - 30); y = top + (zh - 30 - h) // 2
            rows = "".join(f'<div class="st-row {r["dir"]} o0"><div class="lb"><span>{r["label"]}</span><span class="ar">{"↑" if r["dir"] == "up" else "↓"}</span></div>'
                           f'<div class="tr"><div class="fi"></div></div></div>' for r in f["bars"])
            html += sec(f'<div class="st o0" style="top:{y}px;height:{h}px"><div class="st-l"><div class="st-k">{f.get("label", "ESTUDO CLÍNICO")}</div>'
                        f'<div class="st-num">+{f["count"]["from"]}</div><div class="st-sub o0">{f["sub"]["text"]}</div></div><div class="st-r">{rows}</div></div>')
            boxes.append((a, b, 70, y, 1010, y + h, "study"))
            sfx += [("pop", a + 0.03, -10), ("ticks", f["count"]["at"] + 0.1, -12)] + [("ding", r["at"], -10) for r in f["bars"]]
        elif t == "bf":  # black friday card
            h = min(300, zh - 30); y = top + (zh - 30 - h) // 2
            ts = fit_w(f.get("title", "BLACK FRIDAY"), "E", 112, 780)
            sub = f'<div class="bf-sub o0">{f["sub"]["text"]}</div>' if f.get("sub") else ""
            html += sec(f'<div class="bf o0" style="top:{y}px;height:{h}px"><div class="bf-shine"></div>'
                        f'<div class="bf-t" style="font-size:{ts}px">{f.get("title", "BLACK FRIDAY")}</div>{sub}</div>')
            boxes.append((f["title_at"], b, 110, y, 970, y + h, "bf"))  # caption keeps running under it (IMG_4473: "tem momentos que a legenda não teve")
            sfx += [("whoosh", f["title_at"] - 0.1, -11), ("stamp", f["title_at"] + 0.1, -9)]
        elif t == "trio":  # three small cards side by side with labels
            n = len(f["items"]); w = 300; gap = (1080 - n * w) // (n + 1)
            h = min(400, zh - 70); y = top + (zh - 70 - h) // 2
            labels = ""
            for i, it in enumerate(f["items"]):
                x = gap + i * (w + gap)
                html += vid(f"{fid}-v{i}", it, a, b, w, h, x, y, 8 + i)
                labels += f'<div class="tl o0" style="left:{x}px;width:{w}px;top:{y + h - 36}px"><span class="box">{it["label"]}</span></div>'
                sfx.append(("pop", it["at"] + 0.03, -9))
            html += sec(labels)
            boxes.append((a, b, gap, y + h - 36, 1080 - gap, y + h + 40, "trio labels"))
        else:
            raise SystemExit(f"unknown float type {t}")
        cfg.append({"id": fid, "type": t, "a": a, "b": b, "cfg": c})
    ck = B.get("checklist")
    if ck:  # numbered items at the top, built up as each one is named
        items = "".join(f'<div class="ck-i o0"><span class="ck-n">{it.get("n", i + 1)}</span>{it["text"]}</div>' for i, it in enumerate(ck["items"]))
        html += (f'  <section id="ck" class="clip float" data-start="{ck["from"]:.3f}" data-duration="{ck["to"] - ck["from"]:.3f}" '
                 f'data-track-index="11"><div class="ck">{items}</div></section>\n')
        boxes.append((ck["from"], ck["to"], 30, 112, 1050, 190, "checklist"))
        sfx += [("ding", it["at"] + 0.02, -13) for it in ck["items"]]
    return html, nocap, boxes, cfg


# ---------------- captions ----------------
def tw(txt, style, size):
    return ImageFont.truetype(str(FONT[style]), size).getlength(txt)


def fit(txt, style, size):
    while size > 44 and tw(txt, style, size) > TEXT_W:
        size -= 4
    return size


def captions(nocap, big):
    if B.get("caption") == "none":  # no captions at all, only when asked (Depoimentos Shot: "tira o karaoke")
        return []
    if B.get("caption") == "karaoke_caps":
        return captions_kcaps(nocap)
    emph = [(e.split(), e.upper()) for e in GENERIC_EMPHASIS] + [(e[0].split(), e[1]) for e in B.get("emphasis", [])]
    emph = [([norm(w) for w in toks], txt) for toks, txt in emph]
    emph.sort(key=lambda e: -len(e[0]))
    bigset = {pid: {norm(x) for x in words} for pid, words in big.items()}  # per panel, not global
    ws = [w for w in WORDS if not any(a - 0.05 <= w["start"] < b for a, b in nocap)]
    cs, i = [], 0
    while i < len(ws):
        toks = [norm(w["text"]) for w in ws[i:i + 6]]
        hit = next(((len(p), t) for p, t in emph if toks[:len(p)] == p), None)
        if hit:
            cs.append(("E", ws[i:i + hit[0]], hit[1])); i += hit[0]; continue
        grp = [ws[i]]; i += 1
        while i < len(ws) and len(grp) < 3:
            p, n = grp[-1], ws[i]
            if re.search(r"[.,?!:]$", p["text"]) or n["start"] - p["end"] > 0.25 or in_split(n["start"]) != in_split(grp[0]["start"]):
                break
            nt = [norm(w["text"]) for w in ws[i:i + 6]]
            if any(nt[:len(e)] == e for e, _ in emph) or tw(" ".join(norm(w["text"]) for w in grp + [n]), "L1", L1) > TEXT_W:
                break
            grp.append(n); i += 1
        cs.append(("L1", grp, " ".join(norm(w["text"]) + ("?" if w["text"].endswith("?") else "") for w in grp)))
    caps = []
    for k, (st, grp, txt) in enumerate(cs):
        a, last = grp[0]["start"], grp[-1]["end"]
        nxt = cs[k + 1][1][0]["start"] if k + 1 < len(cs) else TOTAL
        b = nxt if nxt - last < 0.6 else last + 0.25
        b = min([b] + [s for s, e in nocap if a < s < b] + [s for s, e, _ in INSETS if a < s < b])  # full-frame caption ends as she jumps into the card
        sp = in_split(a)
        if sp and st == "E" and norm(txt) in bigset.get(sp[0], set()):
            continue  # this panel already shows the word big
        if sp:
            b = min(b, sp[2])
        elif any(a < s[1] < b for s in SPLITS):
            b = min(s[1] for s in SPLITS if a < s[1] < b)
        size = L1 if st == "L1" else fit(txt, "E", EMPH)
        h = size * 1.3
        if sp:
            y = 960 - 44 - h / 2
        else:
            top = max(1460, face_bottom(a, b) + FACE_MARGIN)
            if any(s <= a < e for s, e in LOWCAP):
                top = LOWCAP_TOP; size = min(size, 72); h = size * 1.3
            while top + h > UI_BOTTOM and size > 44:
                size -= 4; h = size * 1.3
            y = top + h / 2
        caps.append({"style": st, "a": round(a, 3), "b": round(b, 3), "y": round(y), "h": round(h), "size": size, "text": txt,
                     "w": round(tw(txt, "L1" if st == "L1" else "E", size)),
                     "words": [{"t": round(x["start"], 3), "s": norm(x["text"]) + ("?" if x["text"].endswith("?") else "")} for x in grp]})
    return caps


KC_SIZE, KC_TOP = 66, (0 if SAFE else 1300)  # FB-20261110-02: a bit higher  # ref DffphAEBg-G: Montserrat ExtraBold caps ~66 px, centred ~78% of the height


def captions_kcaps(nocap):
    """Karaoke caps (ref DffphAEBg-G): 2-4 UPPERCASE words; upcoming words dim, the spoken word on a coloured box."""
    ws = [w for w in WORDS if not any(a - 0.05 <= w["start"] < b for a, b in nocap)]
    up = lambda w: re.sub(r"[.,!:;]+$", "", w["text"]).upper()
    cs, i = [], 0
    while i < len(ws):
        grp = [ws[i]]; i += 1
        while i < len(ws) and len(grp) < 4:
            p, n = grp[-1], ws[i]
            if re.search(r"[.,?!:]$", p["text"]) or n["start"] - p["end"] > 0.35:
                break
            if in_split(p["start"]) != in_split(n["start"]):  # never bridge a split seam: the group is clipped there and its tail words vanish
                break
            if tw(" ".join(up(w) for w in grp + [n]), "E", KC_SIZE) > TEXT_W - 60:
                break
            grp.append(n); i += 1
        cs.append(grp)
    caps = []
    for k, grp in enumerate(cs):
        a, last = grp[0]["start"], grp[-1]["end"]
        nxt = cs[k + 1][0]["start"] if k + 1 < len(cs) else TOTAL
        b = nxt if nxt - last < 0.6 else last + 0.3
        b = min([b] + [s for s, e in nocap if a < s < b] + [s for s, e, _ in INSETS if a < s < b])  # full-frame caption ends as she jumps into the card
        txt = " ".join(up(w) for w in grp)
        size, h = KC_SIZE, KC_SIZE * 1.45
        fixed = next((y for s, e, y in B.get("cap_y", []) if s <= a < e), None)  # graphic layouts: caption in the art's empty band
        sp = in_split(a)  # split screen: caption on the seam at the base of the top half (B-roll splits, Grupos 2)
        if sp:
            b = min(b, sp[2]); fixed = 960 - 30 - h
            if sp[3].get("full"): fixed = 1400  # B-roll em tela cheia: legenda no terço de baixo, sem tapar o assunto (10.12)
        elif any(a < x[1] < b for x in SPLITS):
            b = min(x[1] for x in SPLITS if a < x[1] < b)
        ins = in_inset(a)
        if ins:
            b = min(b, ins[1] - (0.3 if ins[1] < TOTAL - 0.2 else 0)); size = min(size, 52); h = size * 1.45; fixed = INSET_CARD[3] + 12  # caption right under the card
        elif CAP_TOP and fixed is None:
            size = min(size, 56); h = size * 1.45; fixed = UI_BOTTOM - 4 - h  # one band for the whole video, on the safe line
        top = fixed if fixed is not None else max(KC_TOP, face_bottom(a, b) + 18)
        if fixed is None and any(s <= a < e for s, e in LOWCAP):  # a float grew into the band: caption drops below it
            top = max(top, LOWCAP_TOP)
        if fixed is None and any(s <= a < e for s, e in BIGCAP):  # a list fills the chest: caption right under it
            size = min(size, 58); h = size * 1.45; top = BIGCAP_TOP; fixed = top
        while fixed is None and top + h > UI_BOTTOM and size > 44:
            size -= 4; h = size * 1.45
        if fixed is None and top + h > UI_BOTTOM:
            UNFIT.append((a, b)); top = UI_BOTTOM - h  # no room under the chin: main() turns this window into an inset
        w = tw(txt, "E", size) + 40
        while w > SAFE_R - SAFE_L and size > 40:
            size -= 4; h = size * 1.45; w = tw(txt, "E", size) + 40
        cx = INSET_CX if ins else 540
        if top + h > ICON_Y and cx + w / 2 + 12 > ICON_X:  # keep clear of the like/comment column (box checks add 10 px)
            while w > ICON_X - SAFE_L - 30 and size > 40:
                size -= 4; h = size * 1.45; w = tw(txt, "E", size) + 40
            cx = max(SAFE_L + w / 2 + 12, ICON_X - w / 2 - 12)
        caps.append({"style": "K", "cx": round(cx), "a": round(a, 3), "b": round(b, 3), "y": round(top + h / 2), "h": round(h), "size": size, "band": fixed is not None,
                     "text": txt, "w": round(tw(txt, "E", size)) + 40,
                     "words": [{"t": round(x["start"], 3), "s": up(x)} for x in grp]})
    return caps


def face_check(boxes):
    bad = []
    for a, b, x0, y0, x1, y1, label in boxes:
        for (t, fx0, fy0, fx1, fy1), raw in zip(FACE, RAW_FACE):
            if not a <= t < b:
                continue
            sp = in_split(t)
            if sp and sp[3].get("full"):
                continue  # a Gio não aparece no B-roll em tela cheia
            if sp:
                cy = GROUP_CY[group(SPLITS.index(sp))]; fy0, fy1 = max(960, fy0 - cy + 960), fy1 - cy + 960
            ins = in_inset(t)
            if ins:
                fx0, fy0, fx1, fy1 = raw[1:]
                fx0, fx1 = INSET_CARD[0] + fx0 * INSET_S, INSET_CARD[0] + fx1 * INSET_S
                fy0, fy1 = max(INSET_CARD[1], ins[2] + fy0 * INSET_S), min(INSET_CARD[3], ins[2] + fy1 * INSET_S)
            if x0 < fx1 and fx0 < x1 and y0 < fy1 and fy0 < y1:
                bad.append({"t": t, "what": label}); break
        if y1 > UI_BOTTOM + 1 or (y0 < UI_TOP - 1 and label != "checklist") or x0 < SAFE_L - 1 or x1 > SAFE_R + 1 or (x1 > ICON_X + 1 and y1 > ICON_Y + 1):  # IG safe zone
            bad.append({"t": a, "what": label, "issue": "IG UI zone"})
    return bad


# ---------------- assets ----------------
def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def broll_center(src, t0, dur, zoom):
    import cv2
    """B-roll sempre centralizado (FB-20261203-04): acha rosto (YuNet) ou pessoa (HOG) e devolve broll_x/broll_y do crop."""
    cap = cv2.VideoCapture(str(src)); iw, ih = cap.get(3), cap.get(4)
    s = max(1080 * zoom / iw, 1000 * zoom / ih); sw, sh = iw * s, ih * s
    det = cv2.FaceDetectorYN.create(str(YUNET), "", (640, round(640 * ih / iw)))
    hog = cv2.HOGDescriptor(); hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    pts = []
    for k in range(5):
        cap.set(cv2.CAP_PROP_POS_MSEC, (t0 + dur * (k + 0.5) / 5) * 1000)
        ok, fr = cap.read()
        if not ok:
            continue
        sm = cv2.resize(fr, (640, round(640 * ih / iw))); r = iw / 640
        _, faces = det.detect(sm)
        if faces is not None and len(faces):
            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])[:4]; pts.append(((x + w / 2) * r, (y + h / 2) * r, "face"))
            continue
        people, _ = hog.detectMultiScale(sm, winStride=(8, 8))
        if len(people):
            x, y, w, h = max(people, key=lambda p: p[2] * p[3]); pts.append(((x + w / 2) * r, (y + h * 0.3) * r, "body"))
    cap.release()
    if not pts:
        return 0.5, 0.5
    cx = sorted(p[0] for p in pts)[len(pts) // 2]; cy = sorted(p[1] for p in pts)[len(pts) // 2]
    bx = 0.5 if sw - 1080 < 2 else min(1, max(0, (cx * s - 540) / (sw - 1080)))
    by = 0.5 if sh - 1000 < 2 else min(1, max(0, (cy * s - 420) / (sh - 1000)))  # rosto a ~42% da altura do quadro
    return round(float(bx), 3), round(float(by), 3)


def assets():
    hf = EDIT / "hf"; (hf / "assets").mkdir(parents=True, exist_ok=True)
    shutil.copytree(SKILL / "fonts", hf / "fonts", dirs_exist_ok=True)
    base, padded = EDIT / "base.mp4", hf / "assets/base.mp4"
    if not padded.exists() or padded.stat().st_mtime < base.stat().st_mtime:
        run(["ffmpeg", "-y", "-i", str(base), "-vf", f"tpad=stop_mode=clone:stop_duration={TAIL}", "-an",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", str(padded)])
    jobs = []
    for pid, a, b, p in SPLITS:
        if p.get("broll"):
            out = hf / f"assets/br-{pid}.mp4"
            H = 1920 if p.get("full") else 1000  # "full": true = B-roll em tela cheia, a Gio some (daqui a pouco v2, 10.12)
            src = BROLL_DIR / p["broll"] if not Path(p["broll"]).is_absolute() else Path(p["broll"])
            if "broll_x" not in p:  # centraliza no rosto/pessoa; broll_x/broll_y no beats.json ainda mandam
                p["broll_x"], ay = broll_center(src, p.get("broll_in", 0), b - a, p.get("broll_zoom", 1))
                p.setdefault("broll_y", ay); print(f"  broll {pid}: x={p['broll_x']} y={p['broll_y']}")
            jobs.append(subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-ss", f"{p.get('broll_in', 0)}", "-i", str(src), "-t", f"{b - a + 0.2:.3f}", "-an",
                 "-vf", f"scale={1080 * p.get('broll_zoom', 1):.0f}:{H * p.get('broll_zoom', 1):.0f}:force_original_aspect_ratio=increase,crop=1080:{H}:(iw-ow)*{p.get('broll_x', 0.5)}:(ih-oh)*{p.get('broll_y', 0.5)},fps=30,setsar=1",  # broll_x/broll_y: 0 = left/top edge; broll_zoom > 1 leaves room for broll_y
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(out)]))
    for fid, src, start, dur, w, h in FLOAT_VIDS:
        jobs.append(subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-ss", f"{start}", "-i", str(src), "-t", f"{dur + 0.2:.3f}", "-an",
             "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30,setsar=1",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(hf / f"assets/{fid}.mp4")]))
    if any(j.wait() for j in jobs):  # B-roll cuts run in parallel
        raise SystemExit("B-roll extraction failed")
    cache = EDIT / "fg"; cache.mkdir(exist_ok=True)
    venv = Path.home() / (".cache/rvm/venv/Scripts/python.exe" if sys.platform == "win32" else ".cache/rvm/venv/bin/python")  # onnxruntime-directml: matting on the GPU (~5x faster)
    py = str(venv) if venv.exists() else sys.executable
    for fid, a0, dur, ds in FG_CUTS:  # ~5.7 fps on the GPU, cached by window: reruns only cut what changed. One at a time: the GPU is
        out = cache / f"rvm-{a0:.3f}-{dur:.3f}-{ds}.webm"  # already full with one window (3 in parallel measured no faster)
        if not out.exists() or out.stat().st_mtime < base.stat().st_mtime:
            seg = cache / "seg.mp4"
            run(["ffmpeg", "-y", "-i", str(base), "-ss", f"{a0:.3f}", "-frames:v", str(round(dur * 30)), "-an",
                 "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(seg)])
            subprocess.run([py, "-X", "utf8", str(SKILL / "scripts/matte.py"), str(seg), str(out), str(ds)], check=True)  # RVM: stable edge
        shutil.copyfile(out, hf / f"assets/{fid}-fg.webm")


def main():
    sfx, big, body, panels_js = list(B.get("sfx", [])), {}, "", []
    for pid, a, b, p in SPLITS:
        if p.get("broll"):
            body += (f'  <video id="br-{pid}" class="clip broll{' full' if p.get('full') else ''}" src="assets/br-{pid}.mp4" muted playsinline '
                     f'data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="1"></video>\n')
        body += (f'  <section id="{pid}" class="clip panel" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="2">'
                 f'{panel(p, sfx, big.setdefault(pid, []))}</section>\n')
        panels_js.append({"id": pid, "type": p["type"], "a": a, "b": b, "cfg": panel_cfg(p)})
    for k, (a, b) in enumerate(GROUPS):  # split cam = its own clip, pre-positioned: moving #camwrap lagged 1-2 frames behind the B-roll clip in the render (20.11 Stories 15h)
        body += (f'  <video id="sg{k}" class="clip splitcam" src="assets/base.mp4" muted playsinline data-start="{a:.3f}" data-duration="{b - a:.3f}" '
                 f'data-media-start="{a + 1 / 30:.3f}" data-track-index="15" style="top:{960 - GROUP_CY[(a, b)]}px"></video>\n')
        # +1 quadro: o split cam ficava 1 quadro atrás da tela cheia (base.mp4 começa em pts 0.021) e mostrava o quadro anterior ao corte (07.12 Reels 3)
    TZ = resolve(B["teaser"]) if B.get("teaser") else None  # cold open look (24.11 Reels 1): push-in + plum letterbox + vignette + hook line
    if TZ:
        esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
        body += (f'  <section id="teaser" class="clip" data-start="0" data-duration="{TZ["to"]:.3f}" data-track-index="12">'
                 f'<div class="tz-grain"></div><div class="tz-vig"></div><div class="tz-bar tz-top"><i class="tz-dot"></i><b>{esc(TZ.get("label", ""))}</b></div>'
                 f'<div class="tz-bar tz-bot"><b>{esc(TZ.get("sub", ""))}</b></div></section>\n')
    for w in B.get("insets", []):  # before the floats: they place themselves under the card
        add_inset(*w)
    lhtml, nocap, lboxes = lower(sfx)
    fhtml, fnocap, fboxes, fcfg = floats(sfx)
    body += lhtml + fhtml
    nocap = nocap + [tuple(r) for r in B.get("no_cap", [])]  # trechos com legenda já gravada na fonte (podcast do doutor, 08.12 Reels 1)
    caps = captions(nocap + fnocap + [tuple(x) for x in B.get("nocap", [])], big)
    if UNFIT and not B.get("no_auto_inset"):  # close selfie: no safe room for the caption -> presenter goes into the card
        for a, b in UNFIT:
            add_inset(a - 0.1, b + 0.1)
        UNFIT.clear(); caps = captions(nocap + fnocap + [tuple(x) for x in B.get("nocap", [])], big)
    for k, (a, b, vt) in enumerate(INSETS):
        x0, y0, x1, y1 = INSET_CARD
        body += (f'  <section id="ins{k}" class="clip float" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="13" style="z-index:3">'
                 '<div class="in-bg"></div></section>\n'
                 f'  <div id="ins{k}-card" class="in-card o0" style="left:{x0}px;top:{y0}px;width:{x1 - x0}px;height:{y1 - y0}px">'
                 f'<video id="ins{k}-v" class="clip" src="assets/base.mp4" muted playsinline data-start="{a:.3f}" data-duration="{b - a:.3f}" '
                 f'data-media-start="{a:.3f}" data-track-index="14" style="left:0;top:{vt - y0}px;width:{1080 * INSET_S:.1f}px;height:{1920 * INSET_S:.1f}px"></video></div>\n')
        fcfg.append({"id": f"ins{k}", "type": "inset", "a": a, "b": b, "cfg": {}})
    boxes = [(c["a"], c["b"], c.get("cx", 540) - c["w"] / 2 - 10, c["y"] - c["h"] / 2, c.get("cx", 540) + c["w"] / 2 + 10, c["y"] + c["h"] / 2,
              ("band:" if c.get("band") else "") + c["text"]) for c in caps]
    lboxes += fboxes
    bad = face_check(boxes + lboxes)
    (EDIT / "verify").mkdir(exist_ok=True)
    json.dump({"captions": len(caps), "violations": bad}, open(EDIT / "verify/face_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if bad:
        raise SystemExit(f"FACE OVERLAP: {bad[:4]}")
    data = {"groups": [{"a": a, "b": b, "cy": GROUP_CY[(a, b)]} for a, b in GROUPS], "panels": panels_js,
            "pullback": PULL, "reframe": REFRAME, "total": TOTAL, "lower": {k: v for k, v in B.get("lower", {}).items()}, "caps": caps, "floats": fcfg, "checklist": B.get("checklist"), "karaoke": B.get("karaoke"), "teaser": TZ}
    html = (SKILL / "scripts/engine.html").read_text(encoding="utf-8")
    html = html.replace("__CAMBG__", ('  <video id="cambg" class="clip" src="assets/base.mp4" muted playsinline data-start="0" '
                                   f'data-duration="{TOTAL:.3f}" data-track-index="0"></video>\n') if PULL or any(d for _, d in REFRAME) else "")
    html = html.replace("__TOTAL__", f"{TOTAL:.3f}").replace("__BODY__", body).replace("__DATA__", json.dumps(data, ensure_ascii=False))
    assets()
    (EDIT / "hf/index.html").write_text(html, encoding="utf-8")
    json.dump(sorted(sfx, key=lambda s: s[1]), open(EDIT / "sfx_cues.json", "w"), indent=0)
    json.dump([(a, b) for _, a, b, _ in SPLITS], open(EDIT / "splits.json", "w"))
    json.dump({k: B[k] for k in ("act2", "music_a", "music_b", "music_db_a", "music_db_b", "keep_audio") if k in B}, open(EDIT / "mix.json", "w"))
    print(f"ok: {len(caps)} captions, {len(SPLITS)} panels, {len(sfx)} sfx, 0 face overlaps ({len(boxes) + len(lboxes)} boxes)")
    miss = [w for w in WORDS if not any(c["a"] - 0.02 <= w["start"] <= c["b"] for c in caps)]
    if miss:  # the user wants every spoken word captioned: say where a float or CTA pushed the caption out
        print("sem legenda: " + " | ".join(f'{w["start"]:.2f} {w["text"]}' for w in miss))


if __name__ == "__main__":
    main()
