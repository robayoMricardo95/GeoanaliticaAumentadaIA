# Cómo editar los cuadernos del curso

Los cuadernos 02, 03 y 04 **se generan con un script**. Si se editan a mano y nadie pasa el cambio
al script, la próxima vez que alguien lo ejecute el cambio **se pierde sin aviso**.

| Cuaderno | Cómo se produce | Dónde se edita |
| --- | --- | --- |
| `01_introduccion.ipynb` | A mano (no tiene script) | Directamente en el `.ipynb` |
| `02_operaciones.ipynb` y `_soluciones` | `scripts/construir_cuaderno_02.py` | En el script |
| `03_tratamiento.ipynb` y `_soluciones` | `scripts/construir_cuaderno_03.py` | En el script |
| `04_tableros.ipynb` y `_soluciones` | `scripts/construir_cuaderno_04.py` | En el script |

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

## Lo que NO se cambia al pulir cuadernos

- Las funciones de `geoia/`, las páginas de `app/` y las pruebas de `tests/`. Si al pulir aparece
  un error en una función, anótelo y corríjalo en el chat de construcción de módulos: allí se
  corren las pruebas de todos los módulos (regla 30).
- Los nombres de funciones, herramientas o parámetros (regla 29).
