# Población del Censo 2022 por parroquia · todo el país

- **Preparado**: 2026-12-05, con `scripts/preparar_censo.py --nivel parroquia`.
- **Población**: suma de `TOTPER` (personas por vivienda) de la tabla Vivienda de la [base del Censo 2022 por sector](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/sector/BDD_CPV2022_SECT_CSV.zip) del INEC, por provincia + cantón + parroquia (`I01 + I02 + I03`, 6 dígitos, texto).
- **Página de origen**: [Data – Censo Ecuador](https://www.censoecuador.gob.ec/data-censo-ecuador/) · [Guía de variables](https://www.ecuadorencifras.gob.ec/documentos/web-inec/bd-censo/5.GUIA_BASE_CPV_2022_v6.pdf).
- **Cifras**: 1,042 parroquias · 16,938,986 habitantes.
- **Polígonos**: no se incluyen; se unen por código con los límites del INEC del curso. Las parroquias creadas después de 2012 no tienen polígono allí y se informan como "sin unir".
- **Privacidad**: solo población total por parroquia; ningún dato de personas (regla 8).
- **Volver a generar u otra zona**: `python scripts/preparar_censo.py --help`.
