"""Validaciones semánticas separadas de las expresiones regulares.

Las funciones devuelven ``(valido, mensaje)`` o listas de errores para que la
UI y la CLI distingan el nivel léxico del semántico.
"""

import re

ASIGNATURAS = {'MAT-101', 'INF-205', 'RED-302'}
AULAS = {'B1-202', 'LAB-03', 'B2-305'}

_RE_PERIODO_ANUAL = re.compile(r'^([0-9]{4})-([0-9]{4})$')
_RE_PERIODO_PAR = re.compile(r'^([0-9]{4})-PER[12]$')


def minutos(franja):
    """Convierte ``HH:MM-HH:MM`` en ``(minuto_inicio, minuto_fin)``."""
    inicio, fin = franja.split('-')
    h1, m1 = (int(parte) for parte in inicio.split(':'))
    h2, m2 = (int(parte) for parte in fin.split(':'))
    return h1 * 60 + m1, h2 * 60 + m2


def franja_valida(franja):
    try:
        inicio, fin = minutos(franja)
    except (ValueError, AttributeError):
        return False, f'Franja con formato inválido: {franja!r}'
    if inicio >= fin:
        return False, f'La hora de inicio debe ser anterior a la de fin: {franja}'
    return True, 'Franja cronológica válida'


def periodo_valido(periodo):
    """Valida semántica del periodo (años no nulos y orden correcto)."""
    coincide = _RE_PERIODO_PAR.fullmatch(periodo)
    if coincide:
        anio = int(coincide.group(1))
        if anio == 0:
            return False, 'El año del periodo no puede ser nulo'
        return True, 'Periodo semánticamente válido'
    coincide = _RE_PERIODO_ANUAL.fullmatch(periodo)
    if coincide:
        inicial, final = int(coincide.group(1)), int(coincide.group(2))
        if inicial == 0 or final == 0:
            return False, 'Los años del periodo no pueden ser nulos'
        if inicial >= final:
            return False, 'El año inicial debe ser menor que el año final'
        return True, 'Periodo semánticamente válido'
    return False, f'Periodo con formato inválido: {periodo!r}'


def solapan(franja_a, franja_b):
    """Dos franjas se solapan si comparten algún minuto (contiguas no solapan)."""
    a1, b1 = minutos(franja_a)
    a2, b2 = minutos(franja_b)
    return a1 < b2 and a2 < b1


def dia_valido(bloques):
    """Valida franjas de un día y ausencia de solapamientos."""
    errores = []
    franjas = []
    for bloque in bloques:
        franja = bloque.get('franja', '')
        ok, mensaje = franja_valida(franja)
        if ok:
            franjas.append(franja)
        else:
            errores.append(mensaje)
    for i in range(len(franjas)):
        for j in range(i + 1, len(franjas)):
            if solapan(franjas[i], franjas[j]):
                errores.append(
                    f'Solapamiento de franjas en el mismo día: {franjas[i]} y {franjas[j]}'
                )
    return (not errores), errores


def validar_catalogos(bloques):
    """Comprueba pertenencia al catálogo ficticio explícito."""
    errores = []
    for bloque in bloques:
        asignatura = bloque.get('asignatura', '')
        aula = bloque.get('aula', '')
        if asignatura and asignatura not in ASIGNATURAS:
            errores.append(f'Asignatura fuera del catálogo: {asignatura}')
        if aula and aula not in AULAS:
            errores.append(f'Aula fuera del catálogo: {aula}')
    return (not errores), errores
