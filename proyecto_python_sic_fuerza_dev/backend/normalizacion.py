
"""Carga y normaliza las fuentes CSV usadas por el análisis socioeconómico."""

import re
import unicodedata
from pathlib import Path

import pandas


# Rutas principales: los CSV de entrada están en ``data`` y los resultados en ``salida``.
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
SALIDA_DIR = BASE_DIR / "salida"


# Alias reconocidos para identificar año, ubicación y valor en cada fuente.
SINONIMOS = {
    "anio": ["anio", "ano", "year", "periodo", "fecha", "anyo"],
    "provincia": ["provincia", "region", "prov", "departamento", "zona", "lugar", "area"],
    "valor": [
        "valor", "value", "total", "monto", "ventas", "ingresos",
        "pobreza", "porcentaje", "matricula", "indice"
    ],
}


# Herramientas de limpieza de datos

def limpiarTexte(s):
    """Normaliza una etiqueta de texto para comparar nombres."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip().lower()


def limpianumere(serie):
    """Convierte una serie con valores numéricos en formatos variados."""

    def convertir(valor):
        """Convierte un valor individual o devuelve ``NaN`` si no es válido."""
        if pandas.isna(valor):
            return float("nan")

        valor = str(valor).strip()
        valor = re.sub(r"[^\d,.\-]", "", valor)

        if not valor:
            return float("nan")

        if "," in valor and "." in valor:
            if valor.rfind(",") > valor.rfind("."):
                valor = valor.replace(".", "").replace(",", ".")
            else:
                valor = valor.replace(",", "")

        elif "," in valor:
            partes = valor.split(",")

            if len(partes[-1]) <= 2:
                valor = valor.replace(",", ".")
            else:
                valor = valor.replace(",", "")

        return pandas.to_numeric(valor, errors="coerce")

    return serie.apply(convertir)


def detectacsino(dt, rol):
    """Detecta la columna correspondiente a un rol usando sus sinónimos."""
    cols = {limpiarTexte(c): c for c in dt.columns}

    for sin in SINONIMOS[rol]:
        if limpiarTexte(sin) in cols:
            return cols[limpiarTexte(sin)]

    for sin in SINONIMOS[rol]:
        for limpia, original in cols.items():
            if limpiarTexte(sin) in limpia:
                return original

    return None


# Especificación de cada CSV de entrada, su nombre normalizado y agregación.
cargadfuentes = [
    {
        "ruta": DATA_DIR / "pobreza.csv",
        "nombre": "pobreza porcentual",
        "agregacion": "mean",
        "mapeo": {
            "anio": "anio",
            "provincia": "provincia",
            "valor": "pobreza_pct"
        }
    },
    {
        "ruta": DATA_DIR / "comercio_provincia.csv",
        "nombre": "ingresos empresariales",
        "agregacion": "sum",
        "mapeo": {
            "anio": "Anio",
            "provincia": "Provincia",
            "valor": "Actividades_Principales_Miles_B"
        }
    },
    {
        "ruta": DATA_DIR / "educacion_provincia.csv",
        "nombre": "matricula secundaria",
        "agregacion": "sum",
        "mapeo": {}
    }
]


# Mínimo de filas que el módulo de análisis exige antes de calcular correlaciones.
MINOBSERVACIONES = 5


# Normaliza las etiquetas geográficas conocidas a nombres de provincia/comarca.
geomape = {
    "bocas del toro": "bocas del toro",
    "cocle": "cocle",
    "colon": "colon",
    "chiriqui": "chiriqui",
    "darien": "darien",
    "herrera": "herrera",
    "los santos": "los santos",
    "panama": "panama",
    "panama oeste": "panama oeste",
    "veraguas": "veraguas",
    "ngabe bugle": "comarca ngabe bugle",
    "comarca ngabe bugle": "comarca ngabe bugle",
    "guna yala": "guna yala",
    "comarca guna yala": "guna yala",
    "embera": "embera",
    "comarca embera": "embera",
    "comarca embera wounaan": "embera"
}


# Etiquetas nacionales que se excluyen antes de agregar por ubicación.
TOTALES = {
    "total republica", "total", "total pais", "republica", "nacional"
}

# Etiquetas utilizadas al convertir ubicaciones a las dos zonas de análisis.
Zciudad = {"ciudad de panama", "ciudad"}

Zresto = {
    "resto", "resto del pais", "demas regiones",
    "otras regiones", "interior"
}

PANAMAPROVINCIAESCIUDAD = True


# Lectura de archivos CSV

def leerCsv(ruta):
    """Lee un CSV probando las codificaciones configuradas."""

    for enc in ("utf-8-sig", "latin-1"):
        try:
            return pandas.read_csv(
                ruta,
                sep=None,
                engine="python",
                encoding=enc
            )
        except UnicodeDecodeError:
            continue

    raise ValueError(f"No pude leer {ruta}")


# Agregación de datos

def agregar(dt, claves, nombre, agregacion):
    """Agrupa una tabla y calcula suma o promedio de una columna."""

    if agregacion == "sum":
        return dt.groupby(claves, as_index=False)[nombre].sum()

    if agregacion == "mean":
        return dt.groupby(claves, as_index=False)[nombre].mean()

    raise ValueError(
        f"Agregación '{agregacion}' no válida. Usa 'sum' o 'mean'."
    )


# Normalización de los CSV

def normalizar(ruta, nombre, agregacion="mean", mapeo=None):
    """Lee, limpia y agrega una fuente CSV por año y ubicación."""

    dt = leerCsv(ruta)
    mapeo = mapeo or {}

    coluAnio = mapeo.get("anio") or detectacsino(dt, "anio")
    coluProv = mapeo.get("provincia") or detectacsino(dt, "provincia")

    columnas_excluir = [
        c for c in (coluAnio, coluProv) if c is not None
    ]

    coluVal = mapeo.get("valor") or detectacsino(
        dt.drop(columns=columnas_excluir),
        "valor"
    )

    if (
        (coluAnio is None and "anio_fijo" not in mapeo)
        or coluVal is None
        or coluProv is None
    ):
        raise ValueError(
            f"{ruta}: no detecté 'anio', 'provincia' o 'valor'. "
            f"Columnas: {list(dt.columns)}. Usa mapeo en FUENTES."
        )

    out = pandas.DataFrame()

    if coluAnio is not None:
        out["anio"] = pandas.to_numeric(
            dt[coluAnio].astype(str).str.extract(
                r"((?:19|20)\d{2})"
            )[0],
            errors="coerce"
        )
    else:
        out["anio"] = mapeo["anio_fijo"]

    out[nombre] = limpianumere(dt[coluVal])

    if coluProv:
        out["provincia"] = dt[coluProv].map(limpiarTexte)
        out = out[~out["provincia"].isin(TOTALES)]

    n0 = len(out)

    out = out.dropna(subset=["anio", nombre])
    out["anio"] = out["anio"].astype(int)

    print(
        f"[{nombre}] {ruta}: {n0} filas, {len(out)} válidas "
        f"(anio='{coluAnio}', valor='{coluVal}', provincia='{coluProv}')"
    )

    claves = ["anio"] + (
        ["provincia"] if "provincia" in out.columns else []
    )

    return agregar(out, claves, nombre, agregacion)


# Normalización geográfica

def aProvincia(dt, nombre, agregacion):
    """Normaliza las ubicaciones conocidas y agrega por provincia."""

    dt = dt.copy()
    dt["provincia"] = dt["provincia"].map(geomape)

    faltan = dt["provincia"].isna().sum()

    if faltan:
        print(
            f"[{nombre}] {faltan} filas con lugar no reconocido. "
            "Revisa el diccionario geomape."
        )

    return agregar(
        dt.dropna(subset=["provincia"]),
        ["anio", "provincia"],
        nombre,
        agregacion
    )


def aDosZonas(dt, nombre, agregacion):
    """Agrupa las ubicaciones en ciudad de Panamá y resto del país."""

    def zona(l):
        """Asigna una etiqueta geográfica a ciudad o resto."""
        if l in Zciudad or (
            PANAMAPROVINCIAESCIUDAD and l == "panama"
        ):
            return "ciudad"

        return "resto"

    dt = dt.copy()
    dt["provincia"] = dt["provincia"].map(zona)

    return agregar(
        dt,
        ["anio", "provincia"],
        nombre,
        agregacion
    )


def aNacional(dt, nombre, agregacion):
    """Agrega una variable por año, sin conservar provincia."""

    return agregar(dt, ["anio"], nombre, agregacion)


# Unión de las fuentes de datos

def unirAdaptativo(fuentes):
    """Elige un nivel geográfico común y une las fuentes disponibles."""

    # Usa el nivel común más apropiado según las ubicaciones de cada fuente.
    if not all("provincia" in f["dt"].columns for f in fuentes):
        nivel, conv = "nacional", aNacional

    elif any(
        f["dt"]["provincia"].isin(Zciudad | Zresto).all()
        for f in fuentes
    ):
        nivel, conv = "zonas", aDosZonas

    else:
        nivel, conv = "provincia", aProvincia

    print(f"\nNivel de análisis: {nivel}")

    claves = (
        ["anio"] if nivel == "nacional"
        else ["anio", "provincia"]
    )

    dt = None

    # La unión interna conserva únicamente años y ubicaciones presentes en todas las fuentes.
    for f in fuentes:
        s = conv(
            f["dt"],
            f["nombre"],
            f["agregacion"]
        )[claves + [f["nombre"]]]

        dt = s if dt is None else dt.merge(
            s,
            on=claves,
            how="inner"
        )

        print(f"Tras unir '{f['nombre']}': {len(dt)} filas")

    return dt.sort_values(claves).reset_index(drop=True), nivel
