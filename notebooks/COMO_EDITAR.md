# Cómo editar los cuadernos del curso

Los cuadernos 02, 03 y 05 a 09 **se generan con un script**. Si se editan a mano y nadie pasa el cambio
al script, la próxima vez que alguien lo ejecute el cambio **se pierde sin aviso**.

| Cuaderno | Cómo se produce | Dónde se edita |
| --- | --- | --- |
| `01_introduccion.ipynb` | A mano (no tiene script) | Directamente en el `.ipynb` |
| `02_operaciones.ipynb` y `_soluciones` | `scripts/construir_cuaderno_02.py` | En el script |
| `03_tratamiento.ipynb` y `_soluciones` | `scripts/construir_cuaderno_03.py` | En el script |
| Módulo 04 (sin cuaderno) | Seis archivos `.py` en `notebooks/04_tablero/` | Directamente en cada `paso_N_….py` |
| `05_agentes.ipynb` y `_soluciones` | `scripts/construir_cuaderno_05.py` | En el script |
| Tablero del módulo 05 | `notebooks/05_agente/` (`motor.py`, `pintar.py` y tres páginas) | Directamente en cada `.py` |

El script produce **dos** cuadernos: el del participante y el de soluciones (con el argumento
`soluciones`). Por eso conviene editar el script: los dos quedan iguales y los ejercicios del
taller siguen funcionando en ambos.

## Las dos formas de trabajar

### A · Pedirle el cambio a Claude (recomendada)

Diga qué quiere cambiar, en palabras: *"en el cuaderno 03, sección 17, explica mejor la
similitud del coseno con un ejemplo de Guayaquil"*. Claude edita el script, vuelve a generar los
dos cuadernos y los prueba.

### B · Editar el cuaderno a mano y pedir que se sincronice

1. Edite el `.ipynb` en VS Code como quiera (textos, celdas nuevas, orden).
2. Dígale a Claude: *"sincroniza el cuaderno 03 con su script"*.
3. Claude ejecuta `python scripts/comparar_cuaderno.py 03` (y con `soluciones`), que muestra
   celda por celda qué cambió frente al script. Pasa esos cambios al script, vuelve a generar
   los cuadernos y confirma que `comparar_cuaderno.py` diga ✔.

**No ejecute el script generador antes de sincronizar:** borraría sus ediciones a mano.

## Después de cualquier cambio

```powershell
.venv\Scripts\python.exe scripts\construir_cuaderno_03.py .
.venv\Scripts\python.exe scripts\construir_cuaderno_03.py . soluciones
.venv\Scripts\python.exe scripts\comparar_cuaderno.py 03
.venv\Scripts\python.exe -m pytest --nbmake notebooks\03_tratamiento.ipynb notebooks\03_tratamiento_soluciones.ipynb
```

- Los cuadernos deben ejecutarse completos sin errores (regla 33).
- En el cuaderno sin resolver, el taller dice **"pendiente"**; en el de soluciones, **✔**.
- Si el cambio toca la presentación, vuelva a construirla:
  `python presentaciones/construir.py 03_tratamiento`.
- Registre el cambio en `CAMBIOS.md` (fecha · módulo · qué · por qué).

## Qué va en el cuaderno y qué va en la presentación

| Presentación (`presentaciones/NN_*`) | Cuaderno (`notebooks/NN_*.ipynb`) |
| --- | --- |
| Lo que se explica en voz alta: definiciones, ganchos, ejemplos, historia | El código y sus resultados |
| Notas del expositor (tecla S): fuentes, correcciones al material en R | Solo la definición mínima para entender una celda, en una línea |
| Explicación **general** de los "Manos a la obra" | Los "Manos a la obra" con **todo el detalle** (paso a paso, qué debería ver, qué hacer si falla) |
| Glosario y bibliografía | — |

- **Nada se repite**: si algo está en una de las dos piezas, no va en la otra.
- **Cada lámina** dice a qué sección del cuaderno corresponde (chip *📓 Cuaderno §N*). Los
  separadores *"Ahora, al cuaderno"* marcan cuándo cambiar, y al final está el *Mapa de la clase*.
- Al renumerar las secciones del cuaderno, actualice los chips y el mapa de la clase.
- Las presentaciones usan el estilo común `presentaciones/comun/estilos.css`.

## Cómo se escribe cada operación (constitución, reglas 24.1 y 24.2)

1. **🔍 Primero con poquitos:** el paso con 2 a 4 elementos (un punto, un polígono, pocas filas),
   con un dibujo o una tabla corta. Ahí se repasan las definiciones.
2. **📦 Después con todos:** una línea de pandas o geopandas, o la función del curso, sobre toda la
   base. Se cierra el punto.
3. **Código sencillo:** sin funciones para comparar, contar, filtrar o unir. Una función solo cuando
   junta muchos pasos que se repiten o la usan el tablero o el agente.
4. **El porqué en comentarios del código,** no en tablas de Markdown.

## Lo que NO se cambia al pulir cuadernos

- Las funciones de `geoia/`, las páginas de `app/` y las pruebas de `tests/`. Si al pulir aparece
  un error en una función, anótelo y corríjalo en el chat de construcción de módulos: allí se
  corren las pruebas de todos los módulos (regla 30).
- Los nombres de funciones, herramientas o parámetros (regla 29).
