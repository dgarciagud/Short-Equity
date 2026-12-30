"""Cybersecurity stocks tradable at Darwinex vs their sector (XLK) and software (IGV), last 5 years.
Adjusted closes (dividends included), no costs. Equal-weight basket, rebalanced monthly."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd, yfinance as yf
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
from data import ROOT
OUT = ROOT / "results" / "recent" / "ciberseguridad"
CORE = ["PANW", "CRWD", "FTNT", "ZS", "OKTA", "NET", "GEN"]     # VRNS: acquired, delisted 2026-12-28
MIXED = ["AKAM", "FFIV"]
TITLE = "Ciberseguridad frente a su sector, últimos 5 años"
BM = ["XLK", "IGV", "SPY"]


def stats(p):
    r = p.pct_change().dropna(); y = (p.index[-1] - p.index[0]).days / 365.25
    return {"total_%": 100 * (p.iloc[-1] / p.iloc[0] - 1), "anual_%": 100 * ((p.iloc[-1] / p.iloc[0]) ** (1 / y) - 1),
            "vol_%": 100 * r.std() * 252 ** .5, "caida_max_%": 100 * (p / p.cummax() - 1).min(),
            "desde_max_%": 100 * (p.iloc[-1] / p.max() - 1)}


def main():
    px = yf.download(CORE + MIXED + BM, start="2021-12-28", auto_adjust=True, progress=False)["Close"]
    px = px[px.index <= pd.Timestamp.now(tz="America/New_York").tz_localize(None).normalize() - pd.Timedelta(days=1)]
    assert px.notna().all().all(), px.isna().sum()
    px = px.loc["2021-12-29":]
    r = px.pct_change().fillna(0)
    b, v = [], 1.0                                   # equal weight, monthly rebalance
    for _, g in r[CORE].groupby(r.index.to_period("M")):
        w = (1 + g).cumprod().mean(axis=1) * v; b.append(w); v = w.iloc[-1]
    px["CESTA"] = pd.concat(b)
    t = pd.DataFrame({c: stats(px[c]) for c in px}).T
    for m in ("XLK", "IGV"):
        t[f"vs_{m}_%"] = 100 * ((1 + t["total_%"] / 100) / (1 + t.loc[m, "total_%"] / 100) - 1)
        t[f"beta_{m}"] = [px[c].pct_change().cov(px[m].pct_change()) / px[m].pct_change().var() for c in t.index]
    t.to_csv(OUT / "resumen.csv", float_format="%.2f"); px.to_csv(OUT / "precios.csv", float_format="%.4f")
    e = px.groupby(px.index.year).last(); e.loc[2021] = px.iloc[0]; e = e.sort_index()
    y = 100 * e.pct_change().dropna(); y.T.to_csv(OUT / "por_anio.csv", float_format="%.1f")
    print(px.index[[0, -1]]); print(t.round(1).to_string()); print(y.T.round(0).to_string())
    print("ultimos 12m", (100 * (px.iloc[-1] / px.iloc[-252] - 1)).round(0).to_dict())
    m = px[["CESTA", "XLK", "IGV"]].pct_change()
    print(m.corr().round(2)); a = m.CESTA - m.IGV; print("activo vs IGV t", a.mean() / a.std() * len(a) ** .5)
    a = m.CESTA - m.XLK; print("activo vs XLK t", a.mean() / a.std() * len(a) ** .5)
    k = r[CORE].mean(axis=1); print("cesta sin el mejor:", {c: round(100 * ((1 + r[[x for x in CORE if x != c]].mean(axis=1)).prod() - 1)) for c in CORE})

    print("mayor salto diario:", r.abs().max().round(2).to_dict())
    chart(px)


def chart(px):
    ink, sec, grid = "#191919", "#666666", "#e7e7e7"
    plt.rcParams.update({"font.family": "DejaVu Sans", "text.color": ink, "xtick.color": sec, "ytick.color": sec})
    fig = plt.figure(figsize=(11, 12)); gs = fig.add_gridspec(4, 3, height_ratios=[2.0, 1, 1, 1], hspace=.5, wspace=.2,
                                                            left=.07, right=.93, top=.91, bottom=.05)

    def clean(ax):
        ax.spines[["top", "right", "left"]].set_visible(False); ax.spines["bottom"].set_color("#c2c2c2")
        ax.grid(axis="y", color=grid, lw=.8); ax.set_axisbelow(True); ax.tick_params(length=0, labelsize=9)
        ax.xaxis.set_major_locator(matplotlib.dates.YearLocator()); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    ax = fig.add_subplot(gs[0, :]); clean(ax)
    lab = {"CESTA": ("Ciberseguridad (7 valores)", "#257de0"), "XLK": ("Tecnología (XLK)", "#f47230"), "IGV": ("Software (IGV)", "#00b894")}
    for c, (n, col) in lab.items():
        z = 100 * px[c] / px[c].iloc[0]; ax.plot(z.index, z, color=col, lw=2, label=n)
        ax.plot(z.index[-1], z.iloc[-1], "o", color=col, ms=7, mec="white", mew=1.5)
        ax.annotate(f"{z.iloc[-1]:.0f}", (z.index[-1], z.iloc[-1]), xytext=(9, 0), textcoords="offset points", va="center", fontsize=11, fontweight="bold")
    ax.legend(frameon=False, loc="upper left", fontsize=10); ax.set_title("Valor de 100 USD invertidos el 29-dic-2021, con dividendos", loc="left", fontsize=11, color=sec)
    d = px[CORE].div(px.XLK, axis=0); d = 100 * d / d.iloc[0]; lo, hi = d.min().min() * .9, d.max().max() * 1.1
    for i, c in enumerate(d.iloc[-1].sort_values(ascending=False).index):
        a = fig.add_subplot(gs[1 + i // 3, i % 3]); clean(a); a.set_yscale("log"); a.set_ylim(lo, hi)
        a.yaxis.set_major_locator(FixedLocator([25, 50, 100, 200, 400])); a.yaxis.set_minor_locator(NullLocator())
        a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.0f}")); a.set_ylim(lo, hi)
        a.axhline(100, color="#666666", lw=1); a.plot(d.index, d[c], color="#257de0", lw=1.8)
        x = d[c].iloc[-1] - 100; a.set_title(f"{c}  {x:+.0f} % frente a XLK".replace("-", "−"), loc="left", fontsize=10.5, fontweight="bold")
        if i == 0:
            a.text(0, 1.22, "Cada valor frente a XLK (100 = igual que el sector; escala logarítmica)", transform=a.transAxes, fontsize=11, color=sec)
    fig.suptitle(TITLE, x=.07, y=.965, ha="left", fontsize=15, fontweight="bold")
    fig.savefig(OUT / "ciberseguridad_vs_sector.png", dpi=170, facecolor="white")


if __name__ == "__main__":
    main()
