"""Integración de los tres niveles: léxico, autómata y gramática.

La semántica complementa (no sustituye) a los modelos. La cadena abstracta se
construye solo con bloques completos y nunca convierte un bloque incompleto en
``bcrh``.
"""

from . import automata, gramatica, lexico, semantica

DEMO = {
    'periodo': '2026-PER1',
    'eventos': 'sal',
    'dias': [
        {
            'nombre': 'lunes',
            'bloques': [
                {'asignatura': 'MAT-101', 'aula': 'B1-202', 'franja': '07:30-09:30'},
                {'asignatura': 'INF-205', 'aula': 'LAB-03', 'franja': '09:30-11:30'},
            ],
        },
        {
            'nombre': 'martes',
            'bloques': [
                {'asignatura': 'RED-302', 'aula': 'B2-305', 'franja': '14:00-16:00'},
            ],
        },
    ],
}

CAMPOS_BLOQUE = ('asignatura', 'aula', 'franja')


def bloque_completo(bloque):
    """Un bloque es completo si sus tres campos existen y pasan su ER."""
    for campo in CAMPOS_BLOQUE:
        valor = bloque.get(campo, '')
        if not valor:
            return False
        if not lexico.validar(campo, valor):
            return False
    return True


def construir_cadena(dias):
    """Cadena abstracta de días/bloques completos en el orden recibido."""
    partes = []
    for dia in dias:
        bloques = [b for b in dia.get('bloques', []) if bloque_completo(b)]
        cuerpo = ','.join('bcrh' for _ in bloques)
        partes.append('d' + cuerpo + ';')
    return ''.join(partes)


def _evaluar_lexico(periodo, dias):
    detalle = []
    periodo_ok = lexico.validar('periodo', periodo)
    detalle.append({'campo': 'periodo', 'valor': periodo, 'valido': periodo_ok})
    for dia in dias:
        for numero, bloque in enumerate(dia.get('bloques', []), start=1):
            for campo in CAMPOS_BLOQUE:
                valor = bloque.get(campo, '')
                valido = bool(valor) and lexico.validar(campo, valor)
                detalle.append(
                    {
                        'campo': f'{dia.get("nombre", "?")} bloque {numero} {campo}',
                        'valor': valor,
                        'valido': valido,
                    }
                )
    return {'valido': all(item['valido'] for item in detalle), 'detalle': detalle}


def _evaluar_semantica(periodo, dias):
    periodo_ok, periodo_msg = semantica.periodo_valido(periodo)
    dias_detalle = []
    todos_los_bloques = []
    for dia in dias:
        nombre = dia.get('nombre', '')
        bloques = dia.get('bloques', [])
        todos_los_bloques.extend(bloques)
        ok_franjas, errores = semantica.dia_valido(bloques)
        errores = list(errores)
        if not nombre:
            ok_franjas = False
            errores.append('El día no tiene nombre')
        dias_detalle.append(
            {'nombre': nombre, 'valido': ok_franjas, 'errores': errores}
        )
    catalogo_ok, catalogo_errores = semantica.validar_catalogos(todos_los_bloques)
    valido = periodo_ok and catalogo_ok and all(d['valido'] for d in dias_detalle)
    return {
        'valido': valido,
        'periodo': {'valido': periodo_ok, 'mensaje': periodo_msg},
        'dias': dias_detalle,
        'catalogos': {'valido': catalogo_ok, 'errores': catalogo_errores},
    }


def _resumen_glc(cadena):
    pasos = gramatica.derivar(gramatica.GLC, 'S', cadena)
    if pasos is None:
        return {
            'acepta': False,
            'formas': [],
            'producciones': [],
            'arbol': None,
            'arbol_texto': None,
            'arbol_dot': None,
            'producto': None,
            'mensaje': 'La cadena no tiene derivación en la GLC.',
        }
    arbol_derivacion = gramatica.arbol(pasos)
    prod = gramatica.producto(arbol_derivacion)
    return {
        'acepta': True,
        'formas': [forma for forma, _ in pasos],
        'producciones': [gramatica.produccion_texto(p) for _, p in pasos],
        'arbol': arbol_derivacion,
        'arbol_texto': gramatica.arbol_texto(arbol_derivacion),
        'arbol_dot': gramatica.arbol_dot(arbol_derivacion),
        'producto': prod,
        'mensaje': 'Cadena derivada correctamente por la GLC.',
    }


def evaluar(periodo, eventos, dias):
    """Ejecuta los tres niveles y la semántica sobre los datos integrados."""
    eventos_lista = automata.parse_eventos(eventos)
    cadena = construir_cadena(dias)
    lexico_resultado = _evaluar_lexico(periodo, dias)
    semantica_resultado = _evaluar_semantica(periodo, dias)
    afd_resultado = automata.evaluar(automata.AFD, eventos_lista)
    glc_resultado = _resumen_glc(cadena)
    return {
        'periodo': periodo,
        'eventos': eventos_lista,
        'cadena': cadena,
        'lexico': lexico_resultado,
        'semantica': semantica_resultado,
        'afd': afd_resultado,
        'glc': glc_resultado,
    }


def demo():
    return evaluar(DEMO['periodo'], DEMO['eventos'], DEMO['dias'])
