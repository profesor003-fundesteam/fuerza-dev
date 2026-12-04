
"""Coordina el flujo batch de normalización y análisis socioeconómico."""

from .normalizacion import (
    cargadfuentes,
    leerCsv,
    normalizar,
    unirAdaptativo,
    SALIDA_DIR
)

from .analisis import (
    validar,
    calcularCorrelaciones
)

from .gemini import analizarConIA


def main():
    """Ejecuta el flujo completo de análisis del backend."""

    fuentes = []

    # 1. Leer y mostrar una pequeña muestra de cada CSV
    for f in cargadfuentes:

        ruta = f["ruta"]

        d = leerCsv(ruta)

        print(f"\nArchivo: {ruta.name}")
        print("Columnas:", list(d.columns))
        print(d.head(3), "\n")

    # 2. Normalizar los archivos
    for f in cargadfuentes:

        dt = normalizar(
            f["ruta"],
            f["nombre"],
            f["agregacion"],
            f.get("mapeo")
        )

        fuentes.append({
            "dt": dt,
            "nombre": f["nombre"],
            "agregacion": f["agregacion"]
        })

    # 3. Unir los datos
    dt, nivel = unirAdaptativo(fuentes)

    # 4. Validar los datos
    series = validar(dt)

    print("\nDatos unidos:\n")
    print(dt.to_string(index=False))

    # 5. Calcular correlaciones
    tablaCorr = calcularCorrelaciones(
        dt,
        series,
        nivel
    )

    print("\nCorrelaciones:\n")
    print(tablaCorr.to_string(index=False))

    # 6. Generar conclusiones con Gemini
    conclusion = analizarConIA(
        tablaCorr,
        dt,
        nivel
    )

    # 7. Guardar los resultados
    SALIDA_DIR.mkdir(parents=True, exist_ok=True)

    dt.to_csv(
        SALIDA_DIR / "datos_normalizados.csv",
        index=False
    )

    tablaCorr.to_csv(
        SALIDA_DIR / "correlaciones.csv",
        index=False
    )

    if conclusion:

        with open(
            SALIDA_DIR / "conclusion_ia.md",
            "w",
            encoding="utf-8"
        ) as f:

            f.write(conclusion)

        print("\nAnálisis correspondiente:\n")
        print(conclusion)


if __name__ == "__main__":
    main()
