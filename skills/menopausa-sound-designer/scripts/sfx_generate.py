"""ElevenLabs sound-effect generation with cache + per-project budget.

python sfx_generate.py --prompt "..." --duration 0.8 --out <proj>/edit/sfx/x.mp3 --library <brand>/audio-library.json
python sfx_generate.py --selftest

Cache: <brand>/sfx-cache/<sha256>.mp3. A repeated prompt/params never calls the API again.
Key: ELEVENLABS_API_KEY (never printed).
"""
import argparse, hashlib, json, os, shutil, sys, urllib.error, urllib.request
from datetime import date

API = "https://api.elevenlabs.io/v1/sound-generation"


def cache_key(prompt, duration, influence):
    return hashlib.sha256(json.dumps([prompt.strip().lower(), duration, influence]).encode()).hexdigest()[:16]


def used_in_project(lib, project):
    return sum(1 for g in lib["generated_cache"] if g.get("project") == project and not g.get("cache_hit"))


def generate(prompt, duration, influence):
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("ELEVENLABS_API_KEY ausente no ambiente.")
    body = {"text": prompt, "prompt_influence": influence}
    if duration:
        body["duration_seconds"] = duration
    req = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST",
                                 headers={"xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs HTTP {e.code}: {e.read()[:300].decode(errors='replace')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt"); ap.add_argument("--duration", type=float)
    ap.add_argument("--influence", type=float, default=0.5)
    ap.add_argument("--out"); ap.add_argument("--library")
    ap.add_argument("--project", help="defaults to the folder that contains edit/")
    ap.add_argument("--allow-over-budget", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        assert cache_key("Soft whoosh ", 0.8, 0.5) == cache_key("soft whoosh", 0.8, 0.5)
        assert cache_key("soft whoosh", 0.8, 0.5) != cache_key("soft whoosh", 1.0, 0.5)
        lib = {"generated_cache": [{"project": "p"}, {"project": "p", "cache_hit": True}, {"project": "q"}]}
        assert used_in_project(lib, "p") == 1
        print("self-check ok"); return

    lib = json.load(open(a.library, encoding="utf-8"))
    project = a.project or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(a.out))))
    k = cache_key(a.prompt, a.duration, a.influence)
    cache_dir = os.path.join(os.path.dirname(os.path.abspath(a.library)), "sfx-cache")
    cached = os.path.join(cache_dir, k + ".mp3")
    hit = os.path.exists(cached)
    if not hit:
        limit = lib["budget"]["elevenlabs_sfx_max_generations_per_project"]
        if used_in_project(lib, project) >= limit and not a.allow_over_budget:
            sys.exit(f"Orçamento do projeto atingido ({limit} gerações). Peça autorização e use --allow-over-budget.")
        os.makedirs(cache_dir, exist_ok=True)
        open(cached, "wb").write(generate(a.prompt, a.duration, a.influence))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    shutil.copyfile(cached, a.out)
    lib["generated_cache"].append({"hash": k, "prompt": a.prompt, "duration_s": a.duration, "prompt_influence": a.influence,
                                   "cache_file": os.path.relpath(cached, os.path.dirname(os.path.abspath(a.library))),
                                   "out": a.out, "project": project, "date": date.today().isoformat(),
                                   "cache_hit": hit, "approval": "nao_avaliado"})
    json.dump(lib, open(a.library, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(("cache hit " if hit else "generated ") + a.out)


if __name__ == "__main__":
    main()
