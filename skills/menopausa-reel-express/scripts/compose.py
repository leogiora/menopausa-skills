"""Stage 2: beats.json + data.json -> hf/index.html (from engine.html), sfx_cues.json, splits.json, B-roll and base assets.

beats.json is the only per-video file. Times are numbers (output seconds) or strings:
  "memória@7.4"   start of the spoken word nearest 7.4 s (output time; see words_out.txt)
  "corre@58.1+0.05" / "cut:2" / "cut:14-0.07" / "end" (last frame)
Panel types: title, chart, stack, typing, fridge, counter, toasts, fly. Lower zone: live, cta, end. See SKILL.md.

Captions (L1), face-safe placement and SFX are derived automatically; the build aborts on any text/face overlap.
Run from edit/:  python compose.py
"""
import json, re, shutil, subprocess
from pathlib import Path

from PIL import ImageFont

EDIT = Path.cwd()
SKILL = Path(__file__).resolve().parent.parent
D = json.load(open(EDIT / "data.json", encoding="utf-8"))
B = json.load(open(EDIT / "beats.json", encoding="utf-8"))
TAIL = 0.8  # frozen last frame so the closing CTA holds
WORDS, FACE, C, TOTAL = D["words"], D["face"], D["cuts_out"], D["total"] + TAIL
FONT = {"L1": SKILL / "fonts/Poppins-SemiBold.ttf", "E": SKILL / "fonts/Montserrat-ExtraBold.ttf"}
TEXT_W, UI_BOTTOM, FACE_MARGIN, L1, EMPH = 960, 1690, 36, 84, 128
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
SPLITS = [(p["id"], p["from"], p["to"], p) for p in B.get("splits", [])]


def group(i):
    a = b = i
    while a > 0 and abs(SPLITS[a - 1][2] - SPLITS[a][1]) < 1e-6:
        a -= 1
    while b + 1 < len(SPLITS) and abs(SPLITS[b][2] - SPLITS[b + 1][1]) < 1e-6:
        b += 1
    return SPLITS[a][1], SPLITS[b][2]


def crop_y(a, b):
    y0 = sorted(f[2] for f in FACE if a <= f[0] <= b)
    return max(0, min(960, y0[len(y0) // 2] - 40))


GROUPS = sorted({group(i) for i in range(len(SPLITS))})
GROUP_CY = {g: crop_y(*g) for g in GROUPS}


def in_split(t):
    return next((s for s in SPLITS if s[1] <= t < s[2]), None)


def face_bottom(a, b):
    ys = [f[4] for f in FACE if a - 0.1 <= f[0] <= b + 0.1]
    return max(ys) if ys else 1405


# ---------------- panels: HTML + auto SFX ----------------
def bg(p, default="plum"):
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
        nocap.append((a - 0.07, b)); boxes.append((a, b, 120, 1450, 960, 1690, "cta"))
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
ZONE_BOTTOM = 1440  # floats live between the chin and the caption band (captions start at >= 1460)
FLOAT_VIDS = []     # (id, src, start, dur, w, h) cut by assets()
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


def floats(sfx):
    html, nocap, boxes, cfg = "", [], [], []
    for f in B.get("floats", []):
        fid, t, a, b = f["id"], f["type"], f["from"], f["to"]
        top, zh = zone(a, b)
        if zh < 420 and t != "lens":  # presenter sits low / leans in (IMG_4421, IMG_4463): float takes the caption band too
            zh = UI_BOTTOM - 40 - top; nocap.append((a - 0.05, b))
        c = dict(f)
        sec = lambda inner, tr=7: (f'  <section id="{fid}" class="clip float" data-start="{a:.3f}" data-duration="{b - a:.3f}" '
                                   f'data-track-index="{tr}">{inner}</section>\n')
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
                r = round(D / 2); cx, cy = round(c["track"][0][1]), round(c["track"][0][2])
                c.update(cx=cx, cy=cy, r=r)
                pic = f'<div class="lens-pic" style="background:url(assets/{fid}.jpg) center/cover"></div>'
            else:
                html += (f'  <video id="{fid}-v" class="clip lensv" src="assets/base.mp4" muted playsinline data-start="{a:.3f}" '
                         f'data-media-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="4" '
                         f'style="transform-origin:{cx}px {cy}px;transform:scale({z});clip-path:circle(0px at {cx}px {cy}px)"></video>\n')
            html += sec(f'<div class="lens-ring o0" style="left:{cx - r}px;top:{cy - r}px;width:{2 * r}px;height:{2 * r}px">{pic}</div>', 5)
            sfx.append(("pop", f["at"] + 0.02, -9))
        elif t == "word":  # big two-tone word (gradient + gold line), replaces the caption while up
            size = fit_w(f["word"], "E", f.get("size", 150), 980)
            pre = f'<div class="fw-pre o0" style="font-size:{fit_w(f["pre"]["text"], "E", 60, 980)}px">{f["pre"]["text"]}</div>' if f.get("pre") else ""
            sub = f'<div class="fw-sub o0" style="font-size:{fit_w(f["sub"]["text"], "E", 60, 980)}px">{f["sub"]["text"]}</div>' if f.get("sub") else ""
            html += sec(f'<div class="fw" style="top:{top}px;height:{zh}px">{pre}<div class="fw-word o0" style="font-size:{size}px">{f["word"]}</div>{sub}</div>')
            nocap.append((a - 0.05, b)); boxes.append((a, b, 40, top, 1040, top + zh, f["word"]))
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
            sizes = [fit_w(it["text"], "E", it.get("size", 80), 900) for it in f["items"]]
            hs = [s * 1.25 + 30 for s in sizes]
            y = top + max(0, (zh - sum(hs) - 18 * (len(hs) - 1)) / 2)
            inner = ""
            for it, s, hh in zip(f["items"], sizes, hs):
                inner += f'<div class="bx s-{it.get("style", "plum")} o0" style="top:{y:.0f}px"><span class="box" style="font-size:{s}px">{it["text"]}</span></div>'
                sfx.append(("stamp", it["at"] + 0.12, -7) if it.get("style") == "red" else ("pop", it["at"] + 0.03, -9))
                y += hh + 18
            html += sec(inner)
            nocap.append((a - 0.05, b)); boxes.append((a, b, 60, top, 1020, y, "boxes"))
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
            boxes.append((f["title_at"], b, 110, y, 970, y + h, "bf")); nocap.append((f["title_at"] - 0.05, b))  # card already says it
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
        b = min([b] + [s for s, e in nocap if a < s < b])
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
            while top + h > UI_BOTTOM and size > 44:
                size -= 4; h = size * 1.3
            y = top + h / 2
        caps.append({"style": st, "a": round(a, 3), "b": round(b, 3), "y": round(y), "h": round(h), "size": size, "text": txt,
                     "w": round(tw(txt, "L1" if st == "L1" else "E", size)),
                     "words": [{"t": round(x["start"], 3), "s": norm(x["text"]) + ("?" if x["text"].endswith("?") else "")} for x in grp]})
    return caps


def face_check(boxes):
    bad = []
    for a, b, x0, y0, x1, y1, label in boxes:
        for t, fx0, fy0, fx1, fy1 in FACE:
            if not a <= t < b:
                continue
            sp = in_split(t)
            if sp:
                cy = GROUP_CY[group(SPLITS.index(sp))]; fy0, fy1 = max(960, fy0 - cy + 960), fy1 - cy + 960
            if x0 < fx1 and fx0 < x1 and y0 < fy1 and fy0 < y1:
                bad.append({"t": t, "what": label}); break
        if y1 > UI_BOTTOM + 1:
            bad.append({"t": a, "what": label, "issue": "IG UI zone"})
    return bad


# ---------------- assets ----------------
def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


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
            src = BROLL_DIR / p["broll"] if not Path(p["broll"]).is_absolute() else Path(p["broll"])
            jobs.append(subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-ss", f"{p.get('broll_in', 0)}", "-i", str(src), "-t", f"{b - a + 0.2:.3f}", "-an",
                 "-vf", "scale=1080:1000:force_original_aspect_ratio=increase,crop=1080:1000,fps=30,setsar=1",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(out)]))
    for fid, src, start, dur, w, h in FLOAT_VIDS:
        jobs.append(subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-ss", f"{start}", "-i", str(src), "-t", f"{dur + 0.2:.3f}", "-an",
             "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=30,setsar=1",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(hf / f"assets/{fid}.mp4")]))
    if any(j.wait() for j in jobs):  # B-roll cuts run in parallel
        raise SystemExit("B-roll extraction failed")


def main():
    sfx, big, body, panels_js = list(B.get("sfx", [])), {}, "", []
    for pid, a, b, p in SPLITS:
        if p.get("broll"):
            body += (f'  <video id="br-{pid}" class="clip broll" src="assets/br-{pid}.mp4" muted playsinline '
                     f'data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="1"></video>\n')
        body += (f'  <section id="{pid}" class="clip panel" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="2">'
                 f'{panel(p, sfx, big.setdefault(pid, []))}</section>\n')
        panels_js.append({"id": pid, "type": p["type"], "a": a, "b": b, "cfg": panel_cfg(p)})
    lhtml, nocap, lboxes = lower(sfx)
    fhtml, fnocap, fboxes, fcfg = floats(sfx)
    body += lhtml + fhtml
    caps = captions(nocap + fnocap, big)
    boxes = [(c["a"], c["b"], 540 - c["w"] / 2 - 10, c["y"] - c["h"] / 2, 540 + c["w"] / 2 + 10, c["y"] + c["h"] / 2, c["text"]) for c in caps]
    lboxes += fboxes
    bad = face_check(boxes + lboxes)
    (EDIT / "verify").mkdir(exist_ok=True)
    json.dump({"captions": len(caps), "violations": bad}, open(EDIT / "verify/face_check.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if bad:
        raise SystemExit(f"FACE OVERLAP: {bad[:4]}")
    data = {"groups": [{"a": a, "b": b, "cy": GROUP_CY[(a, b)]} for a, b in GROUPS], "panels": panels_js,
            "lower": {k: v for k, v in B.get("lower", {}).items()}, "caps": caps, "floats": fcfg, "checklist": B.get("checklist"), "karaoke": B.get("karaoke")}
    html = (SKILL / "scripts/engine.html").read_text(encoding="utf-8")
    html = html.replace("__TOTAL__", f"{TOTAL:.3f}").replace("__BODY__", body).replace("__DATA__", json.dumps(data, ensure_ascii=False))
    assets()
    (EDIT / "hf/index.html").write_text(html, encoding="utf-8")
    json.dump(sorted(sfx, key=lambda s: s[1]), open(EDIT / "sfx_cues.json", "w"), indent=0)
    json.dump([(a, b) for _, a, b, _ in SPLITS], open(EDIT / "splits.json", "w"))
    json.dump({k: B[k] for k in ("act2", "music_a", "music_b") if k in B}, open(EDIT / "mix.json", "w"))
    print(f"ok: {len(caps)} captions, {len(SPLITS)} panels, {len(sfx)} sfx, 0 face overlaps ({len(boxes) + len(lboxes)} boxes)")


if __name__ == "__main__":
    main()
