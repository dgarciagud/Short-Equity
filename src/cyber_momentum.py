"""Relative strength inside the cybersecurity stocks of Darwinex, hedged 1:1 with IGV (software ETF).
Month-end ranking, top K equal weight held one month against the same dollars short in IGV. Main rule fixed
before looking: 12-1 momentum, top 3. Darwinex Zero costs: half measured spread + 0.02 USD/share, no swap; IGV has
no measured spread (6 bp assumed). Sample starts when 5 names have the signal. Per-unit returns (1 USD of longs)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd, yfinance as yf
from data import ROOT, DATA
OUT = ROOT / "results" / "recent" / "ciberseguridad"
CORE = ["PANW", "CRWD", "FTNT", "ZS", "OKTA", "NET", "GEN"]
MIXED = ["AKAM", "FFIV"]
SIG = {"12-1": (12, 1), "12": (12, 0), "6-1": (6, 1), "6": (6, 0), "3": (3, 0), "1": (1, 0)}
MIN_N = 5


def panel(names):
    px = yf.download(names + ["IGV"], start="2011-01-01", auto_adjust=True, progress=False)["Close"]
    today = pd.Timestamp.now(tz="America/New_York").tz_localize(None).normalize()
    return px[px.index < today]


def signal(m, a, b):
    return m.shift(b) / m.shift(a) - 1


def weights(s, k, side=1):
    """Equal weight in the k strongest (side 1) or weakest (-1); k=0: all names with a signal."""
    r = (side * s).rank(axis=1, ascending=False, method="first")
    w = (r <= (k or 99)).astype(float); w = w.div(w.sum(axis=1), axis=0)
    return w[s.notna().sum(axis=1) >= MIN_N]


def run(w, mr, cost, hedge=1.0):
    """w: weights at month end t; earns month t+1. Turnover measured against last month's targets (drift ignored)."""
    f = mr.shift(-1).reindex(w.index).iloc[:-1]; w = w.iloc[:-1]
    dw = w.diff().abs(); dw.iloc[0] = w.iloc[0]
    h = hedge if isinstance(hedge, pd.Series) else pd.Series(hedge, index=w.index); h = h.reindex(w.index)
    dh = h.diff().abs().fillna(h)
    x = (w * f[w.columns]).sum(axis=1) - h * f.IGV - (dw * cost[w.columns]).sum(axis=1) - dh * cost.IGV
    x.index = [mr.index[mr.index.get_loc(i) + 1] for i in x.index]
    return x, dw.sum(axis=1).iloc[1:].mean() / 2


def sr(x): return x.mean() / x.std() * 12 ** .5


def stats(x):
    e = (1 + x).cumprod(); e = pd.concat([pd.Series([1.0]), e])
    return {"meses": len(x), "%/año": 1200 * x.mean(), "vol": 100 * x.std() * 12 ** .5, "Sharpe": sr(x),
            "t": x.mean() / x.std() * len(x) ** .5, "DD": 100 * (e / e.cummax() - 1).min(),
            "Sh hasta 2025": sr(x[:"2025-12"]), "Sh 2026": sr(x["2026-01":]), "2026 %": 100 * ((1 + x["2026-01":]).prod() - 1)}


def main():
    px = panel(CORE + MIXED)
    m = px.resample("ME").last(); mr = m.pct_change(fill_method=None)
    dx = pd.read_csv(DATA / "darwinex" / "spread_history.csv").set_index("symbol")
    cost = pd.Series({c: dx.avg_spread_bps.get(c, 6.0) / 2e4 + 0.02 / px[c].iloc[-1] for c in px})
    print("coste por lado pb", (1e4 * cost).round(1).to_dict(), px.index[-1].date())
    rows, rets = [], {}

    def add(name, w, **kw):
        x, to = run(w, mr, cost, **kw); rows.append({"cartera": name, **stats(x), "rotacion/mes": to}); rets[name] = x; return x
    s = signal(m, 12, 1)
    base = add("Las 7, sin elegir / IGV", weights(s[CORE], 0))
    main_ = add("FR 12-1, 3 mejores / IGV", weights(s[CORE], 3))
    weak = add("FR 12-1, 3 peores / IGV", weights(s[CORE], 3, -1))
    beta = pd.Series({t: min(2, max(.3, sum(px[c].pct_change(fill_method=None)[:t].tail(252).cov(px.IGV.pct_change()[:t].tail(252)) * v
                     for c, v in r.items() if v) / px.IGV.pct_change()[:t].tail(252).var())) for t, r in weights(s[CORE], 3).iterrows()})
    add("FR 12-1, 3 mejores / IGV ajustado por beta", weights(s[CORE], 3), hedge=beta)
    for k in (1, 2, 4): add(f"FR 12-1, {k} mejores / IGV", weights(s[CORE], k))
    for n, (a, b) in SIG.items():
        if n != "12-1": add(f"FR {n}, 3 mejores / IGV", weights(signal(m, a, b)[CORE].where(s[CORE].notna()), 3))
    add("9 valores (+AKAM, FFIV): sin elegir", weights(s[CORE + MIXED], 0))
    add("9 valores: FR 12-1, 3 mejores", weights(s[CORE + MIXED], 3))
    t = pd.DataFrame(rows).set_index("cartera"); t.to_csv(OUT / "fuerza_relativa.csv", float_format="%.3f")
    pd.DataFrame(rets).to_csv(OUT / "fuerza_relativa_retornos.csv", float_format="%.5f")
    pd.set_option("display.width", 250); print(t.round(2).to_string()); print("desde", main_.index[0].date(), "beta media", beta.mean().round(2))
    for n, d in (("elegir (3 mejores - las 7)", main_ - base), ("3 mejores - 3 peores", main_ - weak)):
        print(n, {k: round(v, 2) for k, v in stats(d).items()})
    print((100 * pd.DataFrame({"las7": base, "mejores": main_, "peores": weak}).groupby(lambda i: i.year).apply(lambda g: (1 + g).prod() - 1)).round(0).to_string())
    # is the ranking better than chance? 5000 random monthly rankings with the same K (gross, no costs)
    v = s[CORE].notna(); ok = v.sum(axis=1) >= MIN_N; f = mr.shift(-1)[CORE][ok].iloc[:-1].to_numpy(); vv = v[ok].iloc[:-1].to_numpy()
    rng = np.random.default_rng(0); g = []
    for _ in range(5000):
        u = np.where(vv, rng.random(vv.shape), -1); top = np.argsort(-u, axis=1)[:, :3]
        g.append(np.take_along_axis(f, top, 1).mean())
    act = (weights(s[CORE], 3).iloc[:-1].to_numpy() * np.nan_to_num(f)).sum(axis=1).mean()
    print("percentil frente a elegir al azar:", round(100 * np.mean(np.array(g) < act), 1))
    print("ahora:", s[CORE].iloc[-1].sort_values(ascending=False).round(2).to_dict())
    chart(base, main_, weak)


def chart(base, best, weak):
    fig, ax = plt.subplots(figsize=(11, 5.6)); fig.subplots_adjust(left=.07, right=.92, top=.83, bottom=.08)
    ends = []
    for x, n, c in ((best, "3 más fuertes (12-1)", "#257de0"), (base, "Las 7, sin elegir", "#f47230"), (weak, "3 más débiles", "#00b894")):
        e = 100 * (1 + x).cumprod(); e = pd.concat([pd.Series([100.0], index=[x.index[0] - pd.offsets.MonthEnd(1)]), e])
        ax.plot(e.index, e, color=c, lw=2, label=n); ax.plot(e.index[-1], e.iloc[-1], "o", color=c, ms=7, mec="white", mew=1.5); ends.append((e.index[-1], e.iloc[-1]))
    ends.sort(key=lambda p: p[1])
    for d, y in ends: ax.annotate(f"{y:.0f}", (d, y), xytext=(9, 0), textcoords="offset points", va="center", fontweight="bold")
    ax.axhline(100, color="#666666", lw=1); ax.grid(axis="y", color="#e7e7e7", lw=.8); ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False); ax.spines["bottom"].set_color("#c2c2c2"); ax.tick_params(length=0, colors="#666666")
    ax.legend(frameon=False, loc="upper left")
    fig.text(.07, .93, "Fuerza relativa en ciberseguridad, cubierta con IGV", fontsize=15, fontweight="bold")
    fig.text(.07, .875, "100 = inicio. Largos cubiertos 1:1 con IGV, rebalanceo mensual, neto de costes de Darwinex Zero", fontsize=10.5, color="#666666")
    fig.savefig(OUT / "fuerza_relativa.png", dpi=170, facecolor="white")


if __name__ == "__main__":
    main()
