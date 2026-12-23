"""Funciones reutilizables del proyecto EDA de marketing bancario.

Se importan desde los notebooks con:
    from src.utils import ...
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# --- Rutas del proyecto (relativas a la raíz del repositorio) ---
RAIZ = Path(__file__).resolve().parents[1]
DATA_RAW = RAIZ / "data" / "raw"
DATA_PROCESSED = RAIZ / "data" / "processed"
IMAGES = RAIZ / "images"

# Meses en español tal y como aparecen en la columna `date` (p. ej. "2-agosto-2019")
MESES_ES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "octubre": 10, "noviembre": 11,
    "diciembre": 12,
}

# Columnas del CSV que vienen con coma decimal ("93,994") y se leen como texto
COLS_COMA_DECIMAL = ["cons.price.idx", "cons.conf.idx", "euribor3m", "nr.employed"]


def cargar_bank(ruta: Path = DATA_RAW / "bank-additional.csv") -> pd.DataFrame:
    """Lee el CSV de campañas tal cual, sin transformar.

    Args:
        ruta: ruta al archivo CSV.

    Returns:
        DataFrame en bruto.
    """
    return pd.read_csv(ruta)


def cargar_clientes(ruta: Path = DATA_RAW / "customer-details.xlsx") -> pd.DataFrame:
    """Lee todas las hojas del Excel de clientes y las une en un único DataFrame.

    Cada hoja corresponde a un año de alta; ese año se conserva en la columna
    `anio_alta_hoja` para no perder el origen del registro.

    Args:
        ruta: ruta al archivo Excel.

    Returns:
        DataFrame con los clientes de todas las hojas.
    """
    hojas = pd.read_excel(ruta, sheet_name=None)  # diccionario {nombre_hoja: DataFrame}
    return pd.concat(
        [hoja.assign(anio_alta_hoja=int(nombre)) for nombre, hoja in hojas.items()],
        ignore_index=True,
    )


def resumen_calidad(df: pd.DataFrame) -> pd.DataFrame:
    """Tabla resumen de calidad por columna: tipo, nulos, % nulos y valores únicos.

    Args:
        df: DataFrame a revisar.

    Returns:
        DataFrame con una fila por columna, ordenado por % de nulos.
    """
    return (
        pd.DataFrame({
            "tipo": df.dtypes.astype(str),
            "nulos": df.isna().sum(),
            "pct_nulos": (df.isna().mean() * 100).round(2),
            "unicos": df.nunique(dropna=True),
        })
        .sort_values("pct_nulos", ascending=False)
    )


def coma_a_numero(serie: pd.Series) -> pd.Series:
    """Convierte texto con coma decimal ("4,857") a número (4.857).

    Los valores no convertibles quedan como NaN (no se inventan valores).
    """
    return pd.to_numeric(serie.astype("string").str.replace(",", ".", regex=False), errors="coerce")


def parsear_fecha_es(serie: pd.Series) -> pd.Series:
    """Convierte fechas del tipo "2-agosto-2019" a datetime.

    Sustituye el nombre del mes por su número de forma vectorizada y después
    usa `pd.to_datetime` con formato explícito. Lo que no encaja queda en NaT.
    """
    partes = serie.astype("string").str.lower().str.strip().str.split("-", expand=True)
    mes = partes[1].map(MESES_ES)
    texto = partes[2] + "-" + mes.astype("Int64").astype("string") + "-" + partes[0]
    return pd.to_datetime(texto, format="%Y-%m-%d", errors="coerce")


def normalizar_texto(df: pd.DataFrame, columnas: list[str]) -> pd.DataFrame:
    """Pasa a minúsculas y quita espacios en columnas de texto (categorías homogéneas)."""
    df = df.copy()
    df[columnas] = df[columnas].apply(lambda s: s.str.strip().str.lower())
    return df


def comprobar_clave(df: pd.DataFrame, columna: str) -> dict:
    """Comprueba si una columna sirve como clave de unión.

    Returns:
        Diccionario con nº de filas, nulos, duplicados, longitudes del texto y si es única.
    """
    s = df[columna].astype("string")
    return {
        "filas": len(s),
        "nulos": int(s.isna().sum()),
        "duplicados": int(s.duplicated().sum()),
        "longitudes": sorted(s.str.len().dropna().unique().tolist()),
        "es_unica": bool(s.notna().all() and not s.duplicated().any()),
    }


def tasa_por_segmento(df: pd.DataFrame, columna: str, objetivo: str = "y",
                      orden: str | None = "tasa") -> pd.DataFrame:
    """Tasa de contratación por segmento, siempre con el tamaño del grupo.

    Args:
        df: DataFrame con la variable objetivo en 0/1.
        columna: variable por la que segmentar.
        objetivo: nombre de la columna 0/1.
        orden: "tasa" para ordenar de mayor a menor tasa; None para respetar el orden natural.

    Returns:
        DataFrame con n (tamaño), contrataciones, tasa (%) y diferencia frente a la media global (pp).
    """
    media = df[objetivo].mean() * 100
    tabla = (
        df.groupby(columna, observed=True, dropna=False)[objetivo]
        .agg(n="size", contrataciones="sum", tasa="mean")
        .assign(tasa=lambda t: (t["tasa"] * 100).round(2))
        .assign(dif_vs_media_pp=lambda t: (t["tasa"] - media).round(2))
    )
    return tabla.sort_values("tasa", ascending=False) if orden == "tasa" else tabla


def grafico_tasa(tabla: pd.DataFrame, titulo: str, xlabel: str, ax=None,
                 media: float | None = None, horizontal: bool = True, color: str = "#2b6cb0"):
    """Dibuja la tasa de contratación por segmento y anota el tamaño de cada grupo.

    Args:
        tabla: salida de `tasa_por_segmento`.
        titulo: título del gráfico.
        xlabel: etiqueta del eje de categorías.
        ax: eje de matplotlib (si no se da, se crea uno).
        media: tasa global en % para dibujar una línea de referencia.
        horizontal: barras horizontales (True) o verticales (False).
    """
    if ax is None:
        _, ax = plt.subplots(figsize=(9, 5))
    etiquetas = tabla.index.astype(str)
    if horizontal:
        barras = ax.barh(etiquetas, tabla["tasa"], color=color)
        ax.invert_yaxis()
        ax.set_xlabel("Tasa de contratación (%)")
        ax.set_ylabel(xlabel)
        if media is not None:
            ax.axvline(media, color="grey", ls="--", lw=1, label=f"Media global {media:.1f} %")
    else:
        barras = ax.bar(etiquetas, tabla["tasa"], color=color)
        ax.set_ylabel("Tasa de contratación (%)")
        ax.set_xlabel(xlabel)
        if media is not None:
            ax.axhline(media, color="grey", ls="--", lw=1, label=f"Media global {media:.1f} %")
    # Etiqueta con la tasa y el tamaño del grupo en cada barra
    ax.bar_label(barras, labels=[f"{t:.1f} % (n={n:,})".replace(",", ".")
                                 for t, n in zip(tabla["tasa"], tabla["n"])],
                 padding=3, fontsize=8)
    ax.set_title(titulo, fontsize=12, fontweight="bold")
    if media is not None:
        ax.legend(loc="lower right" if horizontal else "upper right", fontsize=8)
    ax.margins(x=0.25) if horizontal else ax.margins(y=0.2)
    return ax


def guardar_figura(fig, nombre: str) -> Path:
    """Guarda una figura en la carpeta images/ en PNG y devuelve su ruta."""
    IMAGES.mkdir(parents=True, exist_ok=True)
    ruta = IMAGES / f"{nombre}.png"
    fig.savefig(ruta, dpi=120, bbox_inches="tight")
    return ruta
