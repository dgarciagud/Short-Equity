"""Second version of the Carver allocation, compared with the first one (carver_allocation.py).

Changes tested, one at a time and together (point-in-time S&P 500, monthly, Zero costs, 2012-2026):
  sleeves   SYY with the exit buffer (top 20) and value with the exit buffer (top 8 of its group),
            as traded live since 23-11-2026 (turnover_buffers.py)
  SYY risk  shorts weighted by inverse volatility (63-day daily vol at formation) instead of equal
            dollars, so that no name dominates; SPY hedge = total short value
  weights   SYY 35 % / value 35 % / beta 30 % instead of 40 / 30 / 30
Chosen (--guardar): buffers + equal-dollar SYY + 35/35/30 + vol reduction (inverse-vol SYY loses:
shorting more of the low-volatility names costs return, standalone Sharpe 0.51 -> 0.33).
  vol       each sleeve scaled down (never up: margin) when its ex-ante vol exceeds the design vol;
            ex-ante = EWMA (half-life 6 months) of the sleeve's monthly returns, known at t
Sizes: Carver's handcrafted weights, SDM, risk budget tau x w x SDM / sigma, tau the largest the
90 % margin cap allows (gross 2 per unit for SYY and value, 1 for beta).
Output: results/recent/carver_v2/{resumen.csv, retornos.csv}; asignacion_carver.csv is rewritten
only with --guardar.
"""
import json
import sys

import numpy as np
import pandas as pd

import data
import recent_backtest as rb
import turnover_buffers as tb
from repo_xbrl import universe

REC = data.ROOT / "results" / "recent"
OUT = REC / "carver_v2"
MARGIN_MAX = 0.90
GROSS = {"SYY": 2.0, "value": 2.0, "beta": 1.0}


def daily_vol():
    """63-day daily volatility per CIK at each month end (pit_backtest daily returns)."""
    import pit_backtest as pb
    hist = json.loads((data.DATA / "sp500_hist_cik.json").read_text())
    uni = universe().drop_duplicates("cik")
    cik_of = {**hist, **dict(zip(uni.symbol, uni.cik))}
    r = pb.daily_returns(cik_of)
    return r.rolling(63, min_periods=40).std().resample("ME").last()


def syy_invvol(buf=20):
    pan = pd.read_parquet(REC / "pit" / "panel.parquet")
    spy = pd.read_csv(REC / "pit" / "monthly.csv", index_col=0, parse_dates=True).spy
    spr = (universe().drop_duplicates("cik").set_index("cik").avg_spread_bps / 2 / 1e4).to_dict()
    vol = daily_vol()
    out, held, pw = {}, [], pd.Series(dtype=float)
    for t, f in pan.groupby("date"):
        book = tb.syy_book(f.copy(), held, buf)
        v = vol.reindex(columns=book).asof(t) if t >= vol.index[0] else pd.Series(np.nan, index=book)
        v = v.reindex(book)
        v = v.fillna(v.median() if v.notna().any() else 0.02)
        w = (1 / v) / (1 / v).sum()
        turn = w.sub(pw, fill_value=0).abs()
        cost = sum(turn[c] * (spr.get(c, 0.0008) + rb.COMM) for c in turn.index)
        out[t] = spy.loc[t] - (w * f.fwd[book]).sum() - cost - rb.DIV_WHT_SPY
        held, pw = book, w
    return pd.Series(out)


def monthly(s):
    s = s.copy()
    s.index = (pd.to_datetime(s.index) + pd.offsets.MonthEnd(1)).to_period("M")
    return s


def handcraft(rho, base):
    return pd.Series(base, index=rho.columns)


def allocate(R, w):
    sig = R.std() * np.sqrt(12)
    rho = R.corr()
    sdm = min(2.5, 1 / np.sqrt(w.values @ rho.values @ w.values))
    tau = MARGIN_MAX / sum(w[s] * sdm / sig[s] * GROSS[s] for s in R)
    N = pd.Series({s: tau * w[s] * sdm / sig[s] for s in R})
    return N, tau, sdm, sig


def scaled(R, N, sig, hl=6):
    """Scale each sleeve down when its ex-ante vol (EWMA of past returns) exceeds the design vol."""
    ex = R.pow(2).ewm(halflife=hl, min_periods=12).mean().shift(1).pow(0.5) * np.sqrt(12)
    k = (sig / ex).clip(upper=1.0).fillna(1.0)
    return (R * N * k).sum(axis=1), k


def stats(p, R, N):
    eq = (1 + p).cumprod()
    contrib = (R * N)
    cov = contrib.cov()
    rc = cov.sum() / p.var()
    return {"%/año": 100 * 12 * p.mean(), "vol_%": 100 * p.std() * np.sqrt(12),
            "sharpe": p.mean() / p.std() * np.sqrt(12), "max_dd_%": 100 * (eq / eq.cummax() - 1).min(),
            "peor_mes_%": 100 * p.min(),
            **{f"riesgo_{s}_%": 100 * rc[s] for s in R},
            **{f"sharpe_{a}-{b}": p.loc[str(a):str(b)].mean() / p.loc[str(a):str(b)].std() * np.sqrt(12)
               for a, b in ((2012, 2016), (2017, 2021), (2022, 2026))}}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rot = pd.read_csv(REC / "rotacion" / "retornos.csv", index_col=0, parse_dates=True)
    syy_old = pd.read_csv(REC / "pit" / "strategy_returns.csv", index_col=0, parse_dates=True)[
        "Top10 límite sectorial / SPY, neto Zero"]
    val_old = pd.read_csv(REC / "value_sectorial" / "retornos.csv", index_col=0, parse_dates=True)[
        "largo 3 por sector / ETF"]
    b = pd.read_csv(REC / "beta_ewmac" / "retornos_diarios.csv", index_col=0, parse_dates=True)[
        "Tendencia + vol. objetivo, solo largo (máx. 1)"]
    beta = (1 + b).groupby(b.index.to_period("M")).prod() - 1
    syy_b20 = rot["SYY: salir si puesto >20, rebalanceo cada 1 m"]
    print("valor con colchón 8...", flush=True)
    val_b8, _ = tb.run_value(8, 1)
    print("SYY inverso de la volatilidad...", flush=True)
    syy_iv = syy_invvol(20)

    sets = {
        "A. actual: 40/30/30, sin colchones, SYY equiponderado": (syy_old, val_old, [0.4, 0.3, 0.3], False),
        "B. + colchones (SYY 20, value 8)": (syy_b20, val_b8, [0.4, 0.3, 0.3], False),
        "C. + SYY ponderado por inverso de la volatilidad": (syy_iv, val_b8, [0.4, 0.3, 0.3], False),
        "D. + pesos 35/35/30": (syy_iv, val_b8, [0.35, 0.35, 0.3], False),
        "E. + reducción por volatilidad ex ante": (syy_iv, val_b8, [0.35, 0.35, 0.3], True),
    }
    rows, rets, sizes = [], {}, {}
    for name, (s, v, w, vt) in sets.items():
        R = pd.DataFrame({"SYY": monthly(s), "value": monthly(v), "beta": beta}).dropna()
        w = pd.Series(w, index=R.columns)
        N, tau, sdm, sig = allocate(R, w)
        if vt:
            p, k = scaled(R, N, sig)
            print("  factor medio de reducción:", k.mean().round(2).to_dict(), " ahora:", k.iloc[-1].round(2).to_dict())
        else:
            p = (R * N).sum(axis=1)
        rows.append({"cartera": name, "vol_obj_%": 100 * tau, "SDM": sdm,
                     **{f"vol_{c}_%": 100 * sig[c] for c in R}, **{f"USD_{c}": 1e6 * N[c] for c in R},
                     **stats(p, R, N)})
        rets[name], sizes[name] = p, N
        print(name, {k_: round(v_, 2) for k_, v_ in rows[-1].items() if k_ != "cartera"}, flush=True)
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "resumen.csv", index=False, float_format="%.4f")
    pd.DataFrame(rets).to_csv(OUT / "retornos.csv", float_format="%.5f")
    pd.set_option("display.width", 300)
    print(res.round(2).T.to_string())
    if "--guardar" in sys.argv:            # chosen: buffers, equal-dollar SYY, 35/35/30, vol reduction
        R = pd.DataFrame({"SYY": monthly(syy_b20), "value": monthly(val_b8), "beta": beta}).dropna()
        w = pd.Series([0.35, 0.35, 0.3], index=R.columns)
        N, tau, sdm, sig = allocate(R, w)
        _, k = scaled(R, N, sig)
        pd.concat({"pesos": w, "vol": sig, "unidades": N, "factor_vol": k.iloc[-1]}, axis=1).to_csv(
            REC / "asignacion_carver.csv", float_format="%.4f")
        print("asignacion_carver.csv:", (N * 1e6).round(0).to_dict(), "factor_vol", k.iloc[-1].round(2).to_dict())

if __name__ == "__main__":
    main()
