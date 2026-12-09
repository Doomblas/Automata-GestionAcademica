# Fase 6 — Resultados de la implementación

Fecha de verificación local: 2026-12-08. Entorno: Windows, Python 3.13.5,
rama `develop`. Responsable: Douglas Carreño (UNL, Teoría de Autómatas, grupo 6).

## Arquitectura

- Núcleo Python estándar (`re`, `deque`, `unittest`) separado de la UI.
- `app.py` (Streamlit) y `main.py` (CLI) reutilizan las mismas funciones y los
  mismos casos de `data/casos_prueba.json`.
- Sin base de datos, autenticación, Docker, frontend separado ni servicios
  externos. Dependencias locales: `streamlit==1.68.0`, `graphviz==0.21`,
  `pandas==3.1.2`.
- Diagramas DOT generados desde las estructuras reales: AFD desde la tabla de
  transiciones y árbol de derivación desde el árbol construido.

## Resultados reales por nivel

Casos de referencia cargados desde `data/casos_prueba.json`: 102 en total (48
aceptados y 54 rechazados).

| Nivel | Casos de referencia | Resultado verificado |
|---|---|---|
| Léxico (ER) | 80 (40 válidos, 40 inválidos) | 80/80 coinciden |
| AFD | 12 (4 aceptados, 8 rechazados) | 12/12 coinciden |
| GLC | 10 (4 aceptados, 6 rechazados) | 10/10 coinciden |

Pruebas adicionales verificadas:

- AFD: 30 transiciones de la tabla, símbolo `s`, símbolos desconocidos, `al`,
  `e`, trazas completas de `sal` y `salx`, `q2` acepta `x`, `qe` absorbente,
  clasificación aceptada/incompleta/rechazada y contenido del DOT.
- GLC: derivaciones exactas de los dos ejemplos del informe, cadena vacía,
  símbolo `S`, símbolos desconocidos, tres días, tres bloques, validez de cada
  producción y producto del árbol igual a la cadena.
- Semántica: cronología, contigüidad permitida, solapamientos, año nulo, rango
  de años y catálogo ficticio.
- Integración: demo `dbcrh,bcrh;dbcrh;`, código inválido, bloque incompleto,
  hora invertida, solapamiento, contigüidad, periodo incoherente, matrícula
  incompleta e ilegal.
- Interfaz: las seis secciones de Streamlit se ejecutaron con `AppTest` sin
  excepciones.

## Comandos ejecutados

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Salida real de las pruebas:

```text
Ran 46 tests in 1.863s

OK
```

La CLI se ejecutó con entradas simuladas para Léxico (`asignatura`, `MAT-101`),
AFD (`sal`), GLC (`dbcrh;`) e Integración demo; terminó sin errores.

## Discrepancias y decisiones documentadas

- El patrón Python de asignatura exige guion (`AAA-000`), aunque la ER2 formal
  del informe lo omitía; se conserva el patrón Python indicado en la
  especificación.
- El estado inicial del AFD es `qi`, no `q1`.
- La fuente usa `a1`; se conserva como transcripción y se prueba además `al`.
  Se representa ε con cadena vacía y se prueba `e` literal por separado.
- `0000-PER1` pasa el nivel léxico pero falla la semántica (año nulo).
- No se ejecutó JFLAP directamente: los resultados se comparan con los
  reportados en el informe grupal. No se editó el informe original.
- No se crearon archivos JFLAP ficticios.

## Limitaciones y evidencias

- La revisión visual de la interfaz y las capturas de pantalla quedan
  pendientes de una revisión humana; no se inventaron capturas ni porcentajes.
- El arranque de Streamlit se verificó de forma controlada y las secciones con
  `AppTest`, no con una inspección visual completa.
- Los datos son ficticios y no representan disponibilidad institucional real.
- OpenCode apoyó la implementación y las pruebas; la revisión humana final del
  grupo está pendiente.

## Pendientes

- Realizar la revisión visual final y capturar evidencias de la UI.
- Incorporar los archivos JFLAP si el grupo los dispone.
- Presentar la demo de 7 minutos descrita en el README.
