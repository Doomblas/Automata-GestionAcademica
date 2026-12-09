"""CLI interactiva de demostración de la Fase 6."""

import sys

from src import automata, gramatica, integracion, lexico

try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except (AttributeError, ValueError):
    pass


def _pausa():
    try:
        input('\nPresione Enter para continuar...')
    except EOFError:
        pass


def _linea(titulo):
    print('\n' + '=' * 60)
    print(titulo)
    print('=' * 60)


def demo_lexico():
    _linea('NIVEL LÉXICO')
    for tipo in lexico.TIPOS:
        validos, invalidos = lexico.PRUEBAS_ER[tipo]
        print(f'\n[{tipo}] patrón: {lexico.ER[tipo]}')
        print('  Válidas:  ', ', '.join(v for v in validos[:3]))
        print('  Inválidas:', ', '.join(v if v else '(vacía)' for v in invalidos[:3]))
    tipo = input('\nTipo a validar (Enter para volver): ').strip()
    if not tipo:
        return
    valor = input('Valor a validar: ')
    try:
        valido = lexico.validar(tipo, valor)
    except ValueError as exc:
        print(f'Error controlado: {exc}')
        return
    print(f'Resultado: {"válido" if valido else "inválido"} para {tipo}.')


def demo_afd():
    _linea('NIVEL AUTÓMATA (AFD)')
    print('Eventos: s solicitar, a aprobar, l legalizar, x anular, r rechazar.')
    aceptadas = [c for c in automata.CASOS_AFD if c[1]][:3]
    rechazadas = [c for c in automata.CASOS_AFD if not c[1]][:3]
    print('\nAceptadas de ejemplo:')
    for entrada, _, final in aceptadas:
        print(f'  {entrada!r} -> {final}')
    print('Rechazadas de ejemplo:')
    for entrada, _, final in rechazadas:
        print(f'  {entrada!r} -> {final}')
    texto = input('\nEventos propios, símbolos o nombres (Enter para volver): ')
    if not texto:
        return
    eventos = automata.parse_eventos(texto)
    detalle = automata.evaluar(automata.AFD, eventos)
    print('Traza:', ' -> '.join(detalle['traza']))
    print('Estado final:', detalle['estado_final'])
    print('Clasificación:', detalle['clasificacion'])
    print('Detalle:', detalle['detalle'])


def demo_glc():
    _linea('NIVEL GRAMÁTICA (GLC)')
    print('GLC: S -> D | DS ; D -> dL; ; L -> B | B,L ; B -> bcrh')
    aceptadas = [c[0] for c in gramatica.CASOS_GLC if c[1]][:3]
    rechazadas = [c[0] for c in gramatica.CASOS_GLC if not c[1]][:3]
    print('\nAceptadas de ejemplo:', ', '.join(repr(c) for c in aceptadas))
    print('Rechazadas de ejemplo:', ', '.join(repr(c) for c in rechazadas))
    cadena = input('\nCadena propia (Enter para volver): ')
    if cadena == '':
        return
    pasos = gramatica.derivar(gramatica.GLC, 'S', cadena)
    if pasos is None:
        print('Resultado: la cadena NO tiene derivación en la GLC.')
        return
    arbol_derivacion = gramatica.arbol(pasos)
    print('Resultado: derivación encontrada.')
    for forma, produccion in pasos:
        print(f'  {forma:<30} {gramatica.produccion_texto(produccion)}')
    print('Producto del árbol:', gramatica.producto(arbol_derivacion))
    print('\nÁrbol textual:')
    print(gramatica.arbol_texto(arbol_derivacion))


def demo_integracion():
    _linea('INTEGRACIÓN DE NIVELES')
    resultado = integracion.demo()
    print('Periodo:', resultado['periodo'])
    print('Eventos:', ''.join(resultado['eventos']) or '(vacío)')
    print('Cadena abstracta:', resultado['cadena'])
    print('Léxico:', 'válido' if resultado['lexico']['valido'] else 'con errores')
    print(
        'Semántica:',
        'válida' if resultado['semantica']['valido'] else 'con errores',
    )
    print(
        'AFD:', resultado['afd']['clasificacion'],
        '| estado final:', resultado['afd']['estado_final'],
    )
    print('GLC:', 'acepta' if resultado['glc']['acepta'] else 'rechaza')
    print('Producto GLC:', resultado['glc']['producto'])


def menu():
    opciones = {
        '1': ('Léxico', demo_lexico),
        '2': ('AFD', demo_afd),
        '3': ('GLC', demo_glc),
        '4': ('Integración demo', demo_integracion),
    }
    while True:
        _linea('FASE 6 · GESTIÓN ACADÉMICA')
        for clave, (nombre, _) in opciones.items():
            print(f'  {clave}) {nombre}')
        print('  0) Salir')
        try:
            eleccion = input('Seleccione una opción: ').strip()
        except EOFError:
            print()
            return
        if eleccion == '0':
            print('Fin de la demostración.')
            return
        accion = opciones.get(eleccion)
        if accion is None:
            print('Opción no reconocida.')
            continue
        accion[1]()
        _pausa()


if __name__ == '__main__':
    menu()
