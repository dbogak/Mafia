import random, sys
from multiprocessing import Pool
# simplified model: roles act as in the rules, the table votes with a mild skill (weight K on real criminals)
def play(cfg, K, rng):
    maf, yak, man, suic, sp = cfg["maf"], cfg["yak"], cfg["man"], cfg["other"], cfg["sp"]
    n = cfg["n"]; roles = ["don"] + ["maf"] * (maf - 1) + (["boss"] + ["yak"] * (yak - 1) if yak else []) + ["maniac"] * man + ["solo"] * suic + list(sp)
    if cfg.get("two"): roles[roles.index("maf")] = "two"
    roles += ["town"] * (n - len(roles)); team = {}
    for i, r in enumerate(roles): team[i] = "M" if r in ("don", "maf", "two") else "Y" if r in ("boss", "yak") else "X" if r == "maniac" else "S" if r == "solo" else "T"
    alive = set(range(n)); crim = lambda i: team[i] in "MYX"; at = lambda r: next((i for i in alive if roles[i] == r), None)
    known, clean, found, exposed, bullets, last, lastL = set(), set(), None, False, 2, None, None
    joined = not cfg.get("two"); night = 0
    def winner():
        c = {t: sum(team[i] == t for i in alive) for t in "MYXTS"}; a = len(alive)
        if not a: return "draw"
        if c["X"] and a <= 2: return "X"
        if not (c["M"] or c["Y"] or c["X"]): return "T"
        if c["M"] and c["Y"] and a == 2: return "draw"
        if not c["X"]:
            if not c["Y"] and c["M"] * 2 >= a: return "M"
            if not c["M"] and c["Y"] * 2 >= a: return "Y"
    while True:
        night += 1; al = list(alive); block = None; L = at("lover")
        if L is not None:
            block = rng.choice([i for i in al if i not in (L, lastL)] or [None]); lastL = block
        com = at("com"); com = com if com is not None else at("serg")
        hits = []
        def clan(t, hidden=()):
            m = [i for i in al if team[i] == t and i not in hidden]
            if not m or rng.choice(m) == block: return
            tg = [i for i in al if i not in m]
            if not tg: return
            hits.append(found if t == "M" and found in alive and found not in m else com if exposed and com in tg and rng.random() < .7 else rng.choice(tg))
        two = at("two")
        clan("M", () if joined or all(team[i] != "M" or i == two for i in al) else (two,)); clan("Y")
        X = at("maniac")
        if X is not None and X != block: hits.append(rng.choice([i for i in al if i != X]))
        if two is not None and not joined and two != block and team[rng.choice([i for i in al if i != two])] == "M": joined = True
        d = at("don")
        if d is not None and d != block and found is None:
            g = rng.choice([i for i in al if team[i] != "M"] or [None])
            if g is not None and g == at("com"): found = g
        if com is not None and com != block:
            c = [i for i in al if i != com and i not in known | clean]
            if c:
                g = rng.choice(c); hide = roles[g] == "two" and not joined
                (known if crim(g) and not hide else clean).add(g)
        s = at("sheriff")
        if s is not None and s != block and night > 1 and bullets and rng.random() < .5:
            c = [i for i in al if i != s]; hits.append(rng.choices(c, [K if crim(i) else 1 for i in c])[0]); bullets -= 1
        doc, saved = at("doc"), None
        if doc is not None and doc != block:
            c = [i for i in al if i != last]; saved = com if exposed and com in c and rng.random() < .8 else rng.choice(c); last = saved
        for h in set(hits):
            if h != saved: alive.discard(h)
        w = winner()
        if w: return w
        al = list(alive); k = [i for i in known if i in alive]
        comalive = any(roles[i] in ("com", "serg") for i in al)
        if k and comalive and rng.random() < .75: v = rng.choice(k); exposed = True
        else: v = rng.choices(al, [K if crim(i) else .5 if i in clean and comalive else 1 for i in al])[0]
        alive.discard(v); w = winner()
        if w: return w
def mk(n, maf, yak=0, man=0, other=0, sp="", two=0): return dict(n=n, maf=maf, yak=yak, man=man, other=other, sp=sp.split(), two=two)
def run(a):
    name, cfg, K, N = a; rng = random.Random(7); r = {}
    for _ in range(N):
        w = play(cfg, K, rng); r[w] = r.get(w, 0) + 1
    return name, {k: round(100 * v / N) for k, v in sorted(r.items())}
C2, C3, C4, C5 = "com doc", "com doc lover", "com doc lover serg", "com doc lover serg sheriff"
# setups from RULES.md: players -> (mafia, yakuza, maniac, other loner, special town roles)
STANDARD = {6: (2, 0, 0, 0, C2), 7: (2, 0, 0, 0, C2), 8: (2, 0, 0, 0, C2), 9: (2, 0, 0, 0, C2), 10: (3, 0, 0, 0, C2), 11: (3, 0, 0, 0, C3),
            12: (3, 0, 1, 0, C4), 13: (3, 0, 1, 0, C4), 14: (4, 0, 1, 0, C5), 15: (4, 0, 1, 0, C5), 16: (4, 0, 1, 1, C5),
            17: (5, 0, 1, 1, C5), 18: (5, 0, 1, 1, C5), 19: (5, 0, 1, 1, C5), 20: (6, 0, 1, 1, C5)}
CLANS = {15: (3, 2, 0, 0, C5), 16: (3, 2, 0, 0, C5), 17: (4, 2, 0, 0, C5), 18: (4, 2, 0, 0, C5), 19: (4, 2, 0, 0, C5), 20: (4, 2, 1, 0, C5)}
if __name__ == "__main__":
    jobs = [(f"{name} {n}", mk(n, *cfg, two=int(name == "standard" and n == 20)), 2.5, 6000)
            for name, table in (("standard", STANDARD), ("clans", CLANS)) for n, cfg in table.items()]
    with Pool(8) as p:
        for x in p.map(run, jobs, chunksize=1): print(*x)
