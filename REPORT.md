# "Frog in the pan" en cortos: ¿es mejor ponerse corto en la caída continua o en la caída brusca?

Análisis de estrategias cortas de horizonte **semanal y mensual** sobre acciones del S&P 500,
comparando la teoría *frog in the pan* (FIP, Da, Gurun y Warachka 2014) con el corto en las
acciones que caen de forma más brusca. Incluye el uso de la información sectorial como **señal**
(momentum de industria, difusión lenta líder→rezagado y cliente→proveedor) y como **control de
riesgo** (momentum residual), y las dos soluciones al dilema sectorial (dos sleeves vs meta-modelo).

Código en `src/`, resultados completos en `results/` (todas las tablas en `results/tables.md`,
la parrilla completa en `results/grid_stats.csv`) y gráficos en `figures/`.

---

## 1. Resumen ejecutivo

| Pregunta | Respuesta corta |
|---|---|
| ¿FIP es mejor que cortar las caídas **bruscas**? | **Sí, frente a las caídas por salto** (la mayor caída de 1 día: FIP gana +2 a +6,5 pp/año brutos en las 16 combinaciones de ventana×muestra, t de hasta 3,1) **y frente a la mayor caída reciente** a horizonte semanal o de 1 mes (+2,6 a +11,6 pp/año en semanal, t de hasta 3,7). Los valores que se desploman de golpe **rebotan** y son el peor corto posible. |
| ¿FIP es mejor que el momentum corto clásico o que los perdedores de ID alto? | **Sin evidencia en mis datos, pero el paper sí lo muestra.** En mis muestras la diferencia frente a MOM o DISC es pequeña, de signo variable y casi nunca significativa. Sin embargo, mi muestra sin sesgo (AlgoSeek) solo cubre 5 años y no tiene potencia para detectar el efecto. Da, Gurun y Warachka (2014), con CRSP 1927-2007 sin sesgo, encuentran que los perdedores de caída continua rinden ~6 pp menos en 6 meses que los de caída brusca, también en grandes empresas aunque con menos fuerza (§4). |
| ¿Qué perdedores conviene cortar? (Chen-Pelger-Zhu, CRSP 1967-2016, **sin sesgo**) | **Los perdedores que además están sobrevalorados** según la puntuación de Stambaugh, Yu y Yuan. En el Top 500 por capitalización (≈S&P 500), el corto cubierto con mercado rinde 0,69 %/mes (t=4,6) y los perdedores **no** sobrevalorados, 0,01 %/mes. La propia puntuación SYY (quintil más sobrevalorado) rinde 0,43 %/mes (t=5,8, Sharpe 0,84), y combinada con alta volatilidad idiosincrática, 0,69 %/mes. Funciona sobre todo tras sentimiento inversor alto y sigue funcionando en 2011-2016, después de la muestra del paper (§10). |
| ¿Gana dinero el corto de momentum en sí? | **No, después de costes**, en ninguna de las dos muestras: Sharpe neto entre −0,3 y −0,9 cubriendo con el mercado. Parte es sesgo de supervivencia en la muestra larga, pero también pierde en la muestra *point-in-time* 2017-2021. |
| ¿Sigue funcionando hoy? (S&P 500 histórico 2012-2026, datos SEC) | **Sí, pero de forma modesta.** Con la composición del índice en cada fecha, 10 cortos sobrevalorados cubiertos con SPY ganan +0,47 %/mes neto en Darwinex Zero (t = 2,1) y el quintil sobrevalorado bate al mercado (+0,22 %/mes, t = 2,7). Con los miembros actuales salía ~0: era sesgo de supervivencia. 2017-2021 fue plano y en Classic los swaps se comen más de la mitad (§12.b). Las 3 anomalías de quiebra/emisión que faltaban empeoran el resultado en este universo (§12.c). |
| ¿Semanal o mensual? | **Mensual.** En semanal la rotación (36-85 % por semana) cuesta 5-10 pp/año y la reversión a 1 semana castiga a los cortos. |
| Sector como **señal** | El doble filtro (FIP dentro de sector perdedor) **mejora** el FIP mensual: Sharpe −0,28 → +0,06 en Yahoo 1 m, y +0,19 si el sector también cae de forma gradual (ID sectorial bajo). Pero lo hace con la mitad de nombres y más volatilidad, y el momentum sectorial puro (11 sectores GICS) **no** funciona solo. |
| Difusión lenta | **Existe en la muestra larga.** Líderes → rezagados: t=2,0 (mensual). Clientes → proveedores: t=1,9 (mensual) y 2,6 (semanal). Condicionar mejora mucho el corto relativo, pero no lo vuelve rentable en este universo. |
| Momentum **residual** (control de riesgo) | **Confirmado**: la volatilidad baja ~25-45 %, la β al factor momentum ~40 %, el MaxDD pasa de −82 % a −62 % y las pérdidas en los crashes de momentum se reducen ~40 % (FIP −13,6 % → RFIP −8,4 % de media). |
| Cobertura "a lo Darwinex" con largos fuertes del sector | **Cuidado**: comprar las fuertes del sector **duplica la apuesta a momentum** (β MOM 0,8 → 1,0, más pérdidas en crashes: −41 % en abril de 2009). Mejor cubrir con la cesta del sector o con largos elegidos por otra señal. |
| Dilema: ¿dos sleeves o meta-modelo? | El **meta-modelo** es lo único con Sharpe neto **positivo** fuera de muestra a horizonte mensual (0,15-0,43; ridge 6-1 m t=2,0, 1-0 m t=1,95). Las variables sectoriales **no** aportan de forma robusta. Los dos sleeves no arreglan nada porque el sleeve sectorial pierde. |

**Conclusión práctica.** Si vas a cortar, corta la **caída continua** (FIP) y **nunca** la caída
brusca de un día. Hazlo **mensual**, sobre el **retorno residual** (sin beta ni sector) para
sobrevivir a los crashes de momentum. Usa el sector y la cadena de suministro como **features**
de un modelo de ranking, no como filtros duros. Y no esperes que el corto de momentum en grandes
valores de EE. UU. sea por sí solo una fuente de alfa: su valor está en ser una cobertura con
expectativa cercana a cero, o en combinarse con un meta-modelo.

---

## 2. Datos (del repositorio ML4T y sus librerías)

| Muestra | Fuente | Periodo | Universo | Sesgo |
|---|---|---|---|---|
| **AlgoSeek PIT** | `data/equities/market/sp500/daily_bars.parquet` del repo [stefan-jansen/machine-learning-for-trading](https://github.com/stefan-jansen/machine-learning-for-trading) | 2017-01 a 2021-12 | 638 valores, miembros del S&P 500 **día a día** (~505) | Sin sesgo de supervivencia. `close × adj_factor` = precio de retorno total (splits y dividendos) |
| **Yahoo larga** | Yahoo Finance (el proveedor de `ml4t-data`), `src/download_long_sample.py` | 2004-01 a 2026-09 | 514 miembros **actuales** del S&P 500 | **Con sesgo de supervivencia** (ver §8) |
| Factores | Ken French vía `ml4t.data.providers.fama_french.FamaFrenchProvider` | diario | FF5 + MOM | – |
| Sectores | GICS de Wikipedia (miembros actuales) + mapeo manual de los 223 que salieron (`data/sector_map_supplement.csv`) | estático | 11 sectores | Clasificación actual, no histórica |
| Cliente→proveedor | Mapa curado a mano a partir de las divulgaciones de "major customers" de los 10-K (`src/data.py: CUSTOMER_SUPPLIER`) | estático | ~45 proveedores | Ilustrativo. El grafo extraído por LLM del capítulo 23 del repo resultó demasiado ruidoso (p. ej. "AbbVie → proveedor TSMC") |

El dataset sin sesgo y con más historia del repo (`us_equities`, Quandl WIKI 1962-2018) requiere una
API key gratuita de NASDAQ Data Link que no estaba disponible en este entorno. Es el siguiente paso
natural (§10).

---

## 3. Metodología

**Señales** (`src/signals.py`). Todas se calculan con información disponible al cierre del día de rebalanceo.

* **PRET**: retorno acumulado de la ventana de formación.
* **ID** (*information discreteness*) = `signo(PRET) × (%días negativos − %días positivos)`. En un perdedor, un ID bajo (muy negativo) significa que la caída llegó en muchos días pequeños: la **rana en la olla**. Un ID alto significa que la caída se concentró en pocos saltos grandes: información **discreta** o brusca.
* Ventanas **mensuales**: 12-1, 6-1, 3-0 y 1-0 meses. **Semanales**: 52-1, 26-1, 13-1 y 4-1 semanas (siempre saltando la última semana).
* **Residual**: β al mercado EW y al sector (sector − mercado), estimadas sin constante con 252 días. El residuo da `rPRET = Σe/σ(e)` (Blitz, Huij y Martens 2011) y `rID` sobre los signos de e.
* **Sector**: índice EW de cada sector GICS. Sobre él se calcula su PRET, su retorno a 1 mes y su **ID sectorial** (un sector que cae de forma gradual es otra rana en la olla).
* **Líder→rezagado**: dentro de cada sector, el 30 % con mayor volumen en dólares (63 días, aproximación al tamaño) son los líderes y el 30 % menor, los rezagados. La señal es el retorno de los líderes en el último periodo.
* **Cliente→proveedor**: retorno a 1 mes de la cesta de clientes de cada proveedor.

**Carteras cortas** (equiponderadas, rebalanceo al cierre del último día de mes o de semana):

| Nombre | Definición |
|---|---|
| MOM | quintil inferior de PRET |
| **FIP** | MOM ∩ tercil de **ID más bajo** (caída continua) |
| DISC | MOM ∩ tercil de **ID más alto** (caída brusca según DGW) |
| JUMP | MOM ∩ tercil con la **peor caída de un solo día** |
| CRASH | decil con la **mayor caída en el último periodo** (mes o semana) |
| FIP + sector… | FIP ∩ sector entre los 3 peores (misma ventana / 1 mes) o sector "rana" (PRET<0 e ID sectorial bajo) |
| RMOM / RFIP / RDISC | igual que las anteriores, sobre rPRET / rID |
| Rezagados con líderes débiles | rezagados de los 3 sectores cuyos líderes cayeron más |
| Proveedores con clientes débiles | proveedores en el tercil con peor retorno de clientes |

**Coberturas**:
* **mercado**: largo en el universo EW.
* **sector EW**: largo en la cesta EW de los mismos sectores, con los mismos pesos sectoriales que el corto.
* **par**: largo en el quintil más fuerte dentro de cada sector shorteado. Es la cobertura propuesta para Darwinex sin CFD de ETFs sectoriales.

**Costes**: 10 pb por unidad de nocional operado en cada pata, más 1 %/año de préstamo o financiación del corto. Se muestran también resultados brutos (`ls_bruto`).

**Evaluación**: Sharpe, t de Newey-West, alfa FF5+MOM, β al factor MOM, MaxDD, asimetría y retorno medio en los **10 peores periodos del factor momentum** (crashes).

---

## 4. Resultado central: FIP vs caídas bruscas

![Sharpe FIP vs brusco](figures/fig1_sharpe_fip_vs_brusco.png)

**Yahoo 2004-2026, 12-1 meses, cubierto con mercado, neto:**

| Estrategia | Ret %/a | Vol %/a | Sharpe | Alfa FF6 %/a | β MOM | MaxDD % | Crashes MOM % |
|---|---:|---:|---:|---:|---:|---:|---:|
| MOM (quintil perdedor) | −4,0 | 10,7 | −0,38 | −5,3 | 0,59 | −67,5 | −9,4 |
| **FIP (ID bajo)** | −5,8 | 15,4 | −0,37 | −7,8 | 0,79 | −82,2 | −13,6 |
| DISC (ID alto) | −3,7 | 8,8 | −0,42 | −4,5 | 0,42 | −61,5 | −6,1 |
| JUMP (peor día) | −10,3 | 15,6 | −0,66 | −11,6 | 0,71 | −92,4 | −13,4 |
| CRASH (mayor caída último mes) | −5,3 | 11,4 | −0,47 | −4,4 | 0,28 | −77,7 | −6,9 |

**Test directo**: retorno del corto FIP menos el del corto rival, bruto. Cada celda es la diferencia en % anual con la t de Newey-West entre paréntesis.

| | 12-1m | 6-1m | 3-0m | 1-0m | 52-1w | 26-1w | 13-1w | 4-1w |
|---|---|---|---|---|---|---|---|---|
| Yahoo FIP − JUMP | **4,9 (3,1)** | **6,0 (3,0)** | 2,0 (1,1) | **5,6 (2,9)** | **6,0 (3,1)** | **6,5 (2,8)** | 3,5 (1,8) | **6,3 (2,8)** |
| Yahoo FIP − CRASH | −1,5 (−0,5) | −2,7 (−1,0) | −3,5 (−1,5) | **2,6 (2,1)** | 6,2 (1,7) | 6,6 (1,95) | 4,7 (1,5) | **11,6 (3,7)** |
| Yahoo FIP − DISC | −2,2 (−1,0) | −1,3 (−0,7) | −2,4 (−1,1) | 1,8 (0,9) | −2,1 (−0,8) | 0,0 (0,0) | −1,7 (−0,7) | **5,8 (2,7)** |
| Yahoo FIP − MOM | −1,3 (−1,0) | −1,3 (−1,1) | −1,9 (−1,4) | 1,5 (1,3) | −0,8 (−0,6) | 0,6 (0,4) | −1,1 (−0,8) | **3,6 (3,0)** |
| AlgoSeek FIP − JUMP | 1,8 (0,5) | 4,9 (1,2) | 3,6 (1,0) | 5,8 (1,4) | 4,1 (0,7) | 5,0 (1,0) | 1,8 (0,4) | 0,1 (0,0) |
| AlgoSeek FIP − CRASH | −0,7 (−0,1) | **8,9 (2,3)** | 5,8 (1,4) | 3,0 (1,5) | −3,2 (−0,3) | 4,1 (0,5) | −1,3 (−0,2) | 2,2 (0,3) |
| AlgoSeek FIP − DISC | −2,1 (−0,4) | −0,5 (−0,1) | −2,5 (−0,5) | −2,2 (−0,8) | −4,2 (−0,6) | −3,7 (−0,9) | −5,2 (−1,1) | 1,8 (0,6) |

**Lectura:**
1. **"Caer de golpe" es el peor corto.** Los perdedores con la mayor caída de un día (JUMP) rinden peor que los FIP en **las 16 combinaciones**. En la muestra larga la diferencia es de 2-6,5 pp/año y significativa en 6 de 8 ventanas. Es coherente con la sobrerreacción a noticias discretas y con el *gap reversal*.
2. **La mayor caída reciente revierte a corto plazo.** El decil que más cayó la última semana o el último mes (CRASH) es especialmente malo a horizonte semanal, por la reversión de corto plazo de Lehmann y Jegadeesh. Con ventanas largas (3-12 meses) la diferencia desaparece.
3. **El efecto FIP de DGW (FIP mejor que DISC dentro de los perdedores) no aparece** en grandes valores del S&P 500. Lo esperable: DGW lo documentan en el universo CRSP completo, y en *large caps* con alta cobertura de analistas la atención limitada pesa menos.
4. **FIP concentra más riesgo de crash**: β MOM 0,79 frente a 0,42 de DISC, y −37 % en abril de 2009. La caída continua es justo lo que más rebota cuando el mercado gira (los "perdedores de alta beta").

**Contraste con el paper original.** Da, Gurun y Warachka (2014, RFS, tabla 2, CRSP 1927-2007 sin sesgo, quintiles de PRET 12-1 × quintiles de ID, mantenimiento 6 meses):

* Los perdedores de caída continua rinden **3,62 %** en 6 meses y los de caída brusca, **9,60 %**.
* Los ganadores apenas cambian con el ID. El efecto FIP está sobre todo **en el lado corto**.
* En empresas grandes (top 30 %, desde 1980) los perdedores pasan de 6,41 % (brusco) a 3,45 % (continuo). El spread de momentum continuo − discreto es de 4,92 % (t=3,11).

Mis muestras no reproducen la ventaja de FIP frente a DISC, y hay varias razones: AlgoSeek solo cubre 5 años, Yahoo tiene sesgo de supervivencia, uso terciles en vez de quintiles, mantengo 1 mes en vez de 6, y el periodo incluye el crash de 2009.

![Acumulado 12-1m](figures/fig2_acumulado_yahoo_12-1m.png)

---

## 5. El sector como señal

### 5.1 Momentum sectorial y doble filtro

![Filtro sectorial](figures/fig3_filtro_sectorial_yahoo.png)

| Yahoo, neto, cubierto con mercado | 12-1m Sharpe | 1-0m Sharpe | Nº cortos (1-0m) |
|---|---:|---:|---:|
| FIP solo | −0,37 | −0,28 | 30 |
| FIP + sector perdedor (ventana o 1 mes)¹ | −0,22 / −0,31 | **+0,06** | 14 |
| FIP + sector "rana" (sector PRET<0 e ID sectorial bajo) | −0,38 | **+0,19** | 16 |
| Momentum sectorial L/S 3 vs 3 (1 mes) | −0,17 | −0,16 | – |
| *AlgoSeek 1-0m: FIP → FIP + sector "rana"* | | −0,56 → **+0,11** | 16 |

¹ Con ventana de 1 mes, "misma ventana" y "1 mes" coinciden.

* El **doble filtro mejora el FIP** a 1 mes en ambas muestras. La mejor variante es la que tú proponías, **sector que también cae de forma gradual**: Sharpe +0,19 en Yahoo y +0,11 en AlgoSeek. A cambio, la volatilidad sube de ~10 % a ~16 % porque la cartera tiene la mitad de nombres.
* En 12-1 meses el filtro ayuda poco, y en semanal no ayuda (los costes dominan).
* El **momentum sectorial puro con 11 sectores GICS no funciona** en 2004-2026 (Sharpe −0,16 a −0,24). Moskowitz y Grinblatt usan unas 20 industrias más finas, y el efecto se ha debilitado tras su publicación. Para replicarlo bien harían falta industrias o subindustrias GICS históricas.

### 5.2 Difusión lenta

**Fama-MacBeth** (coeficiente del retorno del líder o del cliente en el periodo t sobre el retorno en t+1):

| Muestra | Test | coef | t NW |
|---|---|---:|---:|
| Yahoo mensual | líder → rezagado (sector) | 0,050 | **2,04** |
| Yahoo mensual | cliente → proveedor | 0,041 | **1,92** |
| Yahoo semanal | líder → rezagado | 0,021 | 1,45 |
| Yahoo semanal | cliente → proveedor | 0,013 | **2,60** |
| AlgoSeek (mensual/semanal) | ambos | 0,01-0,04 | <1,2 (solo 5 años) |

Los signos coinciden con Hou (2007) y Cohen y Frazzini (2008). Como estrategia corta (Yahoo 1-0m):

| | Sharpe neto |
|---|---:|
| Rezagados (todos) | −1,74 |
| **Rezagados con líderes débiles** | **−0,55** |
| Proveedores (todos) | −0,16 |
| **Proveedores con clientes débiles** | **+0,04** |

El condicionamiento a líderes o clientes débiles **mejora mucho** el corto. Con todo, el corto
absoluto sigue en negativo, en buena parte por el sesgo de supervivencia: los "pequeños" del
S&P 500 de hoy fueron, por construcción, ganadores. En **autos** (GM, F → APTV, BWA, DLPH, GT) el
mapa es pequeño y no permite un test aislado, pero tu conocimiento del sector es justo lo que
permitiría ampliar el grafo cliente→proveedor, que es la parte con más señal.

---

## 6. El sector como control de riesgo: momentum residual

![Residual](figures/fig4_residual_yahoo_12-1m.png)

| Yahoo 12-1m, neto | Vol %/a | Sharpe | β MOM | MaxDD % | Crashes MOM % |
|---|---:|---:|---:|---:|---:|
| MOM, cubierto con mercado | 10,7 | −0,38 | 0,59 | −67,5 | −9,4 |
| **RMOM**, cubierto con mercado | **7,2** | −0,23 | **0,36** | **−42,2** | **−5,1** |
| FIP, cubierto con mercado | 15,4 | −0,37 | 0,79 | −82,2 | −13,6 |
| **RFIP**, cubierto con mercado | **11,6** | −0,27 | **0,50** | **−61,9** | **−8,4** |
| RFIP, par (largo fuertes del sector) | 16,9 | −0,10 | 0,85 | −74,9 | −12,5 |

En AlgoSeek 12-1m (*point-in-time*) el RFIP pasa a Sharpe **+0,12** (FIP −0,53), con la volatilidad bajando de 19,4 % a 11,2 % y el MaxDD de −42 % a −20 %.

![Crashes](figures/fig5_crashes_yahoo_12-1m.png)

* **Se confirma Blitz, Huij y Martens**: quitar beta y sector reduce la volatilidad entre un 25 % (FIP) y un 33 % (MOM), la exposición al factor momentum ~40 % y las pérdidas medias en los 10 peores meses del momentum ~40 %. Los rebotes violentos de los perdedores (abril de 2009, noviembre de 2020, enero de 2023) son sectoriales o de beta alta, y el residual los esquiva en parte.
* **La cobertura con las fuertes del sector (par) es un arma de doble filo.** Mejora el Sharpe en la muestra larga, pero **aumenta** la volatilidad y la exposición al momentum (β MOM 0,85-1,03). Un par "corto perdedor / largo ganador" es momentum puro, y en abril de 2009 perdió un 41 %. Si en Darwinex cubres con largos del mismo sector, elige esos largos por algo **distinto** del momentum (cesta del sector, baja volatilidad o predicción del modelo) o dimensiona pensando en los crashes.

---

## 7. El dilema: dos sleeves vs un libro con meta-modelo

![Dilema](figures/fig6_dilema_sleeves_metamodelo.png)

* **Dos sleeves**: corto RFIP neutral al sector más una pierna de momentum sectorial L/S 1 mes, cada uno con objetivo de volatilidad (vol realizada de los 12 periodos anteriores) y presupuesto de riesgo 75/25. **No funciona** aquí, porque el sleeve sectorial tiene Sharpe −0,27 y no diversifica lo bastante. 12-1m: −0,25 (neutral) / −0,06 (par).
* **Un libro con meta-modelo** (walk-forward: entrenamiento expansivo, reentreno anual, sin mirar al futuro). Variables en rango transversal: PRET, ID, peor día, último retorno, volatilidad, rPRET, rID, cliente, líder o rezagado y, opcionalmente, PRET, ID y retorno a 1 mes del sector y retorno de los líderes. El objetivo es el rango del retorno siguiente. Se ponen cortos en el quintil inferior de la predicción y se cubren con el quintil superior del mismo sector.

| Yahoo, Sharpe neto fuera de muestra 2008-2026 | 12-1m | 6-1m | 1-0m |
|---|---:|---:|---:|
| Filtro duro FIP (mercado) | −0,43 | −0,67 | −0,34 |
| Filtro duro FIP + sector perdedor 1 m | −0,21 | −0,22 | +0,12 |
| Dos sleeves 75/25 (neutral sector) | −0,25 | −0,25 | −0,82 |
| Meta-modelo ridge **sin** sector, par | **0,24** | **0,42** (t 2,0) | **0,43** (t 1,95) |
| Meta-modelo ridge **con** sector, par | 0,15 | 0,19 | 0,35 |
| Meta-modelo LightGBM **con** sector, par | **0,29** | 0,13 | 0,06 |
| Meta-modelo LightGBM **sin** sector, par | 0,16 | 0,09 | 0,05 |

* El **meta-modelo es claramente mejor que cualquier filtro duro**: pasa de Sharpe −0,2/−0,7 a +0,15/+0,43. Además su pata larga no está elegida por momentum, así que no dobla la apuesta y su retorno medio en los crashes es ≈0 en lugar de −5 % a −14 %.
* **Las features sectoriales no aportan de forma robusta**: con ridge empeoran algo, con LightGBM mejoran en 12-1m. Es decir, el modelo no necesita la etiqueta "sector perdedor" si ya tiene el residual y el ID.
* En **semanal** todo es negativo después de costes, y en AlgoSeek semanal (solo ~51 semanas fuera de muestra) también.

---

## 8. Sesgo de supervivencia: cuánto pesa

Mismas estrategias, mismo periodo (2017-12 a 2021-11), dos universos:

| 12-1m, bruto | Retorno anual de los perdedores (AlgoSeek PIT) | (Yahoo actuales) |
|---|---:|---:|
| MOM | 20 % | 24 % |
| FIP | 23 % | 29 % |
| CRASH | 24 % | 29 % |

Los perdedores de la muestra "actual" rinden **3-8 pp/año más**: son los que se recuperaron y siguen en el índice. Por tanto, **los resultados absolutos de la muestra larga infravaloran a los cortos**. Las comparaciones relativas (FIP vs JUMP o CRASH, residual vs bruto, meta-modelo vs filtro) son más fiables, aunque no inmunes. 2017-2021 fue además un periodo malo para los cortos de momentum: el rally de 2020-21 llevó a los perdedores a ganar un 20 %+ anual.

---

## 9. Recomendaciones para implementar (Darwinex o similar)

1. **Horizonte mensual**, formación 6-1 o 12-1 meses, más una variante de 1 mes con filtro sectorial. Descartar el semanal salvo con costes muy bajos.
2. **Ranking sobre el retorno residual** (sin beta ni sector) e **ID residual**: reduce a la mitad el riesgo de crash.
3. **Nunca shortear tras un desplome de 1 día** (JUMP) ni el top de caída de la última semana (CRASH): excluirlos explícitamente del corto es probablemente el uso más claro del ID.
4. **Sector y cadena de suministro como features** de un meta-modelo, no como filtros duros. Ampliar el mapa cliente→proveedor (autos y semis) es donde tu conocimiento sectorial puede añadir señal.
5. **Cobertura**: preferir la cesta del sector, o largos elegidos por el modelo, frente a "las más fuertes por momentum". Si solo hay acciones, limitar la β al factor MOM del libro.
6. **Gestión de riesgo**: objetivo de volatilidad con la vol realizada y vigilancia de los crashes de momentum (rallies tras mercados bajistas: 2009, noviembre de 2020, enero de 2023).

## 10. Puntuación de sobrevaloración de Stambaugh, Yu y Yuan con datos sin sesgo (Chen-Pelger-Zhu)

**Datos.** Panel de Chen, Pelger y Zhu (2020), el dataset `firm_characteristics` del repo ML4T. Procede de CRSP y Compustat, **incluye empresas excluidas de bolsa** y cubre 1967-2016: 1,22 M acciones-mes, entre 430 y 2.800 acciones por mes (mediana 2.200). Cada fila contiene características del mes anterior (rangos transversales en [−0,5; 0,5]) y el **retorno en exceso** del mes, así que no hay mirada al futuro. Lo verifiqué: ST_REV de la fila t es el rango del retorno de la fila t−1, y la fila de octubre de 1987 tiene un retorno medio de −29,7 %. Los identificadores son anónimos, no hay sector y la frecuencia es mensual, así que **no se puede calcular el ID diario de FIP**. Por eso esta parte es complementaria.

**Construcción** (`src/cpz_mispricing.py`). De las 11 anomalías de SYY (2015) están disponibles 8: emisión neta de acciones (NI), accruals (AC), activos operativos netos (NOA), momentum (r12_2), rentabilidad bruta (PROF), crecimiento de activos (Investment), ROA e inversión sobre activos (DPI2A). Faltan dificultades financieras (CHS), O-score y emisión compuesta. Cada una se orienta para que un percentil alto signifique sobrevaloración, y **M = media de los 8 percentiles**. El corto es el quintil más alto de M, en carteras equiponderadas. Universos: todas las acciones, top 30 % por capitalización (LME), **Top 500 por capitalización (≈S&P 500)** y top 10 %.

Las 8 anomalías apuntan en la dirección esperada, salvo ROA, que en ponderación igual no da alfa en la muestra completa (con FF3 sí en 1967-1986). M combinada: L/S 1,03 %/mes (t=8,4), alfa FF3 1,11 %/mes (t=9,6), frente a 1,48 %/mes con deciles ponderados por capitalización en el paper.

![Cortos SYY](figures/fig7_cpz_cortos_syy.png)

**Qué es cada universo.** Los porcentajes de tamaño son relativos al universo de CPZ, no a todo el mercado. CPZ solo incluye acciones con todas sus características disponibles: entre 430 y 2.800 al mes, con una media de ~2.000. Por eso:

| Universo | Nº de acciones/mes (media; rango) | Equivalencia aproximada |
|---|---|---|
| Top 30 % por capitalización | ~610 (130-850) | Algo más amplio que el S&P 500 |
| **Top 500 por capitalización** | **500** | **≈ S&P 500 (mismo número de valores, los 500 más grandes cada mes)** |
| Top 10 % | ~200 (40-280) | ≈ S&P 100-200, megacaps |

Antes de 1987 el universo de CPZ es pequeño, y el top 30 % tiene menos de 500 valores. En esos años el "Top 500" incluye empresas medianas.

**Corto cubierto con el mercado EW, 1967-2016, Top 500 por capitalización (≈S&P 500):**

| Corto | %/mes | t | Alfa FF3 | Alfa FF6 (con MOM) | Sharpe bruto | Crashes MOM (10 peores meses) | Nº valores |
|---|---:|---:|---:|---:|---:|---:|---:|
| Perdedores de momentum (Q1 r12_2) | 0,37 | 3,2 | 0,53 | −0,02 | 0,44 | −9,2 % | 100 |
| Perdedores **no** sobrevalorados (M ≤ Q3) | 0,01 | 0,1 | 0,15 | −0,29 | 0,01 | −9,1 % | 39 |
| **Perdedores Y sobrevalorados (Q5 M)** | **0,69** | 4,6 | 0,87 | 0,25 (t 2,4) | 0,65 | −9,4 % | 37 |
| SYY M: Q5 sobrevaloradas | 0,43 | 5,8 | 0,49 | 0,27 (t 4,4) | **0,84** | **−2,0 %** | 100 |
| SYY M sin momentum: Q5 | 0,33 | 4,5 | 0,36 | 0,25 (t 3,9) | 0,69 | **−0,3 %** | 100 |
| **Sobrevaloradas + alta IVOL** | **0,69** | 4,2 | 0,78 | 0,34 (t 2,7) | 0,58 | −5,3 % | 30 |

Comparación de los cortos principales (%/mes, t entre paréntesis) en los tres tamaños:

| Corto cubierto con mercado | Top 30 % | Top 500 | Top 10 % |
|---|---:|---:|---:|
| Perdedores de momentum | 0,34 (3,0) | 0,37 (3,2) | 0,26 (2,2) |
| Perdedores Y sobrevalorados | 0,71 (4,9) | 0,69 (4,6) | 0,50 (3,0) |
| SYY M: Q5 | 0,44 (6,0) | 0,43 (5,8) | 0,37 (4,6) |
| Sobrevaloradas + alta IVOL | 0,77 (4,8) | 0,69 (4,2) | 0,66 (3,8) |

El Top 500 da prácticamente lo mismo que el top 30 %. En las ~200 megacaps los efectos se reducen entre un 15 y un 30 %, pero siguen siendo significativos. La excepción es el alfa FF6 de "perdedores y sobrevalorados", que en megacaps cae a 0,04 (t 0,3).

![Acumulado](figures/fig10_cpz_acumulado_grandes.png)

**Lectura:**
1. **Todo el valor del corto de momentum está en los perdedores sobrevalorados.** Los perdedores que el resto de anomalías no considera sobrevalorados no rinden nada como corto y caen igual en los crashes. Es justo lo que predicen SYY: la parte de la anomalía que funciona en corto es la sobrevaloración que el arbitraje no puede corregir.
2. **La puntuación M sin momentum es el corto más estable**: Sharpe 0,77 y casi nada de pérdida en los crashes de momentum (−0,3 %). Es un buen complemento diversificador del corto FIP.
3. **Volatilidad idiosincrática** (tabla 5×5 como en SYY 2015): en el quintil más sobrevalorado del Top 500, el alfa FF3 va de −0,03 % (IVOL baja) a **−0,74 %/mes (IVOL alta, t=−4,6)**. La diferencia IVOL alta − baja es −0,71 %/mes (t=−3,6). En el quintil infravalorado no hay efecto. Es la asimetría del arbitraje: cortar es caro y arriesgado, sobre todo con alta volatilidad, así que la sobrevaloración persiste.

![Mispricing x IVOL](figures/fig8_cpz_mispricing_x_ivol.png)

4. **Sentimiento (Baker-Wurgler ortogonalizado, mes anterior por encima o por debajo de la mediana):**

| Top 500, corto cubierto con mercado | Tras sentimiento ALTO | Tras sentimiento BAJO | Diferencia (t) |
|---|---:|---:|---:|
| Perdedores de momentum | 0,39 | 0,34 | 0,05 (0,2) |
| SYY M: Q5 | 0,59 | 0,27 | **0,32 (2,3)** |
| Perdedores Y sobrevalorados | 0,88 | 0,51 | 0,36 (1,2) |
| Sobrevaloradas + alta IVOL | **1,13** | 0,25 | **0,87 (2,8)** |

Se reproduce el resultado de SYY (2012): **los cortos de sobrevaloración rinden sobre todo tras sentimiento alto**. El momentum puro, en cambio, no depende del sentimiento.

![Sentimiento](figures/fig9_cpz_sentimiento.png)

5. **Fuera de la muestra del paper (2011-2016, Top 500):** M Q5 0,47 %/mes (t=1,9), M sin momentum 0,47 (t=2,1), perdedores y sobrevalorados 0,86 (t=1,8), sobrevaloradas + alta IVOL 1,04 (t=2,2), perdedores de momentum 0,27 (t=1,0) y perdedores no sobrevalorados −0,28. Solo son 6 años, pero el patrón se mantiene.
6. **Costes.** La rotación mensual es del 13 % para M Q5 y del 27-56 % para los cortos con momentum o IVOL. Con 10 pb por operación, el Sharpe neto aproximado de M Q5 en el top 30 % pasa de 0,88 a 0,83. No incluye el coste de préstamo, que en acciones sobrevaloradas con alta IVOL puede ser alto (Drechsler y Drechsler, 2014).

**Implicaciones para la estrategia corta:**
* **Filtrar el corto FIP o de momentum por la puntuación M**: cortar solo perdedores que además estén en el quintil sobrevalorado. Duplica el retorno del corto y deja un alfa FF6 positivo, que el momentum solo no tiene.
* Añadir un **sleeve M sin momentum**: corto estable, con poca exposición a los crashes de momentum.
* **Escalar el tamaño de los cortos con el sentimiento** (índice Baker-Wurgler o un proxy actual) y priorizar los nombres sobrevalorados con alta volatilidad idiosincrática, vigilando el coste de préstamo.
* Para aplicarlo hoy al S&P 500 hacen falta fundamentales trimestrales (Compustat o SEC XBRL) para calcular las 8-11 anomalías en tiempo real. Los datos de CPZ terminan en 2016.

---

## 11. Ejecución en Darwinex Classic (CFD, cuenta de 1.900 €)

**Costes reales medidos en MT5** (`tools/SpreadHistory.mq5`, ticks del 8 al 16 de octubre de 2026, `data/darwinex/spread_history.csv`):

* **Swaps de los CFD de acciones y ETF** (modo interés anual sobre el precio, /360 por día, triple el viernes): largo **−5,50 %/año** y corto **+2,10 %/año**. Un libro con la misma exposición larga que corta paga en neto **−3,4 %/año ≈ −0,29 %/mes**.
* **Spread en las 420 acciones del S&P 500 disponibles** (de 503): mediana de **16 pb completos** (8 pb a cada lado), percentil 75 de 23 pb y percentil 90 de 30 pb. Energía, utilities y consumo básico rondan 7-9 pb; salud, inmobiliario y materiales, 19-20 pb. Los **ETF y el índice** son mucho más baratos: SPY 0,5 pb, QQQ 0,5 pb, SP500 0,8 pb.
* **Comisión:** 0,02 USD por acción y orden (~1,3 pb al precio mediano de 157 $). **Retención** del 15 % en dividendos de posiciones largas. **Margen** del 20 %, con stop-out al 50 % de nivel de margen.

**Backtest neto** (`src/darwinex_sim.py`, Top 500 de CPZ, 1967-2016, rebalanceo mensual). Cada mes se cortan las N más sobrevaloradas según M; la cobertura es el mercado EW (proxy de SPY o del CFD SP500) o las N más infravaloradas. Escenario con 8 pb a cada lado, y entre paréntesis con 12 pb:

| N = 10 por lado | %/mes neto | t | Sharpe | Drawdown máx. | Desde 2000, %/mes |
|---|---:|---:|---:|---:|---:|
| **SYY M: corto sobrevaloradas / largo infravaloradas** | **1,09 (1,06)** | 4,6 | **0,65 (0,63)** | −53 % | 0,68 |
| **SYY M: corto sobrevaloradas / largo SPY** | **0,67 (0,65)** | 3,7 | 0,53 (0,51) | **−36 %** | 0,69 |
| Perdedores y sobrevalorados / largo infravaloradas | 1,11 (1,07) | 4,0 | 0,59 | −80 % | 0,57 |
| Sobrevaloradas + alta IVOL / largo infravaloradas | 0,91 (0,85) | 3,3 | 0,45 | −82 % | 0,51 |
| SYY M, solo corto | 0,18 (0,16) | 0,6 | 0,08 | −82 % | 0,22 |

Los spreads reales (más anchos de lo supuesto) se compensan en parte con unos swaps algo menores que los redondeados de la web. **La recomendación es la puntuación SYY con 10 posiciones por lado.** Para minimizar el drawdown, corto en las 10 más sobrevaloradas y largo en SPY o en el CFD SP500. Para maximizar retorno y Sharpe, largo en las 10 más infravaloradas. Las variantes con momentum o alta IVOL concentradas en 10 valores tienen drawdowns inaceptables (−80 %). Ponerse solo corto no compensa.

**Dimensionado (1.900 € ≈ 2.150 $):**
* Con 1× por lado: ~215 $ por acción corta y un largo de 3 SPY (~2.290 $) o 0,03 lotes del CFD SP500. Margen usado ≈ 20 % × 4.400 $ ≈ 880 $, con un nivel de margen del ~245 %.
* No pasar de 1,5× por lado: el peor mes histórico es del −15 % al −22 %, y el drawdown, del −36 % al −53 %.
* Mínimo 1 acción: 98 de las 420 acciones cotizan por encima de 300 $. Entre las candidatas, priorizar precios bajos o asumir pesos desiguales.


### 11.b Darwinex Zero (sin swaps)

Darwinex Zero no aplica swaps; el resto de condiciones son las mismas: comisión, retención del 15 % en dividendos largos, cargo de dividendos en cortos y stop-out al 50 %. Sin swaps desaparece el −0,29 %/mes del libro largo/corto. Un corto sin cobertura tampoco cobra interés por el efectivo de la venta, y pierde el tipo del T-bill frente a una venta en corto real.

| N = 10 por lado (8 pb por lado; entre paréntesis, 12 pb) | %/mes neto | Sharpe | Drawdown máx. | Desde 2000 |
|---|---:|---:|---:|---:|
| **SYY M: corto sobrevaloradas / largo infravaloradas** | **1,38 (1,35)** | **0,82** | −49 % | 0,97 |
| **SYY M: corto sobrevaloradas / largo SPY** | **0,96 (0,94)** | 0,75 | **−28 %** | 0,98 |
| Perdedores y sobrevalorados / largo infravaloradas | 1,40 (1,36) | 0,74 | −73 % | 0,86 |
| SYY M, solo corto | −0,08 | −0,04 | −94 % | 0,23 |

**Coste de préstamo de las acciones en corto.** Ni las condiciones que facilitaste ni la documentación pública de Darwinex mencionan una comisión de préstamo (*borrow fee*) explícita para los CFD de acciones. En Classic el coste del corto va dentro del swap. En una cuenta real ese coste suele ser de 0,25-0,5 %/año para acciones fáciles de prestar y de varios puntos para las difíciles, justo las más sobrevaloradas y con alta IVOL. Sensibilidad para "SYY M / largo SPY" en Zero: con un coste implícito de 1 %/año, 0,88 %/mes; con 3 %/año, 0,71 %/mes. El riesgo práctico más relevante es otro: que el valor **no esté disponible para cortar**. En ese caso hay que sustituirlo por el siguiente candidato de la lista.

### 11.c Revisión semanal y bandas de tolerancia (`src/buffer_sim.py`)

Probé sobre CPZ (Top 500, 10 posiciones) una regla con banda: se entra al llegar al top 10 y solo se sale al caer por debajo del puesto 15-40, opcionalmente con un límite de cambios al mes. La banda **reduce la rotación a la mitad** (de 2,4 a 1-1,2 nombres al mes), pero **empeora el resultado**. En Darwinex Zero cubierto con SPY, el retorno baja de 0,96 %/mes sin banda a 0,82-0,91 % con banda, y el Sharpe de 0,75 a 0,65-0,75. Con estos costes de operación (0,04 %/mes) compensa más tener siempre el ranking fresco que ahorrar operaciones. Limitar a 2 cambios al mes cuesta unos 0,1 %/mes.

**Regla operativa:** revisar el ranking **cada semana** con los precios y los informes nuevos de la SEC, **sin banda**: se mantiene el top 10, y como mucho se hacen 3 cambios por semana empezando por el peor clasificado. El escalonado semanal no se puede comprobar con datos mensuales. Su ventaja es reducir la dependencia del día de rebalanceo e incorporar antes los informes nuevos.

### 11.d Puntuación en vivo con datos XBRL de la SEC (`src/live_syy.py`)

* **Datos.** API `companyfacts` de la SEC para las 420 acciones del S&P 500 disponibles en Darwinex, usando solo hechos presentados hasta la fecha de cálculo, y precios de Yahoo para el momentum 12-1. El retraso es el legal: 40 días para un 10-Q y 60 para un 10-K en grandes empresas. Es **menor** que el que supone el backtest (4-6 meses), así que es admisible y no hay mirada al futuro.
* **Incidencias.** (1) La API a veces devuelve datos incompletos, así que las descargas se fusionan con la caché. (2) Para unas 48 empresas, sobre todo utilities, la API aún no incluye el 10-Q de junio de 2026 aunque ya está presentado (NextEra lo presentó el 24-jul). Su dato tiene 6,5 meses en lugar de 3,6, dentro del retraso del backtest; la salida lo marca con la columna `meses_desde_cierre`.
* **Concentración sectorial.** El ranking puro sitúa 9 utilities entre los 20 primeros: activos operativos netos y crecimiento de activos altos por la inversión en red eléctrica, y ROA bajo. La salida incluye una lista con **un máximo de 3 por sector**, recomendada para no convertir el corto en una apuesta sobre tipos de interés. No está validada en el backtest porque CPZ no tiene sector.
* **Uso semanal:** `SEC_USER_AGENT="Nombre email" python src/live_syy.py --holdings data/live/holdings.csv`. Genera `results/live/syy_score_<fecha>.csv` y `syy_orders_<fecha>.md` con los 10 cortos y 10 suplentes, la versión con límite sectorial, los 10 largos alternativos y las órdenes de la semana.

**Pendiente para operar:** (1) fundamentales actuales para calcular M hoy (los datos de CPZ acaban en 2016); (2) confirmar la disponibilidad para cortar de cada valor (columna "Available to sell short"); (3) el coste exacto del swap del CFD SP500, que va en modo puntos y no se puede convertir a % sin el valor del punto.

---

## 12. Backtest reciente 2012-2026 con datos de la SEC (`src/recent_backtest.py`)

**Datos (librerías del repo ML4T).** Fundamentales con el descargador XBRL del repo (`repo_xbrl.py` sobre `xbrl_download.py`: API Frames y API Submissions) y precios ajustados con el proveedor Yahoo de `ml4t-data` (`repo_prices.py`). Universo: las 420 acciones del S&P 500 **actual** disponibles en Darwinex, rebalanceo mensual de 2012-01 a 2026-09.

**Problema de fechado con Frames.** Frames devuelve el último valor publicado para cada periodo, normalmente un comparativo del informe del año siguiente. Por eso el repo fecha cada dato por su última presentación: mediana de **400 días** después del cierre en balance y **780 días** en datos anuales. Así no hay mirada al futuro, pero en un backtest equivale a usar fundamentales con 1-2 años de antigüedad y deja solo ~144 acciones por mes con puntuación. Para el backtest uso además **companyfacts con el valor original y su fecha real de presentación** (retraso mediano de 35-54 días, como en la realidad). En el uso semanal en vivo, Frames sí es puntual: el último trimestre aún no tiene comparativos posteriores.

**Resultados (companyfacts, point-in-time):**

| Estrategia | 2012-2026 %/mes | t | Sharpe | Drawdown máx. | 2012-16 | 2017-21 | 2022-26 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Quintil sobrevalorado vs mercado EW (bruto) | +0,08 | 0,9 | 0,22 | −10 % | −0,04 | +0,04 | +0,25 |
| 10 cortos / SPY, neto Zero | −0,05 | −0,2 | −0,04 | −47 % | +0,05 | −0,44 | +0,25 |
| 10 cortos (máx. 3 por sector) / SPY, neto Zero | −0,12 | −0,4 | −0,09 | −50 % | +0,03 | −0,47 | +0,10 |
| 10 cortos / 10 largos infravalorados, neto Zero | +0,29 | 0,8 | 0,19 | −44 % | +0,43 | +0,10 | +0,33 |
| 10 cortos (máx. 3 por sector) / SPY, neto Classic | −0,41 | −1,4 | −0,32 | −69 % | −0,26 | −0,76 | −0,19 |
| Referencia: 10 perdedores de momentum / SPY (bruto) | −0,91 | −1,8 | −0,42 | −91 % | −1,02 | −1,59 | −0,09 |

IC medio de M (correlación de rangos con el retorno del mes siguiente): −0,009 (t = −1,35).

*Nota: esta tabla usa la primera versión de NI, contaminada por los splits (§12.c). Con NI corregida y el mismo universo de supervivientes, el corto Top10/SPY neto Zero da −0,07 %/mes (t −0,2): la conclusión no cambia.*

![Backtest reciente](figures/fig11_backtest_reciente_2012_2026.png)

**Por anomalía** (quintil "sobrevalorado" menos mercado; un valor negativo es lo que buscan los cortos): solo **NOA** funciona en la dirección esperada (−0,12 %/mes; IC t = −2,5). **Crecimiento de activos (+0,34, t = 2,6), emisión de acciones (+0,24, t = 2,2) y ROA (+0,29, t = 1,8) funcionaron al revés**: las empresas "sobrevaloradas" por estos criterios lo hicieron mejor que el mercado. Accruals, inversión, rentabilidad bruta y momentum quedan cerca de cero.

**Lectura.**
1. **Con este universo, en 2012-2026 la estrategia no funciona:** el corto concentrado cubierto con SPY queda en ~0 neto, y en Classic pierde por los swaps.
2. **Hay un sesgo de supervivencia fuerte y en contra de los cortos.** El universo son las empresas que **hoy** están en el S&P 500, es decir, las que crecieron (muchas emitiendo acciones y aumentando activos) y no quebraron. Por eso las anomalías de crecimiento salen invertidas y el corto de perdedores pierde −0,9 %/mes. Con la muestra point-in-time de CPZ, en 2011-2016 la puntuación seguía funcionando en el Top 500 (+0,47 %/mes, t = 1,9). En el mismo periodo, este backtest da ~0 con las empresas supervivientes.
3. **También hay razones reales para esperar menos:** decaimiento de las anomalías tras su publicación (McLean y Pontiff), anomalías más débiles en grandes empresas fáciles de cortar, y la ausencia de las 3 anomalías más ligadas a dificultades financieras.
4. **Conclusión provisional:** con este universo no hay evidencia reciente suficiente. Faltaba repetir el backtest con la **composición histórica del S&P 500** para separar el sesgo del verdadero decaimiento (§12.b).

### 12.b Mismo backtest con la composición histórica del índice (`src/pit_backtest.py`)

**Qué cambia.** En cada fin de mes *t* el universo son las empresas que **estaban en el S&P 500 en *t*** (incluidas las que después salieron por adquisición, quiebra o caída de capitalización), no las de hoy. Todo lo demás es idéntico: fundamentales companyfacts con su fecha real de presentación, las 8 anomalías, carteras, spreads y comisiones de Darwinex (8 bp por lado para los valores sin spread medido).

**Datos.**
* **Composición**: listas diarias de [fja05680/sp500](https://github.com/fja05680/sp500) (reconstruidas a partir de los cambios de Wikipedia), muestreadas a fin de mes en `data/sp500_membership_monthly.csv`. Son 825 tickers distintos entre 2011 y 2026.
* **Ticker → CIK** (`data/sp500_hist_cik.json`): primero el `company_tickers.json` de la SEC. Para las empresas que ya no cotizan, el nombre de la tabla de cambios de Wikipedia se cruza con `cik-lookup-data.txt` de la SEC; si hay varios CIK candidatos, se elige el que presentaba 10-K/10-Q. Se corrigen a mano ~60 casos: renombrados (BK→BNY, ANTM→ELV, FB→META) y tickers reciclados por otra empresa (Q, S, STI, SE…).
* **Precios**: proveedor Yahoo de `ml4t-data` para todos los tickers históricos (`pit_prices.py`). Las barras diarias *point-in-time* de AlgoSeek del repo ML4T cubren 2017-2021, incluidas las empresas excluidas. Los retornos se unen por CIK, así que un cambio de ticker no corta la serie. El mes de salida incluye el retorno hasta el último precio (prima de OPA o desplome).
* **Cobertura de precios** (miembros con precio en el mes de tenencia): **~75 % en 2012-2016** (Yahoo borra casi todas las adquiridas), **~100 % en 2017-2021** (AlgoSeek) y **94-99 % en 2022-2026**.

**Resultados** (mismo pipeline; "Histórico" = composición en cada fecha, "Actual" = las 420 de hoy):

| Estrategia | Histórico %/mes | t | Sharpe | DD máx. | 2012-16 | 2017-21 | 2022-26 | Actual %/mes (t) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Quintil sobrevalorado vs mercado EW (bruto) | **+0,22** | 2,7 | 0,67 | −7 % | +0,27 | +0,07 | +0,35 | +0,08 (1,0) |
| Q1 − Q5 (bruto) | **+0,34** | 2,4 | 0,60 | −8 % | +0,41 | +0,28 | +0,34 | +0,12 (0,9) |
| 10 cortos / SPY, neto Zero | **+0,47** | 2,1 | 0,48 | −25 % | +0,57 | +0,07 | +0,78 | −0,07 (−0,2) |
| 10 cortos (máx. 3 por sector) / SPY, neto Zero | **+0,50** | 2,2 | 0,50 | −25 % | +0,63 | +0,12 | +0,75 | −0,10 (−0,4) |
| 10 cortos / 10 largos infravalorados, neto Zero | +0,48 | 1,6 | 0,38 | −20 % | +0,56 | +0,53 | +0,35 | +0,30 (0,9) |
| 10 cortos (máx. 3 por sector) / SPY, neto Classic | +0,21 | 0,9 | 0,21 | −31 % | +0,35 | −0,16 | +0,46 | −0,39 (−1,5) |
| Referencia: 10 perdedores de momentum / SPY (bruto) | +0,26 | 0,5 | 0,12 | −68 % | −0,02 | −0,20 | +1,02 | −0,94 (−1,9) |

*Emisión de acciones (NI) calculada contra la cifra del año anterior publicada en el mismo informe. La primera versión comparaba informes distintos y leía los *splits* (KO, NVDA, APH, MNST…) como emisiones; corregirlo mejora el corto Top10/SPY de +0,41 a +0,47 %/mes (§12.c).*

* **Alfa FF5+MOM** del corto Top10/SPY neto Zero: +0,35 %/mes (t = 1,85); con límite sectorial, +0,40 (t = 2,06). Del quintil vs EW: +0,14 (t = 1,6).
* **IC medio de M**: −0,016 (t = −2,2) frente a −0,009 (t = −1,3) con los supervivientes.
* **El 40 % de los 10 cortos de cada mes son empresas que hoy ya no están en el índice.** Son justo las que el universo actual elimina.
* **El mercado equiponderado** rinde 1,12 %/mes con la composición histórica frente a 1,47 %/mes con los supervivientes: el sesgo de supervivencia vale ~4 pp/año en este universo.
* **Por anomalía**: NOA sigue siendo la más sólida (−0,18 %/mes, t = −2,4) y la emisión de acciones tiene IC significativo (t = −2,5). Crecimiento de activos y ROA **dejan de salir invertidas** (+0,08 y +0,04, t < 1): su inversión era un artefacto del sesgo.

![Histórico vs supervivientes](figures/fig12_pit_vs_supervivientes.png)

**Lectura.**
1. **El resultado negativo del §12 era sobre todo sesgo de supervivencia.** Con la composición histórica, la puntuación SYY sigue funcionando en 2012-2026: el corto concentrado gana +0,47-0,50 %/mes neto en Zero (t ≈ 2,1-2,2; alfa FF6 t ≈ 1,9-2,1), una significación justa. El quintil sobrevalorado bate al mercado con t = 2,7.
2. **Hay que descontar 2012-2016.** Falta un 25 % de los miembros, casi todos adquiridos. Las adquiridas suben por la prima de OPA, así que su ausencia probablemente **infla** los cortos de ese tramo.
3. **El tramo limpio (2017-2021, cobertura completa) es plano:** +0,07 %/mes en el corto Top10/SPY y +0,07 en el quintil. **2022-2026 (≥94 % de cobertura) es el mejor tramo:** +0,78 %/mes. Es una señal con rachas largas a cero, no una fuente de alfa constante.
4. **Darwinex Classic no compensa.** Los swaps (~−0,29 %/mes en la cobertura con SPY) se comen más de la mitad del rendimiento: +0,21 %/mes, t = 0,9.
5. **Coste de oportunidad del corto puro de momentum:** sin sesgo pasa de −0,9 a +0,3 %/mes, pero con un drawdown del −68 %. Confirma que la puntuación SYY es mejor filtro que el momentum solo.
6. **Recomendación:** la estrategia es defendible para **Darwinex Zero** (sin swaps) con tamaño prudente, esperando ~0,45 %/mes con mucha incertidumbre (intervalo del 95 % aproximado: 0 a +0,9 %/mes) y drawdowns de ~25 %. **No para Classic.** Añadir las 3 anomalías que faltan **no** ayuda (§12.c).

### 12.c Las 3 anomalías que faltaban: quiebra, O-score y emisión compuesta

Las 11 de Stambaugh-Yu-Yuan, todas calculadas con datos de la SEC fechados por su presentación (`distress_inputs` en `recent_backtest.py`, `chs` y `float_table` en `pit_backtest.py`):
* **Probabilidad de quiebra (Campbell-Hilscher-Szilagyi, 2008)**, modelo a 12 meses. Usa el beneficio trimestral medio ponderado (el T4 se obtiene como anual − T1-T3), pasivo y caja sobre el valor de mercado del activo, retorno en exceso del S&P 500 ponderado a 12 meses, volatilidad diaria a 3 meses, tamaño y market-to-book. Variables winsorizadas al 5/95 %. Se omite el término de precio (tope de 15 $, irrelevante en el S&P 500).
* **O-score de Ohlson (1980)**: solo contabilidad anual y balance. No existe para bancos y aseguradoras, que no separan activo y pasivo corriente.
* **Emisión compuesta (Daniel-Titman, 2006)**: variación anualizada a 5 años (4 o 3 si no hay historia XBRL suficiente) del logaritmo de la capitalización menos el retorno total.
* **Capitalización**: se toma del *public float* de la portada del 10-K, actualizado con el retorno total de la acción. Así se evita tener que conocer el precio sin ajustar por *splits*. Es una aproximación: el *float* excluye participaciones de control (fundadores).
* **Cobertura** en el panel: quiebra 59 %, O-score 68 %, emisión compuesta 45 %. La puntuación exige ahora 7 de 11 anomalías.

**Resultados 2012-2026 (S&P 500 histórico, %/mes):**

| Estrategia | 8 anomalías (NI con error de splits) | 8 anomalías (corregidas) | 11 anomalías |
|---|---:|---:|---:|
| Quintil sobrevalorado vs EW, bruto | +0,23 (t 2,7) | +0,22 (t 2,7) | +0,14 (t 1,7) |
| 10 cortos / SPY, neto Zero | +0,41 (t 1,8) | **+0,47 (t 2,1)** | +0,32 (t 1,3) |
| 10 cortos (máx. 3 por sector) / SPY, neto Zero | +0,43 (t 1,9) | **+0,50 (t 2,2)** | +0,40 (t 1,7) |
| 10 cortos / 10 largos, neto Zero | +0,40 (t 1,3) | +0,48 (t 1,6) | +0,15 (t 0,5) |
| IC medio de M | −0,016 (t −2,2) | −0,016 (t −2,2) | −0,009 (t −1,2) |

**Por qué empeora.** En el S&P 500 de 2012-2026, las dos anomalías de quiebra funcionaron **al revés**. El quintil con más riesgo de quiebra rindió +0,29 %/mes más que el mercado (t = 1,5) y el de peor O-score, +0,21 %/mes (t = 2,1). Pasa en los tres subperiodos y no es solo el rebote de 2020: sin 2020 da +0,29 y +0,23 (t = 2,3). La emisión compuesta queda en ~0 (−0,03 %/mes). Las dos medidas de quiebra se parecen entre sí (correlación de rangos 0,6), así que juntas pesan el doble en la dirección equivocada.

**Lectura.** Coincide con la literatura: el efecto de quiebra está muy concentrado en empresas pequeñas e ilíquidas y difíciles de cortar, y se debilitó tras 2008. Dentro del S&P 500, una empresa "en apuros" es grande, suele estar barata y ha rebotado (energía en 2016 y 2021, cíclicas en 2020-2021). **Recomendación: quedarse con las 8 anomalías (con NI corregida).** La quiebra solo serviría como filtro de riesgo (evitar cortos con riesgo de rebote violento), no como señal de corto.

### 12.d ¿Qué predomina en la cartera y conviene ponderar por volatilidad? (`src/weighting_test.py`)

La puntuación M promedia **percentiles**, no retornos, así que la volatilidad de cada anomalía no la domina directamente. Sí pueden predominar los bloques de anomalías correlacionadas y las acciones más volátiles. Backtest S&P 500 histórico 2012-2026, 10 cortos con máx. 3 por sector frente a SPY, neto Zero, con pesos estimados solo con datos pasados.

**Volatilidad de cada anomalía** (quintil sobrevalorado frente a mercado EW, %/año): momentum 9,9 y ROA 7,4 son las más volátiles. Las demás están entre 3,4 y 4,9. Correlaciones: AG, NOA, DPI2A y NI forman un bloque de "inversión y financiación" (0,3-0,54 entre sí). Momentum y ROA se mueven juntas (0,65).

**Qué domina la selección**: el percentil medio de los 10 cortos es NOA 93, NI 90, AG 90, DPI2A 89, PROF 83, ROA 75, momentum 70 y AC 62. **Predomina el bloque de inversión**, no las anomalías más volátiles. **En riesgo, predominan las acciones**: los 3 valores más volátiles aportan ~57 % de la varianza del libro corto.

| Puntuación \ posiciones | %/mes | t | Sharpe | Vol. % | DD máx. | 2012-16 | 2017-21 | 2022-26 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Igual (actual) \ equiponderado** | **0,49** | 2,2 | **0,50** | 11,8 | −25 % | 0,63 | 0,10 | 0,75 |
| Igual \ inversa de la volatilidad | 0,34 | 1,9 | 0,40 | 10,4 | −20 % | 0,34 | 0,14 | 0,56 |
| Inversa vol. de cada anomalía \ equiponderado | 0,34 | 1,5 | 0,35 | 11,6 | −28 % | 0,33 | 0,06 | 0,65 |
| Igual por bloque económico \ equiponderado | 0,47 | 1,6 | 0,42 | 13,6 | −33 % | 0,93 | −0,16 | 0,65 |

**Lectura.** Ninguna ponderación mejora la regla actual en rentabilidad ajustada por riesgo. Ponderar las acciones por la inversa de su volatilidad baja la volatilidad un 12 % y el drawdown de −25 % a −20 %, pero recorta el retorno un 30 %. Es coherente con Stambaugh, Yu y Yuan (2015) y con el §10: la sobrevaloración se corrige sobre todo en las acciones **volátiles**, que son más difíciles de arbitrar, así que reducir su peso quita justo la parte que funciona. Ponderar las anomalías por su volatilidad quita peso a momentum y ROA y empeora. Dar el mismo peso a cada bloque económico sube el riesgo. Las diferencias no son estadísticamente significativas, así que la conclusión es **mantener la regla simple**. En Darwinex el DARWIN se reescala a su VaR objetivo de todos modos, así que lo que cuenta es el Sharpe.

### 12.e Sharpe año a año, 2006-2026 (`src/yearly_sharpe.py`)

Son dos backtests, ambos con 10 cortos cubiertos y netos de costes de Darwinex Zero, fechados por mes de tenencia:
* **CRSP / Chen-Pelger-Zhu (2006-2016)**: top 500 por capitalización, sin límite sectorial (CPZ no tiene sectores), cubierto con el mercado equiponderado.
* **SEC con composición histórica (2012-2026)**: la regla que se opera hoy, con límite de 3 por sector y cobertura con SPY.

![Sharpe anual](figures/fig13_sharpe_anual.png)

| Periodo | %/mes | Sharpe | Vol. % |
|---|---:|---:|---:|
| CRSP 2006-2016 | 0,48 | 0,47 | 12,2 |
| SEC 2012-2026 | 0,50 | 0,50 | 11,8 |
| Empalme (CRSP 2006-2011 + SEC 2012-2026) | 0,44 | 0,43 | 12,0 |

* **15 de 21 años con Sharpe positivo**, aunque varios por poco. Años buenos: 2007-2008, 2012, 2015, 2024 y 2026 (hasta octubre). Años malos: 2006, 2016 (en CRSP), 2018-2019, 2021 y 2023, todos entre −4 % y −9 %.
* **2018-2023 fue la racha floja de la regla actual**: seis años con Sharpe medio ~0, en un mercado liderado por grandes tecnológicas en el que lo "caro" siguió subiendo.
* **Aviso sobre la precisión anual.** Un Sharpe con 12 meses es muy ruidoso: su error típico ronda ±1. En 2012-2016 los dos backtests coinciden en la media (0,72 y 0,69 %/mes), pero su correlación mensual es solo 0,11. Con solo 10 nombres, pequeñas diferencias de datos o de regla (sectores, cobertura) cambian mucho cada año concreto. El año a año sirve para ver rachas, no para juzgar la estrategia en un año.

### 12.f Tamaño de las posiciones por contribución al riesgo (`src/risk_weights.py`)

**Objetivo:** que ningún corto domine el riesgo del libro, teniendo en cuenta volatilidades y correlaciones. Como cada corto se cubre dólar a dólar con SPY, el riesgo relevante es el de los rendimientos **ajustados por mercado** (r_i − r_SPY). La covarianza se estima con 126 sesiones y *shrinkage* de Ledoit-Wolf. **ERC** (igual contribución al riesgo; Maillard, Roncalli y Teiletche, 2010) hace que los 10 cortos aporten lo mismo a la varianza de la cartera cubierta.

| Esquema | %/mes neto Zero | t | Sharpe | Vol. % | DD máx. | Riesgo del valor que más aporta | Apuestas efectivas (de 10) | Peso máx. / mín. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Igual (actual)** | **0,50** | 2,2 | **0,50** | 11,8 | −25 % | 21 % | 7,8 | 10 / 10 % |
| Inversa de la volatilidad | 0,40 | 2,0 | 0,44 | 10,8 | −23 % | 14 % | 9,2 | 13 / 6 % |
| ERC | 0,38 | 1,9 | 0,43 | 10,7 | −25 % | 10 % | 10,0 | 14 / 6 % |
| ERC con límites 4-20 % | 0,38 | 1,9 | 0,43 | 10,7 | −24 % | 10 % | 10,0 | 14 / 6 % |
| Mezcla 50 % igual / 50 % ERC | 0,44 | 2,1 | 0,47 | 11,2 | −25 % | 16 % | 9,1 | 12 / 8 % |
| Tope de riesgo 15 % por valor | 0,43 | 1,9 | 0,44 | 11,7 | −22 % | 15 % | 9,0 | 10 / 8 % |

**Lectura.** ERC cumple su función: con pesos iguales, el valor más arriesgado aporta de media el 21 % del riesgo; con ERC, el 10 %, y el libro pasa de 7,8 a 10 apuestas efectivas. Pero cuesta rentabilidad: −0,12 %/mes, Sharpe de 0,50 a 0,43. Es lo mismo que en el §12.d: la sobrevaloración se corrige sobre todo en los valores más volátiles, que son los que ERC recorta. La mezcla 50/50 es el término medio: la mayor aportación de un valor baja del 21 % al 16 % perdiendo solo 0,06 %/mes. Las diferencias de rentabilidad no son estadísticamente significativas.

### 12.g Cobertura con ETF sectoriales en lugar de SPY (`src/sector_hedge.py`)

Darwinex ofrece CFD de los ETF sectoriales (XLU, XLV, XLB, XLF, XLI, XLP, XLY, XLK, XLE, XLRE, XLC; spreads de 2-6 pb). Mismo libro de 10 cortos (máx. 3 por sector), 2012-2026, neto Zero, con el coste de mover la cobertura y la retención sobre los dividendos de los ETF:

| Cobertura | %/mes | t | Sharpe | Vol. % | DD máx. | 2012-16 | 2017-21 | 2022-26 | Alfa FF6 (t) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **SPY (actual)** | **0,49** | 2,2 | **0,50** | 11,8 | −25 % | 0,63 | 0,12 | 0,73 | 0,40 (2,1) |
| ETF de su sector | 0,21 | 1,1 | 0,26 | 9,8 | −29 % | 0,45 | −0,25 | 0,45 | 0,20 (1,3) |
| 50 % SPY / 50 % sectorial | 0,35 | 1,7 | 0,41 | 10,4 | −26 % | 0,54 | −0,06 | 0,59 | 0,30 (1,8) |
| Sectorial ajustado por beta | 0,18 | 0,9 | 0,23 | 9,6 | −31 % | 0,41 | −0,32 | 0,48 | 0,17 (1,1) |

**La cobertura con SPY lleva una apuesta sectorial implícita que gana dinero:** quedarse corto de los sectores de los 10 cortos frente al S&P 500 aporta +0,28 %/mes (t = 2,2; vol. 6,4 %). Es más de la mitad del resultado. Esa apuesta se explica en un 51 % por **"S&P 500 ponderado por capitalización frente al S&P 500 equiponderado"** (RSP − SPY: coeficiente −0,67, t = −6) y por tecnología frente al índice (XLK − SPY: +0,12, t = 3). Descontadas ambas, quedan 0,12 %/mes (t = 1,2). Es decir: en 2012-2026 la estrategia ganó en parte porque las grandes tecnológicas batieron a la acción media del índice. Es una tendencia de este periodo, no una ley, y es lo que costó dinero en las dos primeras semanas en real.

**Cobertura con el S&P 500 equiponderado (RSP, disponible como CFD en Darwinex; spread supuesto de 3 pb):**

| Cobertura | %/mes | t | Sharpe | Vol. % | DD máx. | 2012-16 | 2017-21 | 2022-26 | Alfa FF6 (t) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| RSP | 0,35 | 1,8 | 0,43 | 9,8 | **−19 %** | 0,66 | −0,04 | 0,44 | 0,32 (1,7) |
| 50 % SPY / 50 % RSP | 0,42 | 2,1 | 0,48 | 10,5 | −21 % | 0,65 | 0,04 | 0,58 | 0,36 (1,9) |

La diferencia SPY − RSP (la inclinación hacia las mega caps) aporta 0,14 %/mes, con t = 1,3 (no significativa).

**Lectura.** Cubrir con el ETF de cada sector reduce poco el riesgo y se lleva la mitad de la rentabilidad. **RSP es la cobertura más limpia**: quita la apuesta "mega caps frente a la acción media", conserva la mayor parte de la rentabilidad y reduce el peor drawdown de −25 % a −19 %. El término medio **50 % SPY / 50 % RSP** mantiene casi el mismo Sharpe que SPY (0,48 frente a 0,50) con un drawdown de −21 %.

### 12.h Value dentro de cada sector (`src/sector_value.py`)

**Universo:** S&P 500 histórico 2012-2026 sin inmobiliario (Darwinex casi no tiene REIT), en 7 grupos con 36-61 valores de media: tecnología y comunicaciones, industriales, consumo cíclico, salud, financiero, defensivos (consumo básico + utilities) y materias primas (materiales + energía).

**Puntuación de value:** media de los percentiles, dentro de cada grupo, de B/M, E/P, CF/P, S/P y EBIT/EV, con datos de la SEC presentados en su fecha. Rebalanceo mensual, pesos iguales y neto de costes de Darwinex Zero.

| Cartera | %/mes | t | Sharpe | Vol. % | DD máx. | 2012-16 | 2017-21 | 2022-26 | Corr. SYY | Corr. SPY | Alfa FF6 (t) | Sharpe 50/50 con SYY |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Factor tercil dentro del grupo (bruto) | 0,26 | 1,5 | 0,41 | 7,6 | −19 % | 0,28 | 0,23 | 0,26 | −0,41 | 0,16 | 0,27 (2,9) | 0,84 |
| **2 más baratas por grupo, cubiertas con su ETF** | **0,53** | **3,2** | **0,80** | 7,9 | **−13 %** | 0,56 | 0,48 | 0,54 | **−0,47** | 0,29 | **0,49 (3,8)** | **1,26** |
| 3 más baratas por grupo / ETF | 0,38 | 2,5 | 0,63 | 7,3 | −14 % | 0,42 | 0,28 | 0,45 | −0,50 | 0,35 | 0,33 (2,9) | 1,13 |
| 4 más baratas por grupo / ETF | 0,34 | 2,3 | 0,59 | 6,9 | −11 % | 0,38 | 0,36 | 0,27 | −0,49 | 0,35 | 0,30 (3,2) | 1,07 |
| 2 baratas largo / 2 caras corto por grupo | 0,81 | 2,5 | 0,66 | 14,6 | −27 % | 0,77 | 0,71 | 0,95 | −0,34 | 0,04 | 0,84 (3,3) | 1,01 |
| 3 / 3 por grupo | 0,61 | 1,9 | 0,53 | 13,9 | −27 % | 0,54 | 0,56 | 0,73 | −0,36 | 0,05 | 0,62 (2,5) | 0,91 |

**Lectura.** El value **dentro de cada sector** sí funciona en el S&P 500 reciente, al contrario que el value entre sectores (§12.e de la rama Kelly). Es positivo en los tres subperiodos, tiene alfa significativa frente a FF5 + momentum (incluido el propio HML) y es **la estrategia más descorrelacionada de SYY** (−0,47).

La versión **solo de largos cubiertos con el ETF de su sector** es la mejor relación rentabilidad/riesgo: Sharpe 0,8 y DD de −13 %, con una rotación de ~15 % al mes. Las caras del sector, puestas en corto, restan más de lo que suman. **Combinada a igual riesgo con SYY, el Sharpe conjunto pasa a ~1,1-1,3.**

**Precauciones:** son 14 valores, con riesgo propio alto por nombre. El número de valores por grupo (2, 3 o 4) se ha elegido en la misma muestra, aunque los tres funcionan. La retención de dividendos se ha estimado con una rentabilidad del 2,5 % (las value suelen pagar más). Al operar con el universo completo de Darwinex (medianas del S&P 400), esa parte no está validada.

**Calidad y rentabilidad dentro de cada sector** (`python src/sector_value.py calidad|rentabilidad|value+calidad grupos`), con el mismo método.
* Calidad: ROA, rotación del activo, margen bruto, F-score, −O-score, −variabilidad del beneficio.
* Rentabilidad: GP/A, ROE, beneficio operativo/BE, beneficio operativo/A, CFO/A.

| Cartera (neto Zero) | Calidad %/mes (Sharpe) | Rentabilidad %/mes (Sharpe) | Value + calidad %/mes (Sharpe) | Value solo %/mes (Sharpe) |
|---|---:|---:|---:|---:|
| 2 mejores por grupo / ETF | −0,28 (−0,44) | −0,30 (−0,54) | 0,26 (0,44) | **0,53 (0,80)** |
| 3 mejores por grupo / ETF | −0,18 (−0,33) | −0,25 (−0,50) | 0,25 (0,48) | 0,38 (0,63) |
| 4 mejores por grupo / ETF | −0,24 (−0,51) | −0,23 (−0,48) | 0,30 (0,63) | 0,34 (0,59) |
| 3 mejores / 3 peores por grupo | −0,23 (−0,21) | −0,26 (−0,24) | 0,35 (0,38) | 0,61 (0,53) |

**Dentro de cada sector, calidad y rentabilidad no funcionan** en el S&P 500 equiponderado de 2012-2026. Solo ganan en 2017-2021 y pierden en 2012-16 y 2022-26. Por grupos, solo el financiero es algo positivo. Su correlación con SYY es positiva en las versiones larga/corta (0,2-0,4): SYY ya incorpora rentabilidad. Mezcladas con value **lo diluyen** (Sharpe 0,80 → 0,44-0,63), porque en cada sector las empresas de calidad suelen ser las caras. Confirma el §12.d de la rama Kelly: la prima de calidad/rentabilidad de 2012-2025 está en las mayores empresas ponderadas por capitalización, no en la empresa típica de cada sector. **Para la cartera se usa value dentro de cada sector, sin calidad.**

**Auditoría point-in-time de los datos de value** (`src/check_value_pit.py`). Para cada empresa y mes del panel se busca en la caché de la SEC el primer informe que publicó el valor exacto usado:

| Dato | Filas | Publicado DESPUÉS de *t* | Publicado el mismo día que *t* | Días desde la publicación (mediana / p10) | Antigüedad del periodo (mediana / p90) |
|---|---:|---:|---:|---:|---:|
| Patrimonio (B/M) | 78.851 | **0** | 1,9 % | 51 / 6 | 91 / 123 días |
| Beneficio neto (E/P) | 74.393 | **0** | 0,5 % | 182 / 34 | 215 / 366 días |
| Flujo de caja operativo (CF/P) | 74.392 | **0** | 0,5 % | 181 / 34 | 215 / 366 días |
| Ventas (S/P) | 69.823 | **0** | 0,4 % | 181 / 34 | 215 / 366 días |
| Beneficio operativo (EBIT/EV) | 57.851 | **0** | 0,4 % | 182 / 34 | 217 / 366 días |

Ejemplos: Apple usa a 31-01-2024 el patrimonio de septiembre de 2023 (10-K presentado el 3-11-2023) y lo cambia a 29-02-2024 por el de diciembre (10-Q del 2-2-2024). JPMorgan usa a 31-01-2024 el beneficio de 2022 y pasa al de 2023 a 29-02-2024 (10-K del 16-2-2024).

**Robustez al retraso.** Con los datos contables retrasados 1 o 2 meses más (precio de *t*), la versión de 2 valores por grupo con ETF da 0,56 / 0,50 / 0,53 %/mes (Sharpe 0,85 / 0,72 / 0,72), y la de 3 valores, 0,41 / 0,42 / 0,54 %/mes (Sharpe 0,68 / 0,64 / 0,83). **El efecto no depende del momento exacto de la publicación.**

### 12.i Beta de mercado: S&P 500 equiponderado (RSP) con la regla de tendencia EWMAC de Carver (`src/beta_ewmac.py`)

**Señal (Carver):** cruces de medias exponenciales 8/32, 16/64, 32/128 y 64/256 días, divididos por la volatilidad del precio y escalados a una previsión media de ±10 (escalas 5,3 / 3,75 / 2,65 / 1,87), con tope ±20. Las cuatro se promedian, con un multiplicador de diversificación de previsiones de 1,12.

**Posición:** previsión / 10, con tope 1 (Darwinex Zero no tiene apalancamiento). En la versión con volatilidad objetivo se multiplica por 16 % / volatilidad de RSP. Solo se opera cuando la posición cambia más de un 10 %. Coste de 3 pb por unidad negociada; la liquidez no cobra interés. Datos diarios de 2004 a 2026.

| Variante | %/año | Vol. % | Sharpe | DD máx. | 2008 | 2020 | 2022 | Exposición media | Sharpe 2012-26 | Corr. SYY | Corr. value |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| SPY fijo (referencia) | 10,8 | 18,7 | 0,64 | −55 % | −37 % | +18 % | −18 % | 1,00 | – | – | – |
| RSP fijo | 9,8 | 19,4 | 0,58 | −60 % | −40 % | +13 % | −12 % | 1,00 | 0,80 | −0,38 | 0,47 |
| Tendencia, solo largo | 4,6 | 9,0 | 0,55 | −20 % | −4 % | −1 % | −12 % | 0,61 | 0,56 | −0,20 | 0,25 |
| **Tendencia + vol. objetivo, solo largo** | 5,0 | 8,7 | **0,60** | **−17 %** | **−4 %** | −2 % | −11 % | 0,62 | 0,61 | −0,20 | 0,23 |
| Tendencia, largo/corto | 1,4 | 14,0 | 0,17 | −36 % | +13 % | −13 % | −23 % | – | 0,11 | −0,04 | 0,13 |
| Tendencia + vol. objetivo, largo/corto | 2,7 | 10,1 | 0,32 | −28 % | +3 % | −6 % | −19 % | – | 0,31 | −0,11 | 0,14 |

**Lectura.** El filtro de tendencia mantiene el Sharpe de la beta fija en el periodo largo (0,60 frente a 0,58), pero **reduce la peor caída de −60 % a −17 %** y evita casi todo 2008. A cambio, rinde menos en los mercados alcistas sin interrupciones (2012-2026: Sharpe 0,61 frente a 0,80), porque está invertido de media un 62 % del tiempo y sale en correcciones rápidas como la de 2020. Ponerse corto en acciones con tendencia bajista no funciona (Sharpe 0,17-0,32): las acciones suben a largo plazo y los rebotes son bruscos. **Elegida: tendencia + volatilidad objetivo, solo largo, con posición máxima de 1.** Su correlación con SYY es −0,20 y con value sectorial 0,23, menor que la de RSP fijo (0,47).

### 12.j Asignación entre estrategias con el método de Carver (`src/carver_allocation.py`)

Tres estrategias, rentabilidades mensuales netas de 2012-2026 (177 meses):

| | Vol. por unidad | Sharpe | Corr. SYY | Corr. value | Corr. beta |
|---|---:|---:|---:|---:|---:|
| SYY (10 cortos / SPY) | 11,9 % | 0,48 | 1 | −0,49 | −0,19 |
| Value dentro del sector (3 por grupo / ETF) | 7,3 % | 0,63 | −0,49 | 1 | 0,23 |
| Beta: RSP con tendencia EWMAC + vol. objetivo | 8,7 % | 0,62 | −0,19 | 0,23 | 1 |

**Pesos de riesgo** (handcrafting): SYY 40 %, value 30 %, beta 30 %. El par más correlacionado (value-beta, 0,23) recibe algo menos de peso. **Multiplicador de diversificación (SDM): 2,14.** Es alto porque SYY está negativamente correlacionada con las otras dos.

**Restricción de margen.** En Darwinex Zero cada posición inmoviliza el 100 % de su valor. Con un 90 % del capital como límite de margen, la volatilidad objetivo máxima de la cartera es **2,3 % anual**. Tamaños para 1.000.000 USD:

| Estrategia | Tamaño | Margen |
|---|---:|---:|
| SYY | 165.000 USD por pata (cortos + SPY) | 330.000 |
| Value | 201.000 USD por pata (acciones + ETF sectoriales) | 402.000 |
| Beta | 169.000 USD como posición máxima en RSP (de media, ~62 % invertido) | ≤169.000 |

**Backtest de la cartera combinada:** 0,23 %/mes, volatilidad 2,3 %, **Sharpe 1,21** y peor caída −2,9 %. SYY sola con el tamaño actual (0,45 por pata) da 0,21 %/mes, volatilidad 5,4 %, Sharpe 0,48 y peor caída −11,5 %. Por subperiodos, el Sharpe de la combinada es 1,71 / 0,90 / 1,09. La misma rentabilidad con menos de la mitad de riesgo; el DARWIN reescala después a su VaR objetivo, así que lo relevante es el Sharpe.

---

## 13. Limitaciones y siguientes pasos

* **Muestra sin sesgo y larga**: ejecutar `data/equities/market/us_equities/download.py` del repo ML4T con una API key gratuita de NASDAQ Data Link (WIKI 1962-2018) y añadir clasificación SIC/GICS histórica. WIKI también taparía el 25 % de miembros sin precio en 2012-2016 del §12.b (hasta marzo de 2018).
* **Sectores históricos en §12.b**: GICS actual cuando la empresa sigue en las listas y, si no, un mapeo aproximado desde el código SIC de la SEC (solo afecta al límite de 3 por sector).
* **Disponibilidad real en Darwinex** de los valores que luego salieron del índice: no se puede verificar hacia atrás.
* **Industrias más finas** (GICS sub-industry históricas o las 49 industrias de Fama-French) para el momentum de industria.
* **Grafo cliente→proveedor completo** (Compustat Segments / FactSet Revere) en lugar de un mapa manual.
* **Tamaño real** (capitalización) en lugar de volumen en dólares para líder→rezagado.
* **Costes y financiación de CFD de Darwinex** reales (el swap de cortos varía por valor) y restricciones de *borrow*.

---

### Reproducir

En un contenedor nuevo, `SEC_USER_AGENT="Nombre email" bash tools/setup_datos.sh` reconstruye todos los datos que no están en git (~490 MB): repositorio ML4T, Chen-Pelger-Zhu, precios y SEC. Detalle de cada paso:

```bash
git clone --depth 1 https://github.com/stefan-jansen/machine-learning-for-trading external/machine-learning-for-trading
pip install pandas numpy pyarrow statsmodels scikit-learn lightgbm matplotlib yfinance ml4t-data tabulate lxml
python src/download_long_sample.py          # muestra Yahoo (~5 min)
python -c "from ml4t.data.providers.fama_french import FamaFrenchProvider as F; p=F(cache_path='data/ff'); [p.fetch(d, frequency=f) for d in ('ff5','mom') for f in ('daily','monthly')]"
cd src
python run_grid.py       # parrilla completa (16 combinaciones × 20 estrategias × 3 coberturas)
python run_tests.py      # tests FIP − rival y sesgo de supervivencia
python run_diffusion.py  # Fama-MacBeth líder→rezagado y cliente→proveedor
python run_combo.py      # sleeves y meta-modelo walk-forward
python make_figures.py && python make_tables.py
# Puntuación SYY sobre Chen-Pelger-Zhu: descargar datasets.zip (carpeta Google Drive del repo
# jasonzy121/Deep_Learning_Asset_Pricing), descomprimir datasets/char/*.npz en external/cpz/datasets/char
python cpz_build.py && python cpz_mispricing.py && python cpz_figures.py
# Backtest reciente con las librerías del repo (SEC Frames + ml4t-data) y con companyfacts
python repo_xbrl.py && python repo_prices.py
python recent_backtest.py frames && python recent_backtest.py companyfacts
# Composición histórica del S&P 500 (data/sp500_membership_monthly.csv, data/sp500_hist_cik.json)
python pit_prices.py                        # precios Yahoo de los 825 miembros históricos
python -c "import json,data; from live_syy import download; m=json.load(open(data.DATA/'sp500_hist_cik.json')); download(list(m), m, 3650)"
python pit_backtest.py && python pit_figures.py
```

### Referencias
Da, Gurun y Warachka (2014), *Frog in the Pan*, RFS · Moskowitz y Grinblatt (1999), JF · Hou
(2007), RFS · Cohen y Frazzini (2008), JF · Blitz, Huij y Martens (2011), JEF · Daniel y Moskowitz
(2016), *Momentum Crashes*, JFE · Stambaugh, Yu y Yuan (2012), *The Short of It*, JFE · Stambaugh,
Yu y Yuan (2015), *Arbitrage Asymmetry and the Idiosyncratic Volatility Puzzle*, JF · Chen, Pelger y
Zhu (2020), *Deep Learning in Asset Pricing* (datos) · Baker y Wurgler (2006), JF (índice de
sentimiento) · Jansen, *Machine Learning for Trading* (repo de datos y librerías).

### 12.k Reducir la rotación: colchón de salida y frecuencia de rebalanceo (`src/turnover_buffers.py`)

Backtest point-in-time del S&P 500 2012-2026 con costes de Zero. Un valor ya en cartera solo sale cuando su puesto empeora más allá de B. Los huecos se rellenan con los mejores (en SYY se mantiene el máximo de 3 por sector). B igual al tamaño de la cartera es la regla actual; reproduce los backtests base con una correlación de 0,99.

| SYY (10 cortos / SPY) | %/año | Sharpe | DD máx | rotación/mes |
|---|---:|---:|---:|---:|
| sale si puesto > 10 (actual) | 5,7 | 0,48 | −24,9 % | 22,5 % |
| sale si puesto > 15 | 5,6 | 0,46 | −26,4 % | 15,3 % |
| sale si puesto > 20 | 6,0 | 0,51 | −22,8 % | 12,8 % |
| sale si puesto > 30 | 2,7 | 0,22 | −29,6 % | 10,9 % |
| rebalanceo cada 3 meses | 6,1 | 0,51 | −19,5 % | 15,2 % |

| Value (3 por grupo / ETF) | %/año | Sharpe | DD máx | rotación/mes |
|---|---:|---:|---:|---:|
| sale si puesto > 3 (actual) | 5,3 | 0,70 | −14,5 % | 13,6 % |
| sale si puesto > 5 | 5,4 | 0,80 | −12,3 % | 5,7 % |
| sale si puesto > 7 | 6,2 | 1,01 | −6,6 % | 4,1 % |
| sale si puesto > 8 | 6,7 | 1,11 | −5,7 % | 3,8 % |
| sale si puesto > 10 | 7,7 | 1,31 | −6,3 % | 3,4 % |
| sale si puesto > 15 | 7,5 | 1,25 | −7,6 % | 2,6 % |
| rebalanceo cada 2 / 3 meses | 4,2 / 5,1 | 0,53 / 0,66 | −17,7 % | 9,9 / 8,2 % |

Conclusiones:

- **SYY.** El colchón apenas cambia el resultado. Hasta el puesto 20, lo que se ahorra en costes se pierde en señal. Con un colchón de 20 la rotación baja a algo más de la mitad, con el mismo Sharpe. Con 30, la señal se degrada.
- **Value.** El colchón mejora la estrategia en los tres subperiodos (Sharpe con B = 8: 1,18 / 0,86 / 1,36, frente a 1,12 / 0,37 / 0,90 con la regla actual). La mejora no viene solo de los costes, sino sobre todo del retorno bruto. Value es una señal lenta: sacar un valor porque baja del 3.º al 4.º puesto es rotar por ruido. El rendimiento sube hasta B ≈ 10 y luego se estabiliza.
- **Espaciar el rebalanceo (cada 2–3 meses) es peor que un colchón.** Reduce menos la rotación y empeora el Sharpe, sobre todo en value.

### 12.l Segunda versión de la asignación Carver (`src/carver_v2.py`)

Cartera combinada, mensual, 2012-2026, costes de Zero; tamaño máximo que permite el margen del 90 %.

| Variante | Vol. obj. | %/año | Sharpe | DD máx | 2012-16 | 2017-21 | 2022-26 |
|---|---:|---:|---:|---:|---:|---:|---:|
| A. Actual: 40/30/30, sin colchones | 2,30 % | 2,78 | 1,21 | −2,9 % | 1,71 | 0,90 | 1,09 |
| B. + colchones (SYY 20, value 8) | 2,14 % | 3,12 | 1,46 | −2,0 % | 1,74 | 1,20 | 1,49 |
| C. B + SYY por inverso de la volatilidad | 2,18 % | 2,69 | 1,23 | −2,2 % | 1,28 | 1,17 | 1,25 |
| **D. B + pesos 35/35/30** | 2,08 % | 3,12 | **1,50** | −1,8 % | 1,78 | 1,25 | 1,53 |
| **E. D + reducción por volatilidad ex ante** | 1,93 % | 2,95 | **1,53** | **−1,7 %** | 1,78 | 1,30 | 1,55 |

- **Ponderar los cortos de SYY por el inverso de su volatilidad empeora la estrategia.** El Sharpe de SYY en solitario baja de 0,51 a 0,33. Ese método pone más importe en los cortos de baja volatilidad, que son justo los que menos caen (anomalía de baja volatilidad). Se mantienen los cortos equiponderados, con el aviso de concentración de riesgo.
- **Se elige E.** Una estrategia solo se reduce (nunca se amplía, por el margen) cuando su volatilidad ex ante (media exponencial de sus rendimientos mensuales, vida media de 6 meses) supera la de diseño.
- **Tamaños a 1.000.000 USD:** SYY 125.800 USD por pata, value 251.900 USD por pata, beta hasta 144.700 USD. Factores de reducción actuales: SYY 0,76, value 0,97, beta 0,90.
- `asignacion_carver.csv` incluye ahora la columna `factor_vol`, que `live_portfolio.py` aplica. Se recalcula cada mes con `python carver_v2.py --guardar`. La versión anterior, `carver_allocation.py`, no debe volver a escribir ese fichero.

### 12.m Fuerza relativa en ciberseguridad, cubierta con IGV (`src/cyber_momentum.py`)

Siete valores de Darwinex (PANW, CRWD, FTNT, ZS, OKTA, NET, GEN), rebalanceo mensual, abr-2019 a dic-2026, costes de Zero. Regla fijada antes de mirar: momentum 12-1, 3 mejores, 1:1 con IGV.

| Cartera | %/año | Vol. | Sharpe | DD máx | Sharpe hasta 2025 |
|---|---:|---:|---:|---:|---:|
| 3 más fuertes / IGV | 18,8 | 27,1 | 0,69 | −31,6 % | 0,43 |
| Las 7, sin elegir / IGV | 23,3 | 21,7 | 1,07 | −29,4 % | 0,73 |
| 3 más débiles / IGV | 25,6 | 24,7 | 1,04 | −29,2 % | 0,80 |

- **La fuerza relativa no aporta.** Elegir los 3 más fuertes queda en el percentil 24 frente a elegir 3 al azar cada mes. Ninguna de las otras ventanas (1, 3, 6, 6-1 y 12 meses) supera a tener las siete.
- La ventaja de las siete frente a IGV depende mucho de 2026 (+121 %) y está sesgada por supervivencia: solo entran las que hoy siguen cotizando. **Descartada.**
