"""Design tool: the exact numbers of every mode, and an optimiser for pay tables.

    uv run python games/keno_chain/design_tables.py --check [mode ...]      the tables in use, with their numbers
    uv run python games/keno_chain/design_tables.py --optimise [mode ...]   look for tables that meet TARGETS

Everything is exact: a mode's rounds are enumerated (game_calculations) and grouped by
(hits, streak multiplier x lucky multiplier). A mode's table of those is kept in
library/design_cache. The bonus levels (five draws with a carried chain, math v4) are only
reported here, from bonus_calculations; their tables are tried with design/try_v4.py.

--optimise anneals a pay table on the tidy grid (0.1 under 10, 0.5 under 30, 1 under 100, 5 under
1000, then 50) towards a mode's targets: the standard deviation aimed at, the least share of
rounds that win their cost back, and a ceiling on wins below the cost. Hard limits: RTP inside
the window, at least 15% of rounds win, the top win is reached more often than 1 round in 9
million, every extra hit pays at least 1.15 times more (the two top values of a 10-number table
may be equal) and at most `jump` times more. It tries each top win listed for the mode and keeps
the highest that meets the targets. Paste a result into rules.py (PAY_TABLES, MODE_CAP); nothing
here is read at run time.
"""

import math
import os
import pickle
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules as R  # noqa: E402
from game_calculations import mode_classes  # noqa: E402

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library", "design_cache")
# What a player should feel in each level, as numbers the optimiser must meet (user, 2026-11-30:
# the levels and the bonus modes must feel different, not only differ in their top win).
#   Calm: most rounds win something. Bold: a third to a half win, and about a quarter win their
#   cost back. Wild: wins are rarer and worth having. Yolo: nearly everything is kept for the
#   top; most wins are crumbs.
# level -> size -> (first number of hits that pays, std aimed at, least and most share of rounds
# that win their cost back, top wins to try)
TARGETS = {
    "calm": {4: (1, 1.9, 0.33, 1, [150, 200]), 6: (1, 2.2, 0.30, 1, [300, 400, 500]),
             8: (2, 2.6, 0.30, 1, [500, 750]), 10: (2, 3.0, 0.30, 1, [750, 1000])},
    "bold": {4: (2, 4, 0.25, 1, [500, 750]), 6: (2, 5.5, 0.25, 1, [1500, 2000, 2500]),
             8: (3, 7, 0.24, 1, [3000, 4000]), 10: (3, 8.5, 0.22, 1, [4000, 5000])},
    "wild": {4: (2, 8, 0.12, 0.16, [1000, 1250, 1500]), 6: (2, 13, 0.10, 0.16, [5000, 7500]),
             8: (3, 19, 0.12, 0.16, [12500, 15000]), 10: (4, 25, 0.15, 1, [20000, 25000])},
    "yolo": {4: (2, 13, 0, 0.08, [2000, 2500]), 6: (3, 30, 0, 0.14, [15000, 20000]),
              8: (3, 45, 0, 0.07, [40000, 50000]), 10: (4, 54, 0, 0.08, [40000, 50000])},
}
FLOOR = {"calm": 0.3, "bold": 0.3, "wild": 0.2, "yolo": 0.2}


def mode_table(level: str, picks: int) -> dict:
    """{(hits, streak multiplier x lucky multiplier): probability}. The four risk levels share it."""
    base = level if level in R.SOFT_LEVELS else "calm"
    path = os.path.join(CACHE, f"{base}_{picks}.pkl")
    if os.path.exists(path):
        with open(path, "rb") as f:
            return pickle.load(f)
    classes, _ = mode_classes(picks, R.LEVEL_DRAWS[base], R.kilau_options(base), base in R.SOFT_LEVELS,
                              R.MAX_EXTRA, R.LUCKY_VALUES, R.BOARD)
    total = sum(classes.values())
    table = {}
    for (_, hits, run, values), weight in classes.items():
        ladder = R.STREAK_MULTIPLIER[min(run, R.TOP_STREAK)] if hits else 1
        lucky = sum(values) if values and hits else 1
        table[(hits, ladder * lucky)] = table.get((hits, ladder * lucky), 0) + weight / total
    os.makedirs(CACHE, exist_ok=True)
    with open(path, "wb") as f:
        pickle.dump(table, f)
    return table


RARE=1/9_000_000
class Mode:
    def __init__(s,base,picks,cost):
        t=mode_table(base,picks); s.picks=picks; s.cost=cost
        s.h=np.array([k[0] for k in t]); s.m=np.array([k[1] for k in t],float); s.p=np.array(list(t.values()))
    def stats(s,pay,cap):
        w=np.minimum(cap,np.round(np.asarray(pay)[s.h]*s.m,2)); c=s.cost
        rtp=float((w*s.p).sum())/c
        return dict(rtp=rtp,std=float((s.p*(w/c-rtp)**2).sum())**.5,hit=float(s.p[w>0].sum()),back=float(s.p[w>=c].sum()),
                    top=float(w.max()),top_p=float(s.p[w>=cap].sum()),ldw=float(s.p[(w>0)&(w<c)].sum()))
def grid(x): return 0.1 if x<10 else 0.5 if x<30 else 1 if x<100 else 5 if x<1000 else 50
def snap(x):
    g=grid(x); return round(round(x/g)*g,1)
def valid(pay,T):
    paying=[v for v in pay if v>0]
    if not paying or paying[0]<T['floor']-1e-9: return False
    i0=pay.index(paying[0])
    if 'first_hit' in T and i0!=T['first_hit']: return False
    if any(v==0 for v in pay[i0:]): return False
    for k,(a,b) in enumerate(zip(paying,paying[1:])):
        last=k==len(paying)-2
        if b<a or b>a*T.get('jump',9): return False
        if b<a*1.15 and not (last and T.get('flat_top')): return False
    return True
def loss(s,T,cap):
    if s['hit']<T['hit'] or s['top_p']<RARE or not 0.9652<=s['rtp']<0.9668: return 1e3+abs(s['rtp']-0.966)*1e3+max(0,T['hit']-s['hit'])*100+(0 if s['top_p']>=RARE else 5)
    return 6*((s['std']-T['std'])/T['std'])**2+60*max(0,T['back']-s['back'])**2+60*max(0,s['back']-T.get('back_max',1))**2+4*max(0,s['ldw']-T.get('ldw',1))**2
def anneal(M,T,cap,start,iters,seed):
    rnd=random.Random(seed); pay=start[:]; cur=loss(M.stats(pay,cap),T,cap) if valid(pay,T) else 1e6; best=(cur,pay[:])
    for i in range(iters):
        temp=0.03*(1-i/iters)+1e-4; q=pay[:]
        if rnd.random()<0.25:
            r=M.stats(q,cap)['rtp']
            if r>0: q=[snap(v*0.966/r) if v>0 else 0 for v in q]
        n=1 if rnd.random()<0.7 else 2
        for _ in range(n):
            h=rnd.randrange(1,M.picks+1)
            if q[h]==0:
                if 'first_hit' not in T and (h==M.picks or q[h+1]>0): q[h]=T['floor']
            else:
                q[h]=snap(q[h]+rnd.choice([-4,-2,-1,1,2,4])*grid(q[h]))
                if q[h]<T['floor']: q[h]=T['floor'] if 'first_hit' in T else (0 if (h==1 or q[h-1]==0) else T['floor'])
        if not valid(q,T): continue
        l2=loss(M.stats(q,cap),T,cap)
        if l2<cur or rnd.random()<math.exp(-(l2-cur)/temp):
            pay,cur=q,l2
            if l2<best[0]: best=(l2,q[:])
    return best
def starts(M,T,cap):
    out=[]
    for h0 in ([T['first_hit']] if 'first_hit' in T else range(1,min(M.picks,5)+1)):
        for r in (1.3,1.6,2,2.6,3.5,5,7):
            raw=[0 if h<h0 else r**(h-h0) for h in range(M.picks+1)]; lo,hi=1e-4,1e7
            for _ in range(50):
                mid=(lo*hi)**.5
                if M.stats([x*mid for x in raw],cap)['rtp']<0.966: lo=mid
                else: hi=mid
            st=[max(T['floor'],snap(x*lo)) if x>0 else 0 for x in raw]
            if M.stats(st,cap)['hit']>=T['hit']: out.append(st)
    return out
def solve(base,picks,cost,T,caps,iters=7000,extra_starts=()):
    M=Mode(base,picks,cost); res=[]
    for cap in caps:
        best=None
        for st in list(extra_starts)+starts(M,T,cap):
            for seed in (1,2,3):
                b=anneal(M,T,cap,st,iters,seed)
                if best is None or b[0]<best[0]: best=b
        res.append((best[0],cap,best[1],M.stats(best[1],cap)))
    return res


def describe(s: dict) -> str:
    return (f"rtp {100 * s['rtp']:.3f}% std {s['std']:.2f} wins {100 * s['hit']:.1f}% wins back cost {100 * s['back']:.1f}% "
            f"below cost {100 * s['ldw']:.1f}% top 1 in {1 / max(s['top_p'], 1e-30):,.0f}")


if __name__ == "__main__":
    args = sys.argv[1:]
    names = [a for a in args if not a.startswith("--")]
    for level in R.LEVELS:
        for picks in R.LEVEL_PICKS[level]:
            name = f"{level}_{picks}"
            if names and name not in names and level not in names:
                continue
            if level in R.BONUS_LEVELS:
                # five draws with a carried chain: bonus_calculations; tables are tried with design/try_v4.py
                from bonus_calculations import Bonus
                b = Bonus(level, picks, keep_layers=False).stats()
                print(f"{name:12s} {R.PAY_TABLES[level][picks]} top win {R.MODE_CAP[name]}\n             rtp {100 * b['rtp']:.3f}% std {b['std']:.2f} "
                      f"wins {100 * b['hit']:.1f}% wins back cost {100 * b['back']:.1f}% median {b['median']:.2f}x top 1 in {1 / b['top_p']:,.0f}", flush=True)
                continue
            first, std, back, back_most, caps = TARGETS[level][picks]
            cost = R.LEVEL_COST[level]
            if "--optimise" in args:
                T = {"std": std, "back": back, "back_max": back_most, "first_hit": first, "floor": FLOOR[level], "hit": 0.15, "flat_top": picks == 10,
                     "jump": 45 if level == "yolo" else 9, "ldw": 0.37}
                results = solve(level, picks, cost, T, caps)
                met = [r for r in results if r[0] < 0.12]
                _, cap, pay, s = max(met, key=lambda r: r[1]) if met else min(results, key=lambda r: r[0])
            else:
                pay, cap = R.PAY_TABLES[level][picks], R.MODE_CAP[name]
                s = Mode(level, picks, cost).stats(pay, cap)
            print(f"{name:12s} {pay} top win {cap}\n             {describe(s)} (aims: pays from {first} hits, std {std}, wins back cost {100 * back:.0f}% to {100 * back_most:.0f}%)", flush=True)
