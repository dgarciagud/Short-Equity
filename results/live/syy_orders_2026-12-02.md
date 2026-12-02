# Órdenes SYY semana del 2026-12-02 — Darwinex Zero

Capital 1,000,000 USD (= 1,000,000 USD), corto bruto 0.1× ⇒ objetivo 9,580 USD por valor. Precios de cierre 2026-12-01; momentum hasta 2026-10-31.

Universo: 421 valores del S&P 500 disponibles en Darwinex, 420 con puntuación.

## Órdenes

| Acción | Símbolo MT5 | Acciones | Precio ref. | Nocional USD |
|---|---|---:|---:|---:|
| Cobertura: comprar SPY | SPY | 240 | 739.05 | 177,372 |

Tras las órdenes: 10 cortos por 177,053 USD frente a 240 SPY (177,372 USD).

Si ejecutas todo tal cual, copia `results/live/holdings_tras_ordenes_2026-12-02.csv` a `results/live/_holdings_syy_2026-12-02.csv` (pon las acciones reales si difieren).

## Riesgo por valor (aviso, no modifica las órdenes)

| valor   |   peso_% |   vol_vs_mercado_% |   riesgo_% | más correlacionado   | aviso   |
|:--------|---------:|-------------------:|-----------:|:---------------------|:--------|
| AXON    |     11.1 |               64.7 |       16.8 | CVNA (0.19)          |         |
| CMS     |      9.4 |               29.8 |        4.6 | XEL (0.90)           |         |
| COHR    |     11.7 |               95.6 |       19.6 | NRG (0.34)           |         |
| CVNA    |      9.3 |               56   |       15.3 | MLM (0.31)           |         |
| GPN     |     10.2 |               51.4 |       10.5 | KDP (0.53)           |         |
| KDP     |      9.1 |               37.1 |        4.5 | CMS (0.59)           |         |
| MLM     |     10.1 |               32.4 |        8.6 | CMS (0.42)           |         |
| NRG     |     10.1 |               55.3 |       12.9 | COHR (0.34)          |         |
| WAT     |      9.6 |               28.1 |        3.2 | MLM (0.31)           |         |
| XEL     |      9.3 |               27   |        4.1 | CMS (0.90)           |         |

Volatilidad estimada del libro cubierto: 16.3 % anual (por unidad de corto). Ningún valor supera el 25 % del riesgo.

## Cartera tras las órdenes

| symbol   | mt5   | name                      | sector                 |     M |   n_anomalias |   precio |   acciones |   avg_spread_bps | ultimo_informe   |
|:---------|:------|:--------------------------|:-----------------------|------:|--------------:|---------:|-----------:|-----------------:|:-----------------|
| AXON     | AXON  | Axon Enterprise           | Industrials            | 0.827 |             8 |   351.44 |         56 |            26.54 | 2026-11-06       |
| CMS      | CMS   | CMS Energy                | Utilities              | 0.781 |             7 |    70.53 |        237 |             3.15 | 2026-07-28       |
| COHR     | COHR  | Coherent Corp.            | Information Technology | 0.817 |             8 |   265.86 |         78 |            19.05 | 2026-11-04       |
| CVNA     | CVNA  | Carvana                   | Consumer Discretionary | 0.793 |             8 |    72.94 |        226 |            17.2  | 2026-10-28       |
| GPN      | GPN   | Global Payments           | Financials             | 0.776 |             8 |    93.53 |        193 |            31.13 | 2026-11-05       |
| KDP      | KDP   | Keurig Dr Pepper          | Consumer Staples       | 0.791 |             8 |    34.4  |        469 |             7.41 | 2026-11-09       |
| MLM      | MLM   | Martin Marietta Materials | Materials              | 0.869 |             8 |   540.03 |         33 |            23.39 | 2026-11-04       |
| NRG      | NRG   | NRG Energy                | Utilities              | 0.833 |             6 |   101.53 |        177 |            30.51 | 2026-11-09       |
| WAT      | WAT   | Waters Corporation        | Health Care            | 0.805 |             8 |   469.71 |         36 |            23.7  | 2026-11-10       |
| XEL      | XEL   | Xcel Energy               | Utilities              | 0.772 |             7 |    81.12 |        204 |             5.32 | 2026-10-29       |

## Descartados

Precio > 1,5× el objetivo por valor (1 acción pesa demasiado) o presentación de fusión/OPA ante la SEC en los últimos 180 días:

| symbol   | mt5   | name           | sector    |     M |   n_anomalias |   precio |   acciones |   nocional_usd |   avg_spread_bps | ultimo_informe   |   fusiones_SEC |
|:---------|:------|:---------------|:----------|------:|--------------:|---------:|-----------:|---------------:|-----------------:|:-----------------|---------------:|
| NEE      | NEE   | NextEra Energy | Utilities | 0.776 |             7 |    85.73 |        112 |        9601.76 |             3.25 | 2026-04-23       |            425 |

## Siguientes en el ranking (suplentes y candidatos de las próximas semanas)

| symbol   | mt5   | name                                   | sector                 |     M |   n_anomalias |   precio |   acciones |   nocional_usd |   avg_spread_bps | ultimo_informe   | fusiones_SEC   |
|:---------|:------|:---------------------------------------|:-----------------------|------:|--------------:|---------:|-----------:|---------------:|-----------------:|:-----------------|:---------------|
| BA       | BA    | Boeing                                 | Industrials            | 0.803 |             8 |   173.57 |         55 |        9546.35 |             9.01 | 2026-10-27       |                |
| BKR      | BKR   | Baker Hughes                           | Energy                 | 0.745 |             6 |    49.52 |        193 |        9557.36 |            10.04 | 2026-10-28       |                |
| HUBB     | HUBB  | Hubbell Incorporated                   | Industrials            | 0.737 |             8 |   449.47 |         21 |        9438.87 |            28.09 | 2026-10-28       |                |
| FIS      | FIS   | Fidelity National Information Services | Financials             | 0.733 |             8 |    26.71 |        359 |        9588.89 |            12.9  | 2026-11-04       |                |
| HBAN     | HBAN  | Huntington Bancshares                  | Financials             | 0.729 |             7 |    14.7  |        652 |        9584.4  |             9    | 2026-10-27       |                |
| CLX      | CLX   | Clorox                                 | Consumer Staples       | 0.719 |             6 |   108.91 |         88 |        9584.08 |            13.28 | 2026-11-02       |                |
| ABT      | ABT   | Abbott Laboratories                    | Health Care            | 0.717 |             8 |   104.85 |         91 |        9541.35 |             8.83 | 2026-11-04       |                |
| SPG      | SPG   | Simon Property Group                   | Real Estate            | 0.71  |             6 |   232.45 |         41 |        9530.45 |            16.57 | 2026-11-06       |                |
| AMZN     | AMZN  | Amazon                                 | Consumer Discretionary | 0.703 |             8 |   262.48 |         36 |        9449.28 |             3.91 | 2026-10-30       |                |
| SNPS     | SNPS  | Synopsys                               | Information Technology | 0.692 |             8 |   435.92 |         22 |        9590.24 |            26.22 | 2026-08-26       |                |
