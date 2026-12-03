"""Szélcsend Hotel (fiktív, Balatonfüred) – szintetikus napi foglaltsági adat.

42 szoba, négy szegmens: párok/wellness, családok, céges (MICE), külföldi (DE/AT).
Előzmény: 2022-01-01 .. 2026-12-02. Jövő ("valóság", amit az élő szimuláció
napról napra kiad): 2026-12-03 .. 2027-03-31, benne néhány beépített sokkal,
amit a modell nem láthat előre.
"""
import json
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
ROOMS = 42
HIST_START, HIST_END = "2022-01-01", "2026-12-02"
FUT_END = "2027-03-31"
days = pd.date_range(HIST_START, FUT_END, freq="D")
n = len(days)
doy = days.dayofyear.values
dow = days.dayofweek.values
year = days.year.values

# --- naptár (ismert jövőbeli covariate-ek) ---------------------------------
def dset(lst):
    return set(pd.to_datetime(lst))

holidays = []
for y in range(2022, 2028):
    holidays += [f"{y}-01-01", f"{y}-03-15", f"{y}-05-01", f"{y}-08-20",
                 f"{y}-10-23", f"{y}-11-01", f"{y}-12-24", f"{y}-12-25", f"{y}-12-26"]
easter = {2022: "04-17", 2023: "04-09", 2024: "03-31", 2025: "04-20", 2026: "04-05", 2027: "03-28"}
for y, d in easter.items():
    e = pd.Timestamp(f"{y}-{d}")
    holidays += [str((e - pd.Timedelta(days=2)).date()), str(e.date()), str((e + pd.Timedelta(days=1)).date())]
holidays = dset(holidays)

school = np.zeros(n)
for y in range(2022, 2028):
    for a, b in [(f"{y}-01-01", f"{y}-01-02"), (f"{y}-06-16", f"{y}-08-31"),
                 (f"{y}-10-25", f"{y}-11-02"), (f"{y}-12-21", f"{y}-12-31")]:
        school[(days >= a) & (days <= b)] = 1
    # sí-szünet / február közepe (sok iskola)
    school[(days >= f"{y}-02-14") & (days <= f"{y}-02-21")] = 0.6
    e = pd.Timestamp(f"{y}-{easter.get(y, '04-10')}")
    school[(days >= e - pd.Timedelta(days=4)) & (days <= e + pd.Timedelta(days=2))] = 1

is_hol = np.array([d in holidays for d in days]).astype(float)
weekend = ((dow == 4) | (dow == 5)).astype(float)       # péntek, szombat éjszaka
long_wknd = np.zeros(n)
for i in range(n):
    w = is_hol[max(0, i - 2):i + 3].max()
    long_wknd[i] = 1.0 if (w and (weekend[i] or is_hol[i] or dow[i] in (3, 4, 5, 6, 0))) else 0.0
nye = ((days.month == 12) & (days.day >= 29)) | ((days.month == 1) & (days.day <= 1))
valentine = (days.month == 2) & (days.day >= 13) & (days.day <= 15)
nye = nye.astype(float); valentine = valentine.astype(float)

# --- szegmensek ------------------------------------------------------------
def seas(peak_doy, width, lo, hi):
    d = np.minimum(np.abs(doy - peak_doy), 365 - np.abs(doy - peak_doy))
    return lo + (hi - lo) * np.exp(-(d / width) ** 2)

growth = 1 + 0.035 * (np.arange(n) / 365.0)   # lassú növekedés

def ar_noise(scale, phi=0.6):
    e = rng.normal(0, scale, n)
    out = np.zeros(n)
    for i in range(1, n):
        out[i] = phi * out[i - 1] + e[i]
    return out

couples = (seas(200, 70, 5.5, 11) + 5.5 * weekend + 4 * long_wknd + 9 * nye + 8 * valentine) * growth
families = (seas(205, 40, 0.8, 16) * (0.35 + 0.65 * (school > 0)) + 2.2 * weekend * (school > 0)
            + 2.5 * long_wknd + 3 * nye) * growth
business = (seas(105, 60, 3.5, 6.5) + seas(285, 45, 0, 3)) * ((dow <= 3).astype(float) * 1.0 + 0.15)
business *= (1 - 0.9 * school * (days.month.values >= 6) * (days.month.values <= 8)) * growth
business[(days.month == 12) & (days.day >= 20)] *= 0.1
business[(days.month == 1) & (days.day <= 6)] *= 0.1
foreign = (seas(215, 55, 1.0, 9) + 1.5 * weekend + 1.2 * nye) * growth

segs = {"parok": couples, "csaladok": families, "ceges": business, "kulfoldi": foreign}
for k in segs:
    segs[k] = segs[k] * np.exp(ar_noise(0.07)) + rng.normal(0, 0.6, n)

# --- jövőbeli sokkok (csak a "valóságban", a modell nem látja) -------------
fut = days > HIST_END
def window(a, b):
    return (days >= a) & (days <= b)

shocks = [
    # Konkurens wellness hotel nyit Füreden, akciós januárral -> párok visszaesnek
    {"from": "2027-01-07", "to": "2027-01-24", "seg": "parok", "mult": 0.62,
     "label": "Konkurens spa-nyitás Füreden, januári akcióval"},
    # Céges blokkfoglalás február elején -> felfelé kilóg
    {"from": "2027-02-02", "to": "2027-02-05", "seg": "ceges", "mult": 2.6,
     "label": "Váratlan céges blokkfoglalás (két nap workshop)"},
    # Februári ónos eső + útlezárás -> családok elmaradnak
    {"from": "2027-02-15", "to": "2027-02-20", "seg": "csaladok", "mult": 0.55,
     "label": "Ónos eső, útlezárások a síszünet elején"},
    # Osztrák/német tavaszi wellness-kampány hatása márciusban -> külföldi felfut
    {"from": "2027-03-06", "to": "2027-03-22", "seg": "kulfoldi", "mult": 1.9,
     "label": "Osztrák utazási blog cikke a balatoni téli wellnessről"},
]
for s in shocks:
    m = window(s["from"], s["to"])
    segs[s["seg"]][m] *= s["mult"]

# --- kapacitás-korlát --------------------------------------------------------
tot = sum(segs.values())
scale = np.where(tot > ROOMS, ROOMS / tot, 1.0)
for k in segs:
    segs[k] = np.clip(np.round(segs[k] * scale), 0, None)

df = pd.DataFrame({"date": days.strftime("%Y-%m-%d"), **{k: v.astype(int) for k, v in segs.items()}})
df["total"] = df[list(segs)].sum(axis=1).clip(upper=ROOMS)
cov = pd.DataFrame({"date": df["date"], "weekend": weekend, "holiday": is_hol, "long_weekend": long_wknd,
                    "school_break": school, "nye": nye, "valentine": valentine})
df.to_csv("occupancy.csv", index=False)
cov.to_csv("calendar.csv", index=False)
json.dump(shocks, open("shocks.json", "w"), ensure_ascii=False, indent=1)
print(df.tail(3)); print(df[df.date <= HIST_END].groupby(pd.to_datetime(df.date).dt.month)["total"].mean().round(1).to_dict())
