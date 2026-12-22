
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
BASELINE = (1961, 1990)
RECENT = (1996, 2025)
WEAK_RANGE_C = 5.0       # yearly range below this = too weak to measure
LEVELS = np.linspace(0.25, 0.75, 11)  # middle half of the yearly range
N_BOOT = 1000
LINK_EVERY = 5           # one warp link every 5 days of the recent calendar
rng = np.random.default_rng(42)  # fixed seed so results repeat exactly

DAYS = 365
x = np.arange(DAYS) * 2 * np.pi / DAYS
# Design matrix for a 2-harmonic curve: mean + yearly wave + half-yearly wave.
HARM = np.column_stack([np.ones(DAYS), np.cos(x), np.sin(x), np.cos(2 * x), np.sin(2 * x)])
SMOOTH = HARM @ np.linalg.pinv(HARM)  # multiply a 365-day series by this to smooth it


def load():
    temps = pd.read_csv(ROOT / "data/city_temperatures.csv", index_col="date", parse_dates=True)
    temps = temps[~((temps.index.month == 2) & (temps.index.day == 29))]  # drop 29 Feb
    meta = pd.read_csv(ROOT / "data/cities.csv").set_index("city")
    years = temps.index.year.values.reshape(-1, DAYS)[:, 0]
    cube = temps.values.reshape(len(years), DAYS, -1)  # [year, day of year, city]
    return temps.columns, meta, years, cube


def branches(curve):
    """Split a yearly curve into its warming and cooling halves.

    Returns (start day, cumulative max values) for each half, so each half is
    monotonic and can be inverted: temperature -> day.
    """
    lo, hi = int(curve.argmin()), int(curve.argmax())
    up = (lo + np.arange((hi - lo) % DAYS + 1)) % DAYS
    down = (hi + np.arange((lo - hi) % DAYS + 1)) % DAYS
    return (lo, np.maximum.accumulate(curve[up])), (hi, np.maximum.accumulate(-curve[down]))


def day_reached(branch, temp, cooling=False):
    """Day of year (may exceed 365) when a branch first reaches temp."""
    start, values = branch
    return start + np.interp(-temp if cooling else temp, values, np.arange(len(values)))


def wrap(days):
    """Wrap a day difference into -182..+182."""
    return (days + DAYS / 2) % DAYS - DAYS / 2


def shifts(old, new):
    """Average spring and autumn shift in days (negative = earlier)."""
    temps = old.min() + LEVELS * (old.max() - old.min())
    (ow, oc), (nw, nc) = branches(old), branches(new)
    spring = wrap(day_reached(nw, temps) - day_reached(ow, temps))
    autumn = wrap(day_reached(nc, temps, True) - day_reached(oc, temps, True))
    return spring.mean(), autumn.mean()


def links(old, new):
    """Warp links: [recent day, matching baseline day, temp, reliable 0/1]."""
    out = []
    ow, oc = branches(old)
    lo, hi = old.min(), old.max()
    nlo, nhi = int(new.argmin()), int(new.argmax())
    for day in range(0, DAYS, LINK_EVERY):
        t = new[day]
        if t <= lo or t >= hi:
            continue  # no matching temperature in the baseline at all
        warming = (day - nlo) % DAYS < (nhi - nlo) % DAYS
        match = day_reached(ow, t) if warming else day_reached(oc, t, True)
        match %= DAYS
        if abs(wrap(match - day)) > 120:
            continue  # matched across the wrong season; not meaningful
        share = (t - lo) / (hi - lo)
        reliable = int(LEVELS[0] <= share <= LEVELS[-1])  # same middle half as the shift
        out.append([day, round(float(match), 1), round(float(t), 1), reliable])
    return out


def main():
    names, meta, years, cube = load()
    base = np.where((years >= BASELINE[0]) & (years <= BASELINE[1]))[0]
    recent = np.where((years >= RECENT[0]) & (years <= RECENT[1]))[0]
    summary, warp = [], {}

    for j, name in enumerate(names):
        old = SMOOTH @ cube[base, :, j].mean(axis=0)
        new = SMOOTH @ cube[recent, :, j].mean(axis=0)
        yearly_range = old.max() - old.min()
        weak = yearly_range < WEAK_RANGE_C
        m = meta.loc[name]
        rec = {
            "city": name, "country": m.country, "continent": m.continent, "climate": m.climate,
            "lat": float(m.lat), "lon": float(m.lon),
            "range": round(float(yearly_range), 1),
            "warming": round(float(new.mean() - old.mean()), 2),
            "weak": bool(weak),
        }
        if not weak:
            s, a = shifts(old, new)
            boot = np.array([
                shifts(SMOOTH @ cube[rng.choice(base, len(base)), :, j].mean(axis=0),
                       SMOOTH @ cube[rng.choice(recent, len(recent)), :, j].mean(axis=0))
                for _ in range(N_BOOT)])
            (s_lo, a_lo), (s_hi, a_hi) = np.percentile(boot, [2.5, 97.5], axis=0)
            for key, mid, low, high in (("spring", s, s_lo, s_hi), ("autumn", a, a_lo, a_hi)):
                rec[key] = {"shift": round(float(mid), 1), "lo": round(float(low), 1),
                            "hi": round(float(high), 1), "clear": bool(low > 0 or high < 0)}
        summary.append(rec)
        warp[name] = {"old": np.round(old, 2).tolist(), "new": np.round(new, 2).tolist(),
                      "links": [] if weak else links(old, new)}
        print(f"{name:14s} range {yearly_range:5.1f} C"
              + ("  (too weak to measure)" if weak else
                 f"  spring {rec['spring']['shift']:6.1f}  autumn {rec['autumn']['shift']:5.1f}"))

    out = ROOT / "web/data"
    out.mkdir(parents=True, exist_ok=True)
    (out / "cities.json").write_text(json.dumps(summary, indent=1))
    (out / "warp.json").write_text(json.dumps(warp, separators=(",", ":")))
    print(f"\nWrote {len(summary)} cities to {out}")


if __name__ == "__main__":
    main()
