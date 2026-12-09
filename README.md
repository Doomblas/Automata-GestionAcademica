# Automata-GestionAcademica — Fase 6

Prototipo de gestión académica que integra tres niveles formales sobre datos
ficticios: **expresiones regulares**, **autómata finito determinista (AFD)** y
**gramática libre de contexto (GLC)**. Proyecto de la Unidad 2 de Teoría de
Autómatas, UNL, grupo 6. Responsable: Douglas Carreño.

> Todos los datos (asignaturas, aulas, periodos, horarios) son ficticios. El
> repositorio no publica documentos, datos personales ni material privado.

## Objetivo

Demostrar, con un núcleo verificable y una interfaz de defensa, cómo un mismo
dominio académico se valida en tres niveles independientes y luego se integra:

1. **Léxico (ER):** asignatura, aula, franja y periodo con `re.fullmatch`.
2. **Autómata (AFD):** secuencia de eventos de matrícula y estado final.
3. **Gramática (GLC):** derivación y árbol real del horario abstracto.

La semántica (cronología, solapamientos, catálogo) complementa a los modelos; no
los sustituye. La cadena abstracta solo se construye con bloques completos.

## Instalación en Windows

Desde la raíz del repositorio:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Comandos de ejecución

```powershell
# Pruebas automáticas
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# CLI interactiva de demostración
.\.venv\Scripts\python.exe main.py

# Interfaz Streamlit
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Estructura

```
app.py                       # UI Streamlit
main.py                      # CLI interactiva y demo
src/__init__.py
src/lexico.py                # ER y validar(tipo, valor)
src/automata.py              # AFD, simulador, tabla y DOT
src/gramatica.py             # derivación BFS, árbol real y DOT
src/semantica.py             # cronología, solapamientos y catálogo
src/integracion.py           # integración de los tres niveles
data/casos_prueba.json       # fuente única de casos y resultados esperados
tests/                       # pruebas unittest por nivel e integración
evidencias/fase6_resultados.md
requirements.txt
README.md
```

## Modelos implementados

### Léxico

```python
ER = {
    'asignatura': r'^[A-Z]{3}-[0-9]{3}$',
    'aula': r'^(B[0-9]-[0-9]{3}|LAB-[0-9]{2})$',
    'franja': r'^([01][0-9]|2[0-3]):[0-5][0-9]-([01][0-9]|2[0-3]):[0-5][0-9]$',
    'periodo': r'^([0-9]{4}-PER[12]|[0-9]{4}-[0-9]{4})$',
}
```

`validar` no recorta espacios ni cambia mayúsculas; un tipo desconocido produce
un `ValueError` controlado.

### AFD

Estados `Q={qi,q0,q1,q2,q3,qe}`, alfabeto `Σ={s,a,l,x,r}` (solicitar, aprobar,
legalizar, anular, rechazar), inicial `qi` y finales `{q2,q3}`. La tabla de 30
transiciones es la única fuente para simulador, tabla y diagrama. `qe` es
absorbente; un símbolo ajeno a `Σ` se rechaza explícitamente. `sa` queda
incompleta; `sr` es un cierre válido, no una legalización.

### GLC

```python
GLC = {'S': ['D', 'DS'], 'D': ['dL;'], 'L': ['B', 'B,L'], 'B': ['bcrh']}
```

`S` horario, `D` día, `L` lista de bloques, `B` bloque. `derivar` es BFS por la
izquierda con poda de prefijo, exceso de terminales y longitud. `arbol` construye
el árbol real y su producto debe coincidir con la cadena. El lenguaje también es
regular, pero se implementa con GLC según la especificación; la gramática es no
ambigua.

## Ejemplos rápidos

- Léxico válido: `MAT-101`, `LAB-03`, `07:30-09:30`, `2026-PER1`.
- Léxico inválido: `MAT#101`, `LAB-003`, `25:00-09:30`, `2026-PER3`.
- AFD aceptadas: `sal` (q2, legalizada), `sax` (q3, anulación), `sr` (q3, cierre).
- AFD rechazadas: `sl`, `saxa`, `sa` (incompleta, q1).
- GLC aceptadas: `dbcrh;`, `dbcrh,bcrh;`, `dbcrh;dbcrh;`.
- GLC rechazadas: `d;`, `dbcr;`, `dbcrh`.

Demo integrada: periodo `2026-PER1`, eventos `sal`, lunes con
`MAT-101/B1-202/07:30-09:30` e `INF-205/LAB-03/09:30-11:30`, martes con
`RED-302/B2-305/14:00-16:00`; cadena `dbcrh,bcrh;dbcrh;`.

## Pruebas

`data/casos_prueba.json` es la fuente única de casos de referencia: 80 de ER, 12
de AFD y 10 de GLC (48 aceptados y 54 rechazados), más pruebas adicionales. Las
pruebas cargan ese JSON y no fabrican resultados. También se incluyen pruebas de
semántica, integración y un control de las seis secciones de Streamlit con
`AppTest`.

Resultado esperado de la verificación local:

```text
Ran 46 tests ... OK
```

## Justificación de tecnologías

- **Streamlit:** permite una interfaz de defensa en Python puro, sin frontend
  separado, reutilizando exactamente el mismo núcleo que la CLI.
- **DOT con `st.graphviz_chart`:** el diagrama del AFD y el árbol de derivación
  se generan desde las estructuras reales; si el render falla, la UI muestra el
  árbol textual como respaldo.
- **Núcleo con biblioteca estándar (`re`, `deque`, `unittest`)** y sin base de
  datos, autenticación, Docker ni servicios externos.

## Limitaciones

- Los datos y catálogos son ficticios; no representan disponibilidad ni
  vigencia institucional real.
- La poda de `derivar` es adecuada para esta GLC, no es universal.
- La revisión visual de la UI y las capturas de pantalla quedan pendientes de
  una revisión humana; el arranque y las secciones se verificaron con
  `AppTest`.
- No se ejecutó JFLAP directamente: se comparan los resultados reportados en el
  informe grupal.

## Crédito

Algoritmo de derivación adaptado de la plantilla y guía docente del curso. El
desarrollo y las pruebas contaron con el apoyo de OpenCode; la revisión humana
final es responsabilidad del grupo.

## Demo de 7 minutos

1. **Léxico (2 min):** `MAT-101`, `LAB-03`, `07:30-09:30` frente a `MAT#101`,
   `LAB-003`, `25:00-09:30`.
2. **AFD (2 min):** `sal`, `sax`, `sr` frente a `sl`, `saxa`, `sa`.
3. **GLC (2 min):** `dbcrh;`, `dbcrh,bcrh;`, `dbcrh;dbcrh;` frente a `d;`,
   `dbcr;`, `dbcrh`.
4. **Integración (1 min):** ejecutar la demo y mostrar resultados por nivel.
