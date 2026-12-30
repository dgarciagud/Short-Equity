# Órdenes SYY semana del 2026-12-30 — Darwinex Zero

Capital 1,000,000 USD (= 1,000,000 USD), corto bruto 0.1× ⇒ objetivo 9,580 USD por valor. Precios de cierre 2026-12-30; momentum hasta 2026-10-31.

Universo: 418 valores del S&P 500 disponibles en Darwinex, 417 con puntuación.

## Órdenes

| Acción | Símbolo MT5 | Acciones | Precio ref. | Nocional USD |
|---|---|---:|---:|---:|
| Cobertura: comprar SPY | SPY | 133 | 733.15 | 97,508 |

Tras las órdenes: 10 cortos por 97,333 USD frente a 133 SPY (97,508 USD).

Si ejecutas todo tal cual, copia `results/live/holdings_tras_ordenes_2026-12-30.csv` a `results/live/_holdings_syy_2026-12-30.csv` (pon las acciones reales si difieren).

## Riesgo por valor (aviso, no modifica las órdenes)

| valor   |   peso_% |   vol_vs_mercado_% |   riesgo_% | más correlacionado   | aviso   |
|:--------|---------:|-------------------:|-----------:|:---------------------|:--------|
| AXON    |     11.1 |               60.7 |       18.7 | MLM (0.27)           |         |
| CMS     |      9.8 |               27.7 |        5.6 | XEL (0.88)           |         |
| COHR    |      9.3 |               93.5 |        9.7 | NRG (0.35)           |         |
| CVNA    |      9.9 |               52.2 |       17.1 | MLM (0.36)           |         |
| GPN     |      9.9 |               49   |       11.9 | KDP (0.60)           |         |
| KDP     |      9.5 |               35   |        5.8 | GPN (0.60)           |         |
| MLM     |      9.8 |               30.7 |       10   | GPN (0.42)           |         |
| NRG     |     10.5 |               54.4 |       12.8 | COHR (0.35)          |         |
| WAT     |      9.9 |               27.1 |        3.4 | MLM (0.21)           |         |
| XEL     |     10.2 |               26.1 |        5.1 | CMS (0.88)           |         |

Volatilidad estimada del libro cubierto: 15.4 % anual (por unidad de corto). Ningún valor supera el 25 % del riesgo.

## Cartera tras las órdenes

| symbol   | mt5   | name                      | sector                 |     M |   n_anomalias |   precio |   acciones |   avg_spread_bps | ultimo_informe   |
|:---------|:------|:--------------------------|:-----------------------|------:|--------------:|---------:|-----------:|-----------------:|:-----------------|
| AXON     | AXON  | Axon Enterprise           | Industrials            | 0.826 |             8 |  432.275 |         25 |            26.54 | 2026-11-06       |
| CMS      | CMS   | CMS Energy                | Utilities              | 0.781 |             7 |   70.21  |        136 |             3.15 | 2026-07-28       |
| COHR     | COHR  | Coherent Corp.            | Information Technology | 0.818 |             8 |  245.19  |         37 |            19.05 | 2026-11-04       |
| CVNA     | CVNA  | Carvana                   | Consumer Discretionary | 0.794 |             8 |   78.54  |        123 |            17.2  | 2026-10-28       |
| GPN      | GPN   | Global Payments           | Financials             | 0.775 |             8 |   87.87  |        110 |            31.13 | 2026-11-05       |
| KDP      | KDP   | Keurig Dr Pepper          | Consumer Staples       | 0.791 |             8 |   33.275 |        278 |             7.41 | 2026-11-09       |
| MLM      | MLM   | Martin Marietta Materials | Materials              | 0.87  |             8 |  561.931 |         17 |            23.39 | 2026-11-04       |
| NRG      | NRG   | NRG Energy                | Utilities              | 0.833 |             6 |  108.565 |         94 |            30.51 | 2026-11-09       |
| WAT      | WAT   | Waters Corporation        | Health Care            | 0.806 |             8 |  483.26  |         20 |            23.7  | 2026-11-10       |
| XEL      | XEL   | Xcel Energy               | Utilities              | 0.769 |             7 |   79.25  |        125 |             5.32 | 2026-10-29       |

## Siguientes en el ranking (suplentes y candidatos de las próximas semanas)

| symbol   | mt5   | name                                   | sector                 |     M |   n_anomalias |   precio |   acciones |   nocional_usd |   avg_spread_bps | ultimo_informe   | fusiones_SEC   |
|:---------|:------|:---------------------------------------|:-----------------------|------:|--------------:|---------:|-----------:|---------------:|-----------------:|:-----------------|:---------------|
| BA       | BA    | Boeing                                 | Industrials            | 0.801 |             8 |  160.23  |         60 |        9613.8  |             9.01 | 2026-10-27       |                |
| BKR      | BKR   | Baker Hughes                           | Energy                 | 0.744 |             6 |   48.54  |        197 |        9562.38 |            10.04 | 2026-10-28       |                |
| TDG      | TDG   | TransDigm Group                        | Industrials            | 0.739 |             8 | 1295.89  |          7 |        9071.23 |            19.82 | 2026-11-10       |                |
| FIS      | FIS   | Fidelity National Information Services | Financials             | 0.734 |             8 |   24.52  |        391 |        9587.32 |            12.9  | 2026-11-04       |                |
| HBAN     | HBAN  | Huntington Bancshares                  | Financials             | 0.728 |             7 |   13.301 |        720 |        9577.01 |             9    | 2026-10-27       |                |
| CLX      | CLX   | Clorox                                 | Consumer Staples       | 0.719 |             6 |  103.77  |         92 |        9546.84 |            13.28 | 2026-11-02       |                |
| ABT      | ABT   | Abbott Laboratories                    | Health Care            | 0.717 |             8 |  112.18  |         85 |        9535.3  |             8.83 | 2026-11-04       |                |
| SPG      | SPG   | Simon Property Group                   | Real Estate            | 0.709 |             6 |  223.67  |         43 |        9617.81 |            16.57 | 2026-11-06       |                |
| AMZN     | AMZN  | Amazon                                 | Consumer Discretionary | 0.703 |             8 |  273.783 |         35 |        9582.39 |             3.91 | 2026-10-30       |                |
| TSLA     | TSLA  | Tesla, Inc.                            | Consumer Discretionary | 0.691 |             8 |  385.587 |         25 |        9639.68 |             3.28 | 2026-10-22       |                |
