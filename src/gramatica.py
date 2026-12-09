"""Motor de derivación para la gramática libre de contexto del horario."""

from collections import deque

GLC = {'S': ['D', 'DS'], 'D': ['dL;'], 'L': ['B', 'B,L'], 'B': ['bcrh']}

VARIABLES = set(GLC)
TERMINALES = frozenset('dbcrh;,')

NOMBRES_SIMBOLO = {
    'S': 'horario',
    'D': 'día',
    'L': 'lista de bloques',
    'B': 'bloque',
    'd': 'inicio de día',
    'b': 'inicio de bloque',
    'c': 'asignatura',
    'r': 'aula',
    'h': 'franja',
    ';': 'cierre de día',
    ',': 'separador de bloques',
}

CASOS_GLC = [
    ('dbcrh;', True),
    ('dbcrh,bcrh;', True),
    ('dbcrh;dbcrh;', True),
    ('dbcrh,bcrh;dbcrh;', True),
    ('d;', False),
    ('dbcr;', False),
    ('dbcrh', False),
    ('dbcrh,;', False),
    ('bcrh;', False),
    ('dbrch;', False),
]


def derivar(G, inicial, w):
    """BFS de derivación por la izquierda con poda de prefijo y longitud.

    Devuelve una lista de ``(forma_sentencial, produccion)`` desde
    ``(inicial, None)`` hasta ``w``, o ``None``.
    """
    terminales = set('dbcrh;,')
    if any(c not in terminales for c in w):
        return None
    previo, cola = {inicial: None}, deque([inicial])
    while cola:
        forma = cola.popleft()
        if forma == w:
            pasos = []
            while previo[forma] is not None:
                anterior, prod = previo[forma]
                pasos.append((forma, prod))
                forma = anterior
            return [(inicial, None)] + pasos[::-1]
        pos = next((i for i, c in enumerate(forma) if c in G), None)
        if pos is None or not w.startswith(forma[:pos]):
            continue
        for cuerpo in G[forma[pos]]:
            nueva = forma[:pos] + cuerpo + forma[pos + 1:]
            n = sum(c not in G for c in nueva)
            if n <= len(w) and len(nueva) <= 2 * len(w) + 2 and nueva not in previo:
                previo[nueva] = (forma, (forma[pos], cuerpo))
                cola.append(nueva)
    return None


def arbol(pasos):
    """Construye el árbol de derivación real a partir de los pasos BFS."""
    if not pasos or pasos[0][1] is not None:
        raise ValueError('La lista de pasos debe iniciar con (inicial, None).')
    raiz = {'s': 'S', 'h': []}
    pendientes = [(raiz, 'S')]
    for forma, produccion in pasos[1:]:
        if produccion is None:
            continue
        izquierda, cuerpo = produccion
        if not pendientes:
            raise ValueError('Hay producciones sin variable pendiente que expandir.')
        nodo, variable = pendientes.pop(0)
        if variable != izquierda:
            raise ValueError(
                f'Producción {izquierda} -> {cuerpo} no coincide con la variable '
                f'pendiente {variable} en la forma {forma}.'
            )
        nuevos = []
        if cuerpo == '':
            nodo['h'].append({'s': 'ε', 'h': []})
            continue
        for simbolo in cuerpo:
            hijo = {'s': simbolo, 'h': []}
            nodo['h'].append(hijo)
            if simbolo in VARIABLES:
                nuevos.append((hijo, simbolo))
        pendientes = nuevos + pendientes
    if pendientes:
        raise ValueError('Quedaron variables sin expandir en el árbol.')
    return raiz


def hojas(nodo):
    """Hojas terminales de izquierda a derecha; ε se omite."""
    if not nodo['h']:
        return [] if nodo['s'] == 'ε' else [nodo['s']]
    salida = []
    for hijo in nodo['h']:
        salida.extend(hojas(hijo))
    return salida


def producto(arbol_derivacion):
    return ''.join(hojas(arbol_derivacion))


def arbol_texto(arbol_derivacion, prefijo='', es_ultimo=True, es_raiz=True):
    """Representación textual indentada del árbol."""
    if es_raiz:
        lineas = [arbol_derivacion['s']]
        nuevo_prefijo = ''
    else:
        conector = '└─ ' if es_ultimo else '├─ '
        lineas = [f'{prefijo}{conector}{arbol_derivacion["s"]}']
        nuevo_prefijo = prefijo + ('   ' if es_ultimo else '│  ')
    hijos = arbol_derivacion['h']
    for i, hijo in enumerate(hijos):
        lineas.extend(
            arbol_texto(hijo, nuevo_prefijo, i == len(hijos) - 1, es_raiz=False).splitlines()
        )
    return '\n'.join(lineas)


def arbol_dot(arbol_derivacion):
    """Genera DOT del árbol real (terminales en caja, variables en círculo)."""
    lineas = ['digraph Arbol {', '  node [fontname="Helvetica"];']
    contador = [0]

    def visitar(nodo, padre=None):
        actual = contador[0]
        contador[0] += 1
        simbolo = nodo['s']
        if not nodo['h']:
            forma = 'box'
        else:
            forma = 'circle'
        lineas.append(f'  n{actual} [shape={forma}, label="{simbolo}"];')
        if padre is not None:
            lineas.append(f'  n{padre} -> n{actual};')
        for hijo in nodo['h']:
            visitar(hijo, actual)

    visitar(arbol_derivacion)
    lineas.append('}')
    return '\n'.join(lineas)


def produccion_texto(produccion):
    if produccion is None:
        return 'inicio'
    izquierda, cuerpo = produccion
    return f'{izquierda} -> {cuerpo if cuerpo else "ε"}'


def derivar_texto(w, G=GLC, inicial='S'):
    pasos = derivar(G, inicial, w)
    if pasos is None:
        return None
    return [forma for forma, _ in pasos]


def resumen_derivacion(pasos):
    """Formas sentenciales y producciones aplicadas, para UI/CLI."""
    if pasos is None:
        return {'formas': [], 'producciones': [], 'arbol': None, 'producto': None}
    arbol_derivacion = arbol(pasos)
    return {
        'formas': [forma for forma, _ in pasos],
        'producciones': [produccion_texto(p) for _, p in pasos],
        'arbol': arbol_derivacion,
        'producto': producto(arbol_derivacion),
    }


def casos_referencia():
    """10 casos originales con resultado esperado independiente."""
    return [{'entrada': w, 'esperado': a} for w, a in CASOS_GLC]
