# Ver las trazas del agente en LangSmith (OPCIONAL)

> **No es necesario para el curso.** El expositor muestra las trazas desde su pantalla. Sin
> LangSmith, el agente funciona exactamente igual.

**LangSmith** es la "caja negra del avión" del agente: guarda cada paso de una pregunta.
- qué preguntó el usuario;
- qué herramienta eligió el agente y con qué parámetros;
- qué le devolvió la herramienta;
- cuánto tardó y cuántos tokens usó.

## Activarlo

1. Cree una cuenta gratuita en [smith.langchain.com](https://smith.langchain.com) y genere una
   clave (*Settings → API Keys*).
2. En su archivo `.env` (nunca en el código), complete:
   ```
   LANGSMITH_TRACING=true
   LANGSMITH_API_KEY=su-clave
   LANGSMITH_PROJECT=geoia-curso
   ```
3. Vuelva a abrir el tablero o el cuaderno. La página Asistente mostrará "🔎 Las trazas se
   guardan en LangSmith". No hace falta cambiar ningún código.

## Ojo: las trazas salen de su computador

Se guardan en los servidores de LangSmith. Con los datos del curso no hay problema: son
simulados o públicos del INEC. Con datos reales de una empresa o de personas, revíselo antes con
quien corresponda.

## Desactivarlo

Borre `LANGSMITH_TRACING` o póngalo en `false`.
