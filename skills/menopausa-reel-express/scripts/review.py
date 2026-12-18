"""Review panel for a delivered reel: player + timeline of every element + notes pinned to a second.

  python review.py <projeto>/edit [port]     -> http://localhost:8765

Reads what the build already wrote (hf/index.html, beats.json, data.json, sfx_cues.json). Notes go to edit/review_notes.json,
which is what Claude reads on the next turn.
"""
import json, re, subprocess, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

EDIT = Path(sys.argv[1]).resolve()
PORT = int(sys.argv[2]) if len(sys.argv) > 2 else 8765
PAGE = Path(__file__).with_name("review.html")
NOTES = EDIT / "review_notes.json"
THUMBS = EDIT / "review_thumbs"


def video():
    return next(p for p in (EDIT / "final_mobile.mp4", EDIT / "final.mp4") if p.exists())


def label(f):
    t = f.get("type")
    if t == "boxes":
        return " / ".join(i["text"] for i in f["items"])
    if t == "trio":
        return " · ".join(i["label"] for i in f["items"])
    for k in ("text", "word", "title"):
        v = f.get(k)
        if v:
            return v["text"] if isinstance(v, dict) else v
    return f.get("sub", {}).get("text", f["id"])


def data():
    html = (EDIT / "hf/index.html").read_text(encoding="utf8")
    beats = {f["id"]: f for f in json.loads((EDIT / "beats.json").read_text(encoding="utf8"))["floats"]}
    d = json.loads((EDIT / "data.json").read_text(encoding="utf8"))
    caps = json.loads(re.search(r"const DATA = (\{.*?\});\n", html, re.S).group(1))["caps"]
    items = []
    for m in re.finditer(r'<section id="([^"]+)" class="clip (\w+)[^"]*" data-start="([\d.]+)" data-duration="([\d.]+)"', html):
        fid, kind, a, dur = m.group(1), m.group(2), float(m.group(3)), float(m.group(4))
        f = beats.get(fid, {"id": fid, "type": kind})
        items.append({"id": fid, "type": f.get("type", kind), "lane": "depth" if kind == "depth" else "float",
                      "a": a, "b": a + dur, "label": label(f)})
    sfx = json.loads((EDIT / "sfx_cues.json").read_text(encoding="utf8")) if (EDIT / "sfx_cues.json").exists() else []
    spans = [(c["a"], c["b"]) for c in caps]
    nocap = [w for w in d["words"] if not any(a - 0.02 <= w["start"] <= b for a, b in spans)]
    return {"name": EDIT.parent.name, "duration": float(re.search(r'data-duration="([\d.]+)"', html).group(1)),
            "items": items, "caps": [{"a": c["a"], "b": c["b"], "text": c["text"], "style": c["style"]} for c in caps],
            "nocap": [{"t": w["start"], "text": w["text"]} for w in nocap],
            "words": [{"t": w["start"], "text": w["text"]} for w in d["words"]],
            "cuts": d["cuts_out"], "sfx": [{"t": s[1], "name": s[0]} for s in sfx],
            "notes": json.loads(NOTES.read_text(encoding="utf8")) if NOTES.exists() else []}


def thumb(fid):
    THUMBS.mkdir(exist_ok=True)
    out = THUMBS / f"{fid}.jpg"
    if not out.exists() or out.stat().st_mtime < video().stat().st_mtime:
        it = next(i for i in data()["items"] if i["id"] == fid)
        t = min(it["a"] + 1.2, (it["a"] + it["b"]) / 2)  # after the entrance settles
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(video()), "-frames:v", "1",
                        "-vf", "scale=216:-2", "-q:v", "4", str(out)], check=True)
    return out


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send(self, body, ctype, code=200, extra=()):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in extra:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            return self.send(PAGE.read_bytes(), "text/html; charset=utf-8")
        if p == "/data":
            return self.send(json.dumps(data(), ensure_ascii=False).encode(), "application/json")
        if p.startswith("/thumb/"):
            return self.send(thumb(p[7:-4]).read_bytes(), "image/jpeg")
        if p == "/video":  # Range support, or the player can't seek
            v = video(); size = v.stat().st_size
            m = re.match(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
            a = int(m.group(1)) if m else 0
            b = min(int(m.group(2)) if m and m.group(2) else size - 1, a + 8_000_000 if m else size, size - 1)
            with open(v, "rb") as fh:
                fh.seek(a); body = fh.read(b - a + 1)
            return self.send(body, "video/mp4", 206 if m else 200,
                             [("Accept-Ranges", "bytes")] + ([("Content-Range", f"bytes {a}-{b}/{size}")] if m else []))
        self.send(b"", "text/plain", 404)

    def do_POST(self):
        if self.path == "/notes":
            notes = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            NOTES.write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding="utf8")
            return self.send(b"{}", "application/json")
        self.send(b"", "text/plain", 404)


if __name__ == "__main__":
    print(f"review: http://localhost:{PORT}  ({EDIT})", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
