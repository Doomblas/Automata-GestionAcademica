"""Simulador del AFD de estados de matrícula.

Fuente única de verdad para estados, alfabeto, tabla de transición, simulador
y generación del diagrama DOT.
"""

import re

ESTADOS = ('qi', 'q0', 'q1', 'q2', 'q3', 'qe')
ALFABETO = ('s', 'a', 'l', 'x', 'r')
INICIAL = 'qi'
FINALES = {'q2', 'q3'}

TRANSICIONES = {
    'qi': {'s': 'q0', 'a': 'qe', 'l': 'qe', 'x': 'qe', 'r': 'qe'},
    'q0': {'s': 'qe', 'a': 'q1', 'l': 'qe', 'x': 'qe', 'r': 'q3'},
    'q1': {'s': 'qe', 'a': 'qe', 'l': 'q2', 'x': 'q3', 'r': 'qe'},
    'q2': {'s': 'qe', 'a': 'qe', 'l': 'qe', 'x': 'q3', 'r': 'qe'},
    'q3': {'s': 'qe', 'a': 'qe', 'l': 'qe', 'x': 'qe', 'r': 'qe'},
    'qe': {'s': 'qe', 'a': 'qe', 'l': 'qe', 'x': 'qe', 'r': 'qe'},
}

EVENTOS = {
    'solicitar': 's',
    'aprobar': 'a',
    'legalizar': 'l',
    'anular': 'x',
    'rechazar': 'r',
}

NOMBRES_ESTADO = {
    'qi': 'qi (inicial)',
    'q0': 'q0 (solicitada)',
    'q1': 'q1 (aprobada)',
    'q2': 'q2 (legalizada)',
    'q3': 'q3 (anulada/cierre)',
    'qe': 'qe (error)',
}

AFD = {
    'estados': list(ESTADOS),
    'alfabeto': list(ALFABETO),
    'inicial': INICIAL,
    'finales': set(FINALES),
    'transiciones': TRANSICIONES,
    'eventos': EVENTOS,
    'nombres': NOMBRES_ESTADO,
}

CASOS_AFD = [
    ('sal', True, 'q2'),
    ('sax', True, 'q3'),
    ('salx', True, 'q3'),
    ('sr', True, 'q3'),
    ('sl', False, 'qe'),
    ('a1', False, 'qe'),
    ('saxa', False, 'qe'),
    ('sall', False, 'qe'),
    ('ssal', False, 'qe'),
    ('sx', False, 'qe'),
    ('sa', False, 'q1'),
    ('', False, 'qi'),
]


def parse_eventos(entrada):
    """Convierte texto libre (símbolos o nombres de evento) en lista de símbolos."""
    if isinstance(entrada, (list, tuple)):
        return list(entrada)
    texto = '' if entrada is None else str(entrada).strip()
    if not texto:
        return []
    tokens = [t for t in re.split(r'[\s,;]+', texto) if t]
    salida = []
    for token in tokens:
        if token in EVENTOS:
            salida.append(EVENTOS[token])
        elif token in ALFABETO:
            salida.append(token)
        elif all(c in ALFABETO for c in token):
            salida.extend(token)
        else:
            salida.append(token)
    return salida


def simular(afd, eventos):
    """Recorre ``eventos`` desde el estado inicial.

    Devuelve ``(traza, acepta)``. Un símbolo ajeno al alfabeto se rechaza
    explícitamente llevando el autómata a ``qe`` sin ampliar el alfabeto.
    """
    estado = afd['inicial']
    traza = [estado]
    for simbolo in eventos:
        if simbolo not in afd['alfabeto']:
            estado = 'qe'
            traza.append(estado)
            return traza, False
        estado = afd['transiciones'].get(estado, {}).get(simbolo, 'qe')
        traza.append(estado)
    return traza, estado in afd['finales']


def evaluar(afd, eventos):
    """Detalle completo del recorrido: traza, aceptación, estado final y error."""
    estado = afd['inicial']
    traza = [estado]
    simbolo_invalido = None
    for simbolo in eventos:
        if simbolo not in afd['alfabeto']:
            simbolo_invalido = simbolo
            estado = 'qe'
            traza.append(estado)
            break
        estado = afd['transiciones'].get(estado, {}).get(simbolo, 'qe')
        traza.append(estado)

    acepta = estado in afd['finales'] and simbolo_invalido is None
    if simbolo_invalido is not None or estado == 'qe':
        clasificacion = 'rechazada'
        detalle = 'El autómata alcanzó el estado de error qe.'
        if simbolo_invalido is not None:
            detalle = f"Símbolo fuera del alfabeto: {simbolo_invalido!r}."
    elif acepta:
        clasificacion = 'aceptada'
        if estado == 'q2':
            detalle = 'Matrícula legalizada.'
        else:
            detalle = 'Cierre válido (anulación o cierre por rechazo), no legalización.'
    else:
        clasificacion = 'incompleta'
        detalle = 'La secuencia de eventos es válida pero no alcanza un estado final.'

    return {
        'traza': traza,
        'acepta': acepta,
        'estado_final': estado,
        'simbolo_invalido': simbolo_invalido,
        'clasificacion': clasificacion,
        'detalle': detalle,
    }


def etiqueta_estado(estado):
    return NOMBRES_ESTADO.get(estado, estado)


def generar_dot(afd=None):
    """Genera el diagrama DOT del AFD usando la tabla como única fuente."""
    afd = afd or AFD
    estados = afd['estados']
    lineas = ['digraph AFD {', '  rankdir=LR;', '  node [fontname="Helvetica", shape=circle];']
    lineas.append('  __inicio [shape=point, label=""];')
    lineas.append(f'  __inicio -> {afd["inicial"]};')
    for estado in estados:
        forma = 'doublecircle' if estado in afd['finales'] else 'circle'
        etiqueta = etiqueta_estado(estado)
        lineas.append(f'  {estado} [shape={forma}, label="{etiqueta}"];')
    agrupadas = {}
    for origen in estados:
        for simbolo in afd['alfabeto']:
            destino = afd['transiciones'][origen][simbolo]
            agrupadas.setdefault((origen, destino), []).append(simbolo)
    for (origen, destino), simbolos in sorted(agrupadas.items()):
        etiqueta = ', '.join(simbolos)
        lineas.append(f'  {origen} -> {destino} [label="{etiqueta}"];')
    lineas.append('}')
    return '\n'.join(lineas)


def tabla_transiciones(afd=None):
    """Devuelve la tabla como lista de diccionarios (incluye nombres de eventos)."""
    afd = afd or AFD
    filas = []
    for estado in afd['estados']:
        fila = {'Estado': estado}
        for simbolo in afd['alfabeto']:
            fila[simbolo] = afd['transiciones'][estado][simbolo]
        filas.append(fila)
    return filas


def casos_referencia():
    """12 casos originales con resultado esperado independiente."""
    return [{'entrada': e, 'esperado': a, 'estado_final': f} for e, a, f in CASOS_AFD]
