"""Exact numbers of hand-made bonus tables: python design/try_v4.py chain 8 "0,0,0.2,..." ["..."]"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import rules as R
from bonus_calculations import Bonus
def show(level, picks, t, cap=None):
    s = Bonus(level, picks, t, cap or R.MODE_CAP[f"{level}_{picks}"], keep_layers=False).stats()
    f = lambda p: f"1/{1/max(p,1e-30):,.0f}"
    print(f"{t}\n   rtp {100*s['rtp']:.3f}% std {s['std']:.2f} wins {100*s['hit']:.1f}% back {100*s['back']:.1f}% median {s['median']:.2f}x "
          f">=10x {f(s['x10'])} >=100x {f(s['x100'])} >=1000x {f(s['x1000'])} top {f(s['top_p'])} cut {100*s['cut_off']:.2f}%", flush=True)
    b = Bonus(level, picks, t, cap or R.MODE_CAP[f"{level}_{picks}"], keep_layers=False)
    half = float(b.probs[(b.wins >= b.cap // 2) & (b.wins < b.cap)].sum())
    print(f"   half the top up to it {f(half)}" + ("  << top is more likely" if s["top_p"] > half else ""), flush=True)
    return s
if __name__ == "__main__":
    for arg in sys.argv[3:]:
        show(sys.argv[1], int(sys.argv[2]), [float(x) for x in arg.split(",")])
