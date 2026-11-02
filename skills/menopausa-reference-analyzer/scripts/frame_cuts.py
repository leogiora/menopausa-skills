# Hard-cut candidates from frame-difference series ("t:diff t:diff ...").
# ponytail: mean-abs-diff on 36x64 gray at 0.1s steps; misses dissolves and
# punch-ins that keep the same framing. Upgrade: PySceneDetect on team exports.
# Usage: python frame_cuts.py <id>.json [...]   (no args = self-check)
import json, statistics, sys


def find_cuts(d):
    vals = [v for _, v in d]
    cuts = []
    for i, (t, v) in enumerate(d):
        win = vals[max(0, i - 15): i] + vals[i + 1: i + 16]
        base = statistics.median(win) if win else 0
        if v >= max(18, base * 3) and v == max(vals[max(0, i - 2): i + 3]):
            cuts.append(round(t, 2))
    return cuts


if len(sys.argv) == 1:
    series = [(i / 10, 5.0) for i in range(100)]
    series[42] = (4.2, 60.0)
    assert find_cuts(series) == [4.2], find_cuts(series)
    print("self-check ok")

for path in sys.argv[1:]:
    rep = json.load(open(path, encoding="utf-8"))
    d = [(float(a), float(b)) for a, b in (x.split(":") for x in rep["diffs"].split())]
    if not d:
        print(rep["id"], "no diffs"); continue
    vals = [v for _, v in d]
    cuts = find_cuts(d)
    dur = rep["meta"]["dur"]
    edges = [0] + cuts + [dur]
    shots = [round(b - a, 2) for a, b in zip(edges, edges[1:])]
    print(json.dumps({"id": rep["id"], "dur": round(dur, 1), "median_diff": statistics.median(vals),
                      "cuts": cuts, "n_shots": len(shots),
                      "shot_median": statistics.median(shots), "shot_min": min(shots), "shot_max": max(shots),
                      "cuts_per_10s": round(len(cuts) / dur * 10, 2)}))
