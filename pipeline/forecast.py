"""TimesFM-3 előrejelzés a Szélcsend Hotel szegmenseire, naptári covariate-ekkel.

1) Backteszt: 2025-12-03..2026-03-31 elrejtve, előrejelzés, összevetés naiv "tavaly ugyanez" módszerrel.
2) Éles előrejelzés: 2026-12-03..2027-03-31, p10/p50/p90 sávval.
"""
import json, time
import numpy as np
import pandas as pd
import timesfm

occ = pd.read_csv("occupancy.csv", parse_dates=["date"])
cal = pd.read_csv("calendar.csv", parse_dates=["date"])
SEGS = ["parok", "csaladok", "ceges", "kulfoldi"]
COVS = ["weekend", "holiday", "long_weekend", "school_break", "nye", "valentine"]

t0 = time.time()
model = timesfm.TimesFM3Forecaster.from_pretrained("google/timesfm-3.0-pytorch", device="cpu")
print("model loaded", round(time.time() - t0, 1), "s; quantiles:", model.config.quantiles)


def run(cut, end):
    hist = occ[occ.date <= cut]
    h = int((pd.Timestamp(end) - pd.Timestamp(cut)).days)
    ctx = hist[SEGS].values.T.astype(np.float32)                       # (4, T)
    pf = cal[(cal.date <= pd.Timestamp(cut) + pd.Timedelta(days=h))][COVS].values.T.astype(np.float32)  # (6, T+h)
    out_cov = model.predict(ctx, h, past_future_covariates=pf, return_quantiles=True, make_positive=True)
    tot_ctx = hist["total"].values[None, :].astype(np.float32)
    out_tot = model.predict(tot_ctx, h, past_future_covariates=pf, return_quantiles=True, make_positive=True)
    out_tot_nocov = model.predict(tot_ctx, h, return_quantiles=True, make_positive=True)
    return h, out_cov, out_tot, out_tot_nocov


def qarr(out):
    q = np.asarray(out.quantiles)
    return q


# ---------------- backteszt ----------------
cut_b, end_b = "2025-12-02", "2026-03-31"
h, oc, ot, otn = run(cut_b, end_b)
print("shapes", np.asarray(oc.forecast).shape, np.asarray(oc.quantiles).shape, np.asarray(ot.quantiles).shape)
act = occ[(occ.date > cut_b) & (occ.date <= end_b)]
y = act["total"].values
f_cov = np.asarray(ot.forecast).reshape(-1)[:h]
f_nocov = np.asarray(otn.forecast).reshape(-1)[:h]
ly = occ.set_index("date")["total"]
naive = np.array([ly.get(d - pd.Timedelta(days=364), np.nan) for d in act.date])
def wape(a, f): return float(np.abs(a - f).sum() / a.sum() * 100)
bt = {"wape_timesfm_cov": wape(y, f_cov), "wape_timesfm_nocov": wape(y, f_nocov), "wape_naive_ly": wape(y, naive)}
# weekly totals error
wk = pd.DataFrame({"d": act.date.values, "y": y, "f": f_cov, "n": naive}).set_index("d").resample("W").sum()
bt["wape_weekly_timesfm_cov"] = wape(wk.y.values, wk.f.values)
bt["wape_weekly_naive"] = wape(wk.y.values, wk.n.values)
print("backtest", bt)

# ---------------- éles ----------------
cut, end = "2026-12-02", "2027-03-31"
h, oc, ot, otn = run(cut, end)
dates = pd.date_range(pd.Timestamp(cut) + pd.Timedelta(days=1), periods=h).strftime("%Y-%m-%d").tolist()
qs = list(model.config.quantiles)
print("quantiles list", qs)

def band(out, row=None):
    q = np.asarray(out.quantiles)
    f = np.asarray(out.forecast)
    if row is not None:
        q = q[row]; f = f[row]
    q = q.reshape(-1, q.shape[-1]) if q.ndim > 1 else q
    return f, q

res = {"dates": dates, "quantiles": qs, "segments": {}, "backtest": bt}
fq_tot = np.asarray(ot.quantiles); f_tot = np.asarray(ot.forecast)
print("tot shapes", f_tot.shape, fq_tot.shape)
res["total_raw_shape"] = list(fq_tot.shape)
np.save("q_tot.npy", fq_tot); np.save("f_tot.npy", f_tot)
np.save("q_seg.npy", np.asarray(oc.quantiles)); np.save("f_seg.npy", np.asarray(oc.forecast))
json.dump(res, open("forecast_meta.json", "w"), ensure_ascii=False, indent=1)
print("done", round(time.time() - t0, 1), "s")
