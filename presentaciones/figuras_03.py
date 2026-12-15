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
from sklearn.feature_extraction.text import CountVectorizer  # noqa: E402

from geoia import introduccion as gi  # noqa: E402
from geoia import tratamiento as gt  # noqa: E402

CARPETA = Path(__file__).resolve().parent / "03_tratamiento" / "figuras"
GRIS = "#5f6b76"


def _ejes_limpios(ax):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)


def dimensiones() -> plt.Figure:
    """Cuánto cumple cada dimensión de calidad y cuántos registros tienen problemas."""
    tabla = gt.diagnosticar_calidad(gt.cargar_cajeros(validados=False)).iloc[::-1]
    total = 25_028
    cumple = 100 - tabla["porcentaje"]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.barh(tabla["dimension"], cumple, color="#1a9850", label="cumple")
    ax.barh(tabla["dimension"], tabla["porcentaje"], left=cumple, color="#d73027", label="con problema")
    for y, (dimension, malos, porcentaje) in enumerate(zip(tabla["dimension"], tabla["registros"],
                                                           tabla["porcentaje"])):
        ax.text(1.5, y, f"{100 - porcentaje:.1f} % cumple", va="center", color="white",
                fontsize=13, fontweight="bold")
        ax.text(101.5, y, f"{malos:,} con problema ({porcentaje:.2f} %)".replace(",", " "),
                va="center", fontsize=12, color="#b4443c")
    ax.set_xlim(0, 135)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xlabel(f"% de los {total:,} registros".replace(",", " "), fontsize=11)
    ax.tick_params(axis="y", labelsize=13)
    ax.set_title("Cajeros 2020 (simulado): casi todo cumple; el rojo es lo que hay que arreglar",
                 loc="left", fontsize=13)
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





def versiones_latitud() -> plt.Figure:
    """Dónde caería la latitud «-219000» según dónde se ponga el punto decimal."""
    original, longitud, provincia = "-219000", -79.9, "09"
    versiones = gt.corregir_latitud([original]).iloc[0].dropna()
    provincias = gi.cargar_limites("provincias", simplificado=True)
    provincias = provincias[provincias["codigo_provincia"] != "20"]
    dentro = gt._dentro_de([provincia] * len(versiones), [longitud] * len(versiones),
                           versiones.to_numpy())
    fig, ax = plt.subplots(figsize=(8, 8))
    provincias.plot(ax=ax, color="#f4f4f4", edgecolor="#9aa3ab", linewidth=0.5)
    provincias[provincias["codigo_provincia"] == provincia].plot(ax=ax, color="#dbe8f5",
                                                                 edgecolor="#2c5d8a", linewidth=1.5)
    for valor, ok in zip(versiones.to_numpy(), dentro):
        ax.scatter(longitud, valor, s=260 if ok else 110, zorder=3, edgecolor="white", linewidth=1.5,
                   c=gt.COLORES_SEMAFORO["verde" if ok else "rojo"])
    ax.annotate("−2,19: cae en Guayas ✔", (longitud, -2.19), xytext=(14, -4), textcoords="offset points",
                fontsize=15, fontweight="bold", color="#1a7a43")
    ax.annotate("0,219 · 0,0219 · −0,219 …\nquedan fuera de Guayas ✘", (longitud, 0.0), xytext=(14, 0),
                textcoords="offset points", fontsize=13, color="#b4443c", va="center")
    ax.set_ylim(-5.1, 1.6)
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
    """Dónde puso Nominatim cada calle frente al cruce real (con zoom a los puntos)."""
    muestra = gt.muestra_direcciones(30).head(15)
    resultado = gt.geocodificar_nominatim()
    calles = resultado[resultado["intento"] == "solo la calle"].reset_index(drop=True)
    parroquia = gi.cargar_limites("parroquias", simplificado=True)
    parroquia = parroquia[parroquia["codigo_parroquia"] == "170150"]
    reales = muestra.geometry
    fig, ax = plt.subplots(figsize=(9, 9))
    parroquia.plot(ax=ax, color="#f4f4f4", edgecolor="#9aa3ab")
    for real, (_, fila) in zip(reales, calles.iterrows()):
        if pd.notna(fila["latitud"]):
            ax.plot([real.x, fila["longitud"]], [real.y, fila["latitud"]], color=GRIS, lw=1.6)
    ax.scatter(reales.x, reales.y, s=170, c=gt.COLORES_SEMAFORO["verde"], label="la esquina real",
               zorder=3, edgecolor="white", linewidth=1.5)
    ax.scatter(calles["longitud"], calles["latitud"], s=120, c=gt.COLORES_SEMAFORO["rojo"],
               label="lo que respondió Nominatim", zorder=3, edgecolor="white", linewidth=1.5)
    xs = list(reales.x) + list(calles["longitud"].dropna())
    ys = list(reales.y) + list(calles["latitud"].dropna())
    margen = 0.012
    ax.set_xlim(min(xs) - margen, max(xs) + margen)
    ax.set_ylim(min(ys) - margen, max(ys) + margen)
    mediana = calles["distancia_al_real_m"].median()
    ax.set_title(f"Cada línea: cuánto se equivocó · mediana {mediana:.0f} m", fontsize=15)
    ax.legend(loc="upper left", fontsize=13)
    ax.set_axis_off()
    plt.close(fig)
    return fig


def embeddings() -> plt.Figure:
    """Seis frases en un plano: los 768 números del modelo, resumidos en dos con PCA."""
    from sentence_transformers import SentenceTransformer
    from sklearn.decomposition import PCA

    grupos = {"Animales": ("#2b7a8b", ["El perro duerme", "El gato duerme"]),
              "Muebles": ("#b9802f", ["La cama es cómoda", "El sofá es cómodo"]),
              "Realeza": ("#5a5fa8", ["El rey gobierna", "La reina gobierna"])}
    frases = [f for _, lista in grupos.values() for f in lista]
    modelo = SentenceTransformer("sentence-transformers/paraphrase-multilingual-mpnet-base-v2")
    plano = PCA(2).fit_transform(modelo.encode(frases, normalize_embeddings=True))
    fig, ax = plt.subplots(figsize=(7, 5.4))
    for k, (grupo, (color, lista)) in enumerate(grupos.items()):
        xy = plano[2 * k:2 * k + 2]
        centro = xy.mean(axis=0)
        radio = np.linalg.norm(xy[0] - xy[1]) / 2 + 0.13
        ax.add_patch(plt.Circle(centro, radio, color=color, alpha=0.13))
        ax.text(centro[0], centro[1] + radio + 0.1, grupo, ha="center", color=color, fontsize=21, fontweight="bold")
        ax.scatter(*xy.T, s=150, color=color, zorder=3)
        arriba = 0 if xy[0][1] > xy[1][1] else 1
        for i, texto in enumerate(lista):
            ax.annotate(texto, xy[i], xytext=(0, 13 if i == arriba else -30), textcoords="offset points",
                        ha="center", fontsize=18, color="#1e2a3b")
    ax.set_aspect("equal")
    ax.margins(0.2)
    ax.autoscale_view()
    ax.set_xticks([])
    ax.set_yticks([])
    for lado in ax.spines.values():
        lado.set_color("#dfe4ec")
    fig.tight_layout()
    plt.close(fig)
    return fig


def main() -> None:
    CARPETA.mkdir(parents=True, exist_ok=True)
    figuras = {
        "dimensiones": dimensiones,
        "semaforo_nacional": semaforo_nacional,
        "versiones_latitud": versiones_latitud,
        "similitud": similitud,
        "nominatim": nominatim,
        "embeddings": embeddings,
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
