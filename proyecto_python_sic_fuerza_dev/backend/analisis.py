
"""Valida las tablas normalizadas y calcula correlaciones de Pearson y Spearman entre indicadores, según el nivel geográfico seleccionado.."""

from itertools import combinations

import pandas
from scipy.stats import pearsonr, spearmanr

from .normalizacion import MINOBSERVACIONES


def validar(dt):
    """Comprueba el tamaño de la tabla y obtiene sus columnas de indicadores."""

    series = [
        c for c in dt.columns
        if c not in ("anio", "provincia")
    ]

    nObservaciones = len(dt)

    if nObservaciones < MINOBSERVACIONES:
        raise ValueError(
            f"Solo {nObservaciones} observaciones "
            f"(mínimo {MINOBSERVACIONES}). Revisa los datos."
        )

    for c in series:
        if dt[c].std() == 0:
            print(
                f"'{c}' es constante: su correlación será NaN"
            )

    print(f"Validación OK: {nObservaciones} observaciones")

    return series


def calcularCorrelaciones(dt, series, nivel):
    """Calcula Pearson y Spearman para cada par de series."""

    # Define los grupos geográficos según el nivel elegido al unir las fuentes.
    grupos = (
        [("provincias", dt)]
        if nivel == "provincia"
        else (
            [("nacional", dt)]
            if nivel == "nacional"
            else list(dt.groupby("provincia"))
        )
    )

    filas = []

    for lugar, g in grupos:

        # Cada combinación de variables se analiza por separado.
        for x, y in combinations(series, 2):

            # Se usan solo filas completas para el par que se está calculando.
            par = g[[x, y]].dropna()

            # Evita calcular correlaciones sin observaciones suficientes o sin variación.
            if (
                len(par) < 3
                or par[x].std() == 0
                or par[y].std() == 0
            ):
                continue

            r, p = pearsonr(par[x], par[y])
            rho, ps = spearmanr(par[x], par[y])

            # Guarda ambos coeficientes y sus p-valores junto con el tamaño de muestra.
            filas.append({
                "lugar": lugar,
                "par": f"{x} vs {y}",
                "n_observaciones": len(par),
                "pearson": r,
                "p_pearson": p,
                "spearman": rho,
                "p_spearman": ps
            })

    return pandas.DataFrame(filas).round(3)
