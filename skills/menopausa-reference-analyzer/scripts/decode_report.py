# Decode a persisted javascript_tool result: either a bare dataURL or a JSON
# report {id, meta, diffs, img}. Writes <out_dir>/<id>_sheet.jpg and <id>.json.
import base64, json, os, sys

raw = open(sys.argv[1], encoding="utf-8").read()
try:
    txt = "".join(p["text"] for p in json.loads(raw))
except Exception:
    txt = raw
txt = txt.split("\n\n(captured at origin")[0].strip()
if txt.startswith('"'):
    txt = json.loads(txt)
out = sys.argv[2]
if txt.lstrip().startswith("{"):
    rep = json.loads(txt)
    img = rep.pop("img")
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, rep["id"] + "_sheet.jpg"), "wb").write(base64.b64decode(img.split(",", 1)[1]))
    json.dump(rep, open(os.path.join(out, rep["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("ok", rep["id"], rep.get("meta", {}).get("dur"))
else:
    open(out, "wb").write(base64.b64decode(txt.split(",", 1)[1]))
    print("ok", out)
