# Emergencias del ECU 911 por parroquia · 2022

- **Preparado**: 2026-12-05  con `scripts/descargar_ecu911.py --anio 2022`.
- **Fuente**: Servicio Integrado de Seguridad ECU 911  "ECU911_Base de Emergencias"  [portal de datos abiertos del Ecuador](https://www.datosabiertos.gob.ec/dataset/base-de-emergencias). Licencia Creative Commons Atribución (CC-BY).
- **Meses**: 202201  202202  202203  202204  202205  202206  202207  202208  202209  202210  202211  202212.
- **Cifras**: 3 629 882 emergencias en 1 040 parroquias.
- **Qué es**: emergencias **coordinadas** por el ECU 911 (llamadas y alertas atendidas), contadas por la parroquia donde se generó la alerta. No es lo mismo que delitos denunciados: depende de quién llama y de dónde hay cobertura.
- **Privacidad**: la base pública no trae datos de personas; aquí solo se guarda el conteo por parroquia, servicio y subtipo.
- **Volver a generar u otro año**: `python scripts/descargar_ecu911.py --help`.
