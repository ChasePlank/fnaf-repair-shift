"""Offline check of the Chapter 7 room data (game/ruin.rpy between BEGIN DATA and END DATA)."""
import re, math, sys
src = open("game/ruin.rpy").read()
body = src.split("## ---- BEGIN DATA")[1].split("\n", 1)[1].split("## ---- END DATA")[0]
body = "\n".join(l[4:] if l.startswith("    ") else l for l in body.split("\n"))
ns = {}
exec(body, ns)
R, B, SAFE, ALC = dict(ns["RUIN_ROOMS"]), ns["RUIN_BORDER"], ns["RUIN_SAFE"], ns["RUIN_ALC"]
R["pit"] = ns["RUIN_FINALE"]
def hit(x, y, h, r):
    return x + h > r[0] and x - h < r[0] + r[2] and y + h > r[1] and y - h < r[1] + r[3]
bad = 0
def err(*a):
    global bad; bad += 1; print("BAD", *a)
for name, d in R.items():
    walls = B + d["blocks"] + ([] if name == "pit" else [SAFE])
    solid = walls + ([ALC] if name == "bowl" else [])
    pts = [("lore " + l[0], l[1], l[2]) for l in d["lore"]] + [("part " + p[0], p[1], p[2]) for p in d["parts"]]
    pts += [("gen", x, y) for x, y in d.get("gens", [])] + [("sign", x, y) for x, y in d.get("signs", [])]
    if name == "pit":
        pts += [("fuse",) + tuple(d["fuse"]), ("window",) + tuple(d["window"])]
    for n, x, y in pts:
        for w in solid + ([ALC] if name != "bowl" and "alc" not in d else []):
            if hit(x, y, 30, w): err(name, n, "overlaps", w)
        if hit(x, y, 20, ns["RUIN_EXIT"]): err(name, n, "on exit")
    # reachability: flood fill on a 20px grid with a 22px player radius
    G = 20
    seen = set(); st = [(ns["RUIN_EXIT"][0] // G + 3, ns["RUIN_EXIT"][1] // G + 3)] if False else []
    start = None
    for gx in range(2, 94):
        for gy in range(2, 52):
            if not any(hit(gx*G, gy*G, 22, w) for w in solid) and start is None and 100 < gx*G < 400 and 600 < gy*G < 1000:
                start = (gx, gy)
    if start is None:
        err(name, "no free start tile")
    else:
        st = [start]; seen = {start}
        while st:
            cx, cy = st.pop()
            for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                n = (cx+dx, cy+dy)
                if n in seen or not (1 <= n[0] < 95 and 1 <= n[1] < 54): continue
                if any(hit(n[0]*G, n[1]*G, 22, w) for w in solid): continue
                seen.add(n); st.append(n)
        for n, x, y in pts:
            if not any(abs(gx*G-x) <= 40 and abs(gy*G-y) <= 40 for gx, gy in seen):
                err(name, n, "unreachable")
    for h in d["hides"]:
        for w in B[:0] + d["blocks"] + [SAFE, ALC]:
            if (h[0] < w[0]+w[2] and h[0]+h[2] > w[0] and h[1] < w[1]+w[3] and h[1]+h[3] > w[1]): err(name, "hide overlaps", h, w)
    for (k, ring, st, step) in d["foes"]:
        pts_r = ns["RING_A"] if ring == "A" else ns["RING_B"]
        for i in range(4):
            a, b = pts_r[i], pts_r[(i + 1) % 4]
            for t in range(0, 101, 5):
                x = a[0] + (b[0]-a[0]) * t / 100.0; y = a[1] + (b[1]-a[1]) * t / 100.0
                for w in walls:
                    if hit(x, y, 24 + 22, w): err(name, k, "ring too close to", w, (int(x), int(y)))
print("rooms", len(R), "problems", bad)
sys.exit(1 if bad else 0)
