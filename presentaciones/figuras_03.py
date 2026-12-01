"""Genera las figuras de la presentación del módulo 03 con las funciones oficiales de geoia.

Uso (desde la carpeta del curso):

    python presentaciones/figuras_03.py

Necesita las bases del curso (Data Points). Las figuras se guardan en
presentaciones/03_tratamiento/figuras/ como JPEG livianos.
"""

import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore")

import geopandas as gpd  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.colors import LogNorm  # noqa: E402
from sklearn.feature_extraction.text import CountVectorizer  # noqa: E402

from geoia import introduccion as gi  # noqa: E402
from geoia import tratamiento as gt  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "03_tratamiento" / "figuras"
GRIS = "#5f6b76"


def _ejes_limpios(ax):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)


def dimensiones() -> plt.Figure:
    """Porcentaje de registros afectados en cada dimensión DAMA."""
    tabla = gt.diagnosticar_calidad(gt.cargar_cajeros(validados=False)).iloc[::-1]
    fig, ax = plt.subplots(figsize=(9, 4.2))
    barras = ax.barh(tabla["dimension"], tabla["porcentaje"], color="#2c5d8a")
    for barra, (registros, porcentaje) in zip(barras, zip(tabla["registros"], tabla["porcentaje"])):
        ax.text(barra.get_width() + 0.08, barra.get_y() + barra.get_height() / 2,
                f"{porcentaje:.2f} % ({registros:,})".replace(",", " "), va="center", fontsize=11)
    ax.set_xlabel("% de los 25 028 registros")
    ax.set_xlim(0, tabla["porcentaje"].max() * 1.35)
    ax.set_title("Cajeros 2020 (simulado): las cinco preguntas de calidad", loc="left")
    _ejes_limpios(ax)
    plt.close(fig)
    return fig


def semaforo_nacional() -> plt.Figure:
    """Mapa del semáforo de calidad de los cajeros de abril."""
    validados = gt.cargar_cajeros()
    abril = validados[(validados["mes"] == "2020-04-01")].copy()
    abril["lat"] = abril["latitud"].fillna(abril["latitud_leida"])
    abril["lon"] = abril["longitud"].fillna(abril["longitud_leida"])
    abril = abril[gt._en_rango(abril["lat"], abril["lon"])]
    provincias = gi.cargar_limites("provincias", simplificado=True)
    provincias = provincias[provincias["codigo_provincia"] != "20"]
    fig, ax = plt.subplots(figsize=(8, 8.5))
    provincias.plot(ax=ax, color="#f4f4f4", edgecolor="#9aa3ab", linewidth=0.4)
    for color, tamano in (("verde", 4), ("amarillo", 22), ("naranja", 22), ("revisión", 26),
                          ("rojo", 26)):
        sub = abril[abril["semaforo"] == color]
        if len(sub):
            ax.scatter(sub["lon"], sub["lat"], s=tamano, c=gt.COLORES_SEMAFORO[color],
                       edgecolor="white" if color != "verde" else "none", linewidth=0.4,
                       label=f"{color} ({len(sub):,})".replace(",", " "), zorder=3)
    ax.legend(loc="lower left", title="Semáforo · abril 2020", frameon=True)
    ax.set_title("Cada punto dice cuánto se le puede creer (simulado)")
    ax.set_axis_off()
    plt.close(fig)
    return fig


def python_vs_r() -> plt.Figure:
    """Matriz de confusión entre la calidad de R y el semáforo de Python."""
    comparacion = gt.comparar_con_r()
    matriz = comparacion["matriz"]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.imshow(matriz.to_numpy() + 0.5, cmap="Blues", norm=LogNorm())
    ax.set_xticks(range(matriz.shape[1]), matriz.columns, rotation=30, ha="right")
    ax.set_yticks(range(matriz.shape[0]), matriz.index)
    for i in range(matriz.shape[0]):
        for j in range(matriz.shape[1]):
            valor = matriz.iat[i, j]
            if valor:
                ax.text(j, i, f"{valor:,}".replace(",", " "), ha="center", va="center",
                        color="white" if valor > 1000 else "#222222", fontsize=10)
    ax.set_xlabel("Semáforo en Python")
    ax.set_ylabel("Calidad en R (script 3.2)")
    ax.set_title(f"Python frente a R: {comparacion['coincidencia']:.1%} de coincidencia en "
                 f"{comparacion['filas_cruzadas']:,} registros".replace(",", " "), loc="left")
    plt.close(fig)
    return fig


def versiones_latitud() -> plt.Figure:
    """Las 10 versiones de una latitud sin punto decimal y cuál cae en su provincia."""
    original, longitud, provincia = "-219000", -79.9, "09"
    versiones = gt.corregir_latitud([original]).iloc[0]
    provincias = gi.cargar_limites("provincias", simplificado=True)
    provincias = provincias[provincias["codigo_provincia"] != "20"]
    fig, ax = plt.subplots(figsize=(7.5, 8))
    provincias.plot(ax=ax, color="#f4f4f4", edgecolor="#9aa3ab", linewidth=0.4)
    provincias[provincias["codigo_provincia"] == provincia].plot(ax=ax, color="#e8f0f8",
                                                                 edgecolor="#2c5d8a")
    dentro = gt._dentro_de([provincia] * len(versiones), [longitud] * len(versiones),
                           versiones.to_numpy())
    lineas = []
    for (nombre, valor), ok in zip(versiones.items(), dentro):
        if np.isnan(valor):
            lineas.append(f"   {nombre:>8}  fuera del país")
            continue
        ax.scatter(longitud, valor, s=110 if ok else 45, zorder=3,
                   c=gt.COLORES_SEMAFORO["verde" if ok else "rojo"], edgecolor="white")
        lineas.append(f"{'✔' if ok else '✘'}  {nombre:>8}  {valor:9.5f}")
        if ok:
            ax.annotate(f"{valor:.3f}: cae en Guayas", (longitud, valor), xytext=(10, 0),
                        textcoords="offset points", fontsize=10, va="center", fontweight="bold")
    ax.text(1.02, 0.5, "Versiones de la latitud\n\n" + "\n".join(lineas), transform=ax.transAxes,
            fontsize=9.5, family="monospace", va="center",
            bbox={"boxstyle": "round", "facecolor": "white", "edgecolor": "#d9dee3"})
    ax.set_title(f"Latitud escrita «{original}» (Guayas): se prueban todas las versiones a la vez",
                 fontsize=11)
    ax.set_axis_off()
    plt.close(fig)
    return fig


def similitud() -> plt.Figure:
    """Dos direcciones como vectores de conteo de palabras."""
    a, b = "Av. 10 de Agosto y Cuero y Caicedo, esquina", "10 DE AGOSTO N24-55 Y CUERO Y CAICEDO"
    documentos = [" ".join(gt.palabras_direccion(a)), " ".join(gt.palabras_direccion(b))]
    vectorizador = CountVectorizer(analyzer=str.split, lowercase=False)
    conteos = vectorizador.fit_transform(documentos).toarray()
    palabras = vectorizador.get_feature_names_out()
    valor = gt.similitud_direcciones(a, b)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    x = np.arange(len(palabras))
    ax.bar(x - 0.2, conteos[0], width=0.4, color="#2c5d8a", label=a)
    ax.bar(x + 0.2, conteos[1], width=0.4, color="#e0a800", label=b)
    ax.set_xticks(x, palabras)
    ax.set_yticks([0, 1])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), fontsize=9, frameon=False)
    ax.set_title(f"Similitud del coseno = {valor:.2f} → {gt.clasificar_similitud(valor)}",
                 loc="left")
    _ejes_limpios(ax)
    plt.close(fig)
    return fig


def nominatim() -> plt.Figure:
    """Dónde puso Nominatim cada calle frente al cruce real."""
    muestra = gt.muestra_direcciones(30).head(15)
    resultado = gt.geocodificar_nominatim()
    calles = resultado[resultado["intento"] == "solo la calle"].reset_index(drop=True)
    parroquia = gi.cargar_limites("parroquias", simplificado=True)
    parroquia = parroquia[parroquia["codigo_parroquia"] == "170150"]
    fig, ax = plt.subplots(figsize=(6.5, 8.5))
    parroquia.plot(ax=ax, color="#f4f4f4", edgecolor="#9aa3ab")
    reales = muestra.geometry
    for real, (_, fila) in zip(reales, calles.iterrows()):
        if pd.notna(fila["latitud"]):
            ax.plot([real.x, fila["longitud"]], [real.y, fila["latitud"]], color=GRIS, lw=0.8)
    ax.scatter(reales.x, reales.y, s=60, c=gt.COLORES_SEMAFORO["verde"], label="cruce real",
               zorder=3, edgecolor="white")
    ax.scatter(calles["longitud"], calles["latitud"], s=40, c=gt.COLORES_SEMAFORO["rojo"],
               label="Nominatim (solo la calle)", zorder=3, edgecolor="white")
    mediana = calles["distancia_al_real_m"].median()
    ax.set_title(f"Nominatim no entiende «calle X y calle Y»\nCon solo la calle: mediana "
                 f"{mediana:.0f} m del cruce real", fontsize=11)
    ax.legend(loc="lower left")
    ax.set_axis_off()
    plt.close(fig)
    return fig


def main() -> None:
    CARPETA.mkdir(parents=True, exist_ok=True)
    figuras = {
        "dimensiones": dimensiones,
        "semaforo_nacional": semaforo_nacional,
        "python_vs_r": python_vs_r,
        "versiones_latitud": versiones_latitud,
        "similitud": similitud,
        "nominatim": nominatim,
    }
    for nombre, funcion in figuras.items():
        try:
            figura = funcion()
        except (FileNotFoundError, gi.ErrorGeoIA) as error:
            print(f"✘ {nombre}: se omite ({error})")
            continue
        ruta = CARPETA / f"{nombre}.jpg"
        figura.savefig(ruta, dpi=100, bbox_inches="tight", pil_kwargs={"quality": 82})
        print(f"✔ {ruta.name} ({ruta.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
