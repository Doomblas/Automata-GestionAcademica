"""Interfaz Streamlit de la Fase 6: gestión académica."""

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from src import automata, gramatica, integracion, lexico, semantica

st.set_page_config(page_title="Gestión académica · Fase 6", layout="wide")

RUTA_CASOS = Path(__file__).resolve().parent / 'data' / 'casos_prueba.json'


@st.cache_data
def cargar_casos():
    with RUTA_CASOS.open(encoding='utf-8') as archivo:
        return json.load(archivo)


CASOS = cargar_casos()


def mostrar_dot(dot, texto_alternativo=None):
    try:
        st.graphviz_chart(dot)
        return True
    except Exception as exc:  # pragma: no cover - depende del entorno gráfico
        st.warning(f'No se pudo renderizar el diagrama DOT: {exc}')
        st.code(texto_alternativo or dot, language='text')
        return False


def pagina_inicio():
    st.title('Gestión académica mediante autómatas')
    st.markdown(
        'Prototipo de la **Unidad 2 – Teoría de Autómatas (UNL, grupo 6)** que '
        'integra tres niveles formales sobre datos ficticios.'
    )
    col1, col2, col3 = st.columns(3)
    with col1:
        st.subheader('1. Léxico')
        st.write('Expresiones regulares para asignatura, aula, franja y periodo.')
    with col2:
        st.subheader('2. Autómata')
        st.write('AFD para los eventos de una matrícula: solicitar, aprobar, legalizar, anular y rechazar.')
    with col3:
        st.subheader('3. Gramática')
        st.write('GLC que deriva el horario abstracto de días y bloques, con árbol real.')
    st.info(
        'Los tres niveles se calculan por separado y la semántica complementa a los '
        'modelos. Todos los datos del catálogo son ficticios.'
    )


def pagina_lexico():
    st.title('Nivel léxico')
    tipo = st.selectbox('Tipo de dato', lexico.TIPOS)
    st.caption('Patrón de la expresión regular (validación con re.fullmatch):')
    st.code(lexico.ER[tipo], language='regex')
    valor = st.text_input('Entrada editable', value='MAT-101')
    if lexico.validar(tipo, valor):
        st.success(f'La cadena {valor!r} es válida para {tipo}.')
    else:
        st.error(f'La cadena {valor!r} no es válida para {tipo}.')
    validos, invalidos = lexico.PRUEBAS_ER[tipo]
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('**Ejemplos válidos**')
        for ejemplo in validos:
            st.code(ejemplo if ejemplo else '(cadena vacía)')
    with col2:
        st.markdown('**Ejemplos inválidos**')
        for ejemplo in invalidos:
            st.code(ejemplo if ejemplo else '(cadena vacía)')


def pagina_afd():
    st.title('Simulador AFD')
    st.write(
        'Eventos: **s** solicitar, **a** aprobar, **l** legalizar, **x** anular, '
        '**r** rechazar. Puede escribir símbolos (`sal`) o nombres '
        '(`solicitar aprobar legalizar`).'
    )
    entrada = st.text_input('Eventos editables', value='sal')
    eventos = automata.parse_eventos(entrada)
    detalle = automata.evaluar(automata.AFD, eventos)

    col1, col2, col3 = st.columns(3)
    col1.metric('Clasificación', detalle['clasificacion'])
    col2.metric('Estado final', detalle['estado_final'])
    col3.metric('Acepta', 'sí' if detalle['acepta'] else 'no')
    st.write('**Traza:**', ' → '.join(detalle['traza']))
    st.caption(detalle['detalle'])

    izq, der = st.columns(2)
    with izq:
        st.subheader('Leyenda de estados')
        for estado in automata.ESTADOS:
            st.write(f'- `{estado}`: {automata.NOMBRES_ESTADO[estado]}')
        st.subheader('Tabla de transición')
        st.table(automata.tabla_transiciones())
    with der:
        st.subheader('Diagrama DOT')
        mostrar_dot(automata.generar_dot(), automata.generar_dot())


def pagina_glc():
    st.title('Motor de derivación GLC')
    st.code('S → D | DS\nD → dL;\nL → B | B,L\nB → bcrh', language='text')
    st.caption(
        'Terminales: d inicio de día, b inicio de bloque, c asignatura, r aula, '
        'h franja, ; cierre y , separador.'
    )
    cadena = st.text_input('Cadena editable', value='dbcrh,bcrh;dbcrh;')
    pasos = gramatica.derivar(gramatica.GLC, 'S', cadena)
    if pasos is None:
        st.error('La cadena no tiene derivación en la GLC.')
        return
    arbol_derivacion = gramatica.arbol(pasos)
    prod = gramatica.producto(arbol_derivacion)
    st.success('Derivación encontrada.')
    st.write('**Producto del árbol:**', prod)
    st.write('**Coincide con la entrada:**', 'sí' if prod == cadena else 'no')
    st.subheader('Producciones y formas sentenciales')
    filas = [
        {'Forma sentencial': forma, 'Producción': gramatica.produccion_texto(produccion)}
        for forma, produccion in pasos
    ]
    st.table(filas)
    col1, col2 = st.columns(2)
    with col1:
        st.subheader('Árbol textual')
        st.code(gramatica.arbol_texto(arbol_derivacion), language='text')
    with col2:
        st.subheader('Árbol DOT')
        mostrar_dot(
            gramatica.arbol_dot(arbol_derivacion),
            gramatica.arbol_texto(arbol_derivacion),
        )


def filas_demo():
    filas = []
    for dia in integracion.DEMO['dias']:
        for bloque in dia['bloques']:
            filas.append({'día': dia['nombre'], **bloque})
    return filas


def texto_celda(valor):
    if valor is None or (isinstance(valor, float) and pd.isna(valor)):
        return ''
    return str(valor)


def dias_desde_tabla(tabla):
    dias = {}
    orden = []
    for _, fila in tabla.iterrows():
        nombre = texto_celda(fila.get('día'))
        if nombre not in dias:
            dias[nombre] = {'nombre': nombre, 'bloques': []}
            orden.append(nombre)
        dias[nombre]['bloques'].append(
            {
                'asignatura': texto_celda(fila.get('asignatura')),
                'aula': texto_celda(fila.get('aula')),
                'franja': texto_celda(fila.get('franja')),
            }
        )
    return [dias[nombre] for nombre in orden]


def pagina_integracion():
    st.title('Integración de niveles')
    periodo = st.text_input('Periodo editable', value=integracion.DEMO['periodo'])
    eventos = st.text_input('Eventos editables', value=integracion.DEMO['eventos'])
    st.subheader('Días y bloques editables')
    tabla = st.data_editor(
        pd.DataFrame(filas_demo()),
        num_rows='dynamic',
        width='stretch',
        key='editor_integracion',
    )
    dias = dias_desde_tabla(tabla)
    resultado = integracion.evaluar(periodo, eventos, dias)

    st.write('**Cadena abstracta construida:**')
    st.code(resultado['cadena'] if resultado['cadena'] else '(vacía)')

    col1, col2, col3 = st.columns(3)
    col1.metric('Léxico', 'válido' if resultado['lexico']['valido'] else 'con errores')
    col2.metric('Semántica', 'válida' if resultado['semantica']['valido'] else 'con errores')
    col3.metric(
        'GLC',
        'acepta' if resultado['glc']['acepta'] else 'rechaza',
    )
    st.write('**AFD:**', resultado['afd']['clasificacion'], '| estado final',
             resultado['afd']['estado_final'])
    st.write('**Traza AFD:**', ' → '.join(resultado['afd']['traza']))

    with st.expander('Resultado léxico', expanded=not resultado['lexico']['valido']):
        st.table(
            [
                {
                    'Campo': item['campo'],
                    'Valor': item['valor'],
                    'Válido': item['valido'],
                }
                for item in resultado['lexico']['detalle']
            ]
        )
    with st.expander('Resultado semántico', expanded=not resultado['semantica']['valido']):
        st.write('Periodo:', resultado['semantica']['periodo']['mensaje'])
        for dia in resultado['semantica']['dias']:
            st.write(
                f"- **{dia['nombre'] or '(sin nombre)'}**:",
                'válido' if dia['valido'] else '; '.join(dia['errores']),
            )
        if not resultado['semantica']['catalogos']['valido']:
            st.warning('\n'.join(resultado['semantica']['catalogos']['errores']))
    with st.expander('Resultado GLC', expanded=resultado['glc']['acepta']):
        st.write(resultado['glc']['mensaje'])
        if resultado['glc']['acepta']:
            st.write('**Producto:**', resultado['glc']['producto'])
            st.code(
                '\n'.join(
                    f'{forma}    [{produccion}]'
                    for forma, produccion in zip(
                        resultado['glc']['formas'], resultado['glc']['producciones']
                    )
                ),
                language='text',
            )
            mostrar_dot(
                resultado['glc']['arbol_dot'], resultado['glc']['arbol_texto']
            )


def pagina_pruebas():
    st.title('Pruebas automáticas de referencia')
    filas = []
    for caso in CASOS['lexico']:
        obtenido = lexico.validar(caso['tipo'], caso['valor'])
        filas.append(
            {
                'Nivel': 'Léxico',
                'Caso': f"{caso['tipo']}: {caso['valor']!r}",
                'Esperado': caso['esperado'],
                'Obtenido': obtenido,
                'Pasa': obtenido == caso['esperado'],
            }
        )
    for caso in CASOS['afd']:
        _, obtenido = automata.simular(
            automata.AFD, automata.parse_eventos(caso['entrada'])
        )
        filas.append(
            {
                'Nivel': 'AFD',
                'Caso': f"eventos: {caso['entrada']!r}",
                'Esperado': caso['esperado'],
                'Obtenido': obtenido,
                'Pasa': obtenido == caso['esperado'],
            }
        )
    for caso in CASOS['glc']:
        obtenido = (
            gramatica.derivar(gramatica.GLC, 'S', caso['entrada']) is not None
        )
        filas.append(
            {
                'Nivel': 'GLC',
                'Caso': f"cadena: {caso['entrada']!r}",
                'Esperado': caso['esperado'],
                'Obtenido': obtenido,
                'Pasa': obtenido == caso['esperado'],
            }
        )
    total = len(filas)
    pasan = sum(1 for fila in filas if fila['Pasa'])
    col1, col2 = st.columns(2)
    col1.metric('Casos evaluados', total)
    col2.metric('Casos que pasan', f'{pasan}/{total}')
    st.dataframe(filas, width='stretch')


SECCIONES = {
    'Inicio': pagina_inicio,
    'Léxico': pagina_lexico,
    'AFD': pagina_afd,
    'GLC': pagina_glc,
    'Integración': pagina_integracion,
    'Pruebas': pagina_pruebas,
}

st.sidebar.title('Fase 6 · Gestión académica')
st.sidebar.caption('UNL · Teoría de Autómatas · Grupo 6')
seleccion = st.sidebar.radio('Navegación', list(SECCIONES))
SECCIONES[seleccion]()
