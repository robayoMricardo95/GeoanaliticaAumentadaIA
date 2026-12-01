"""Consulta única del autor a Nominatim (OpenStreetMap) para la demo del módulo 03.

Geocodifica 15 cruces de calles **simulados** (de ``gt.muestra_direcciones``) respetando la
política de uso de Nominatim: una consulta por segundo, un nombre de cliente genérico y nada de
datos personales. Guarda los resultados en ``datos/publicos/Nominatim/`` para que en clase no
haga falta internet.

Uso (desde la carpeta del curso, con internet):

    python scripts/demo_nominatim.py
"""

from datetime import date

from geoia import tratamiento as gt

CANTIDAD = 15


def main() -> None:
    muestra = gt.muestra_direcciones(30).head(CANTIDAD)
    intentos = []
    # Intento 1: el cruce ("calle X y calle Y"). Intento 2: solo la calle principal.
    for nombre, columna in (("cruce", "consulta"), ("solo la calle", "consulta_calle")):
        resultado = gt.geocodificar_nominatim(muestra[columna].tolist(), usar_guardado=False,
                                              puntos_reales=muestra.geometry)
        if resultado["guardado"].any():
            raise SystemExit("No hubo conexión con Nominatim: no se guardó nada nuevo.")
        resultado["intento"] = nombre
        intentos.append(resultado)
    resultado = gt.pd.concat(intentos, ignore_index=True)
    gt.RUTA_NOMINATIM.parent.mkdir(parents=True, exist_ok=True)
    columnas = ["intento", "direccion", "resultado", "motivo", "direccion_encontrada",
                "latitud", "longitud", "distancia_al_real_m", "consultado_el"]
    resultado[columnas].to_csv(gt.RUTA_NOMINATIM, index=False, encoding="utf-8")
    (gt.RUTA_NOMINATIM.parent / "fuente.md").write_text(
        "# Demo de geocodificación con Nominatim\n\n"
        f"- **Consultado el:** {date.today():%Y-%m-%d}, con `scripts/demo_nominatim.py`.\n"
        "- **Servicio:** Nominatim (https://nominatim.openstreetmap.org), una consulta por "
        "segundo, cliente `curso-geoia-python`.\n"
        "- **Direcciones:** cruces de calles **simulados** a partir de las vías de "
        "OpenStreetMap de Quito urbano (`gt.muestra_direcciones`, semilla 2026). No hay datos "
        "personales.\n"
        "- **Licencia de los resultados:** © colaboradores de OpenStreetMap, ODbL "
        "(https://www.openstreetmap.org/copyright).\n",
        encoding="utf-8")
    encontrados = (resultado["resultado"] == "encontrado").sum()
    print(f"✔ {encontrados} de {len(resultado)} encontrados · guardado en {gt.RUTA_NOMINATIM}")
    print(resultado[["intento", "direccion", "resultado", "distancia_al_real_m"]].to_string())


if __name__ == "__main__":
    main()
