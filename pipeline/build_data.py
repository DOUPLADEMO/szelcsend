"""A forecast.py kimenetéből összeállítja a weboldal ../data.json fájlját."""
import json
import numpy as np
import pandas as pd

SEGS = ["parok", "csaladok", "ceges", "kulfoldi"]
occ = pd.read_csv("occupancy.csv")
cal = pd.read_csv("calendar.csv")
meta = json.load(open("forecast_meta.json"))
shocks = json.load(open("shocks.json"))
qt = np.load("q_tot.npy")[0]
qs = np.load("q_seg.npy")

dates = meta["dates"]
hist = occ[(occ.date > "2026-08-04") & (occ.date <= "2026-12-02")]
fut = occ[occ.date > "2026-12-02"]
cf = cal[cal.date > "2026-12-02"]


def r(a):
    return [round(float(x), 1) for x in a]


def band(q):
    # kvantilisek: 0.1 ... 0.9, az 5. oszlop (index 4) a medián
    lo = np.minimum(q[:, 0], q[:, 4])
    hi = np.maximum(q[:, 8], q[:, 4])
    return {"p10": r(lo), "p50": r(q[:, 4]), "p90": r(hi)}


fc = {"total": band(qt)}
for i, s in enumerate(SEGS):
    fc[s] = band(qs[i])

ly = occ.set_index("date")["total"]
naive = [int(ly.get((pd.Timestamp(d) - pd.Timedelta(days=364)).strftime("%Y-%m-%d"), 0)) for d in dates]
occi = occ.set_index("date")
ly_seg = {k: [int(occi[k].get((pd.Timestamp(d) - pd.Timedelta(days=364)).strftime("%Y-%m-%d"), 0)) for d in dates] for k in SEGS}

out = {
    "hotel": {"name": "Szélcsend Hotel", "place": "Balatonfüred", "rooms": 42},
    "forecastMadeOn": "2026-12-02",
    "dates": dates,
    "history": {"dates": hist.date.tolist(), **{k: hist[k].tolist() for k in SEGS + ["total"]}},
    "actual": {k: fut[k].tolist() for k in SEGS + ["total"]},
    "forecast": fc,
    "lastYear": naive,
    "lastYearSeg": ly_seg,
    "calendar": {k: cf[k].astype(int).tolist() for k in ["weekend", "holiday", "long_weekend", "nye", "valentine"]}
    | {"school_break": r(cf.school_break)},
    "shocks": shocks,
    "backtest": {k: round(v, 1) for k, v in meta["backtest"].items()},
}
json.dump(out, open("../data.json", "w"), ensure_ascii=False, separators=(",", ":"))
print("../data.json kész")
