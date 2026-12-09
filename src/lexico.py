"""Validador léxico mediante expresiones regulares (re.fullmatch)."""

import re

ER = {
    'asignatura': r'^[A-Z]{3}-[0-9]{3}$',
    'aula': r'^(B[0-9]-[0-9]{3}|LAB-[0-9]{2})$',
    'franja': r'^([01][0-9]|2[0-3]):[0-5][0-9]-([01][0-9]|2[0-3]):[0-5][0-9]$',
    'periodo': r'^([0-9]{4}-PER[12]|[0-9]{4}-[0-9]{4})$',
}

TIPOS = tuple(ER)

PRUEBAS_ER = {
    'asignatura': (
        ['MAT-101', 'INF-205', 'RED-302', 'PRO-401', 'BDT-502', 'SOF-601', 'AUT-703', 'SEG-804', 'AAA-000', 'ZZZ-999'],
        ['MAT#101', 'IN-205', 'REDE-302', 'PRO-41', 'BDT-5021', 'sof-601', 'AUT703', 'SEG-8A4', '123-ABC', ''],
    ),
    'aula': (
        ['B1-202', 'B2-305', 'B3-101', 'B4-404', 'B0-000', 'B9-999', 'LAB-01', 'LAB-03', 'LAB-00', 'LAB-99'],
        ['B1#202', 'B2-35', 'B3-1010', 'B44-404', 'B-202', 'A9-999', 'LAB-1', 'LAB-003', 'lab-03', ''],
    ),
    'franja': (
        ['07:30-09:30', '09:30-11:30', '11:30-13:30', '14:00-16:00', '16:00-18:00', '18:00-20:00', '00:00-01:00', '22:00-23:59', '00:00-23:59', '12:00-12:01'],
        ['25:00-09:30', '09:60-11:30', '11:30-24:00', '14:00-16:75', '16.00-18.00', '18:00/20:00', '0:00-1:00', '022:00-23:59', '00:AA-23:59', ''],
    ),
    'periodo': (
        ['2026-PER1', '2026-PER2', '2027-PER1', '2027-PER2', '2025-2026', '2026-2027', '2027-2028', '2028-2029', '0000-PER1', '9999-PER2'],
        ['2026-PER3', '2026-PER0', '2027-per1', '2027PER2', '2025/2026', '26-27', '20277-2028', '2028-20A9', '2026-PER01', ''],
    ),
}


def validar(tipo, valor):
    """Valida ``valor`` contra la ER de ``tipo`` sin recortar ni transformar.

    Devuelve ``True``/``False``. Un tipo desconocido produce un error controlado.
    """
    if tipo not in ER:
        raise ValueError(f"Tipo léxico desconocido: {tipo!r}")
    if not isinstance(valor, str):
        return False
    return re.fullmatch(ER[tipo], valor) is not None


def casos_referencia():
    """Genera los 80 casos originales con su resultado esperado independiente."""
    casos = []
    for tipo, (validos, invalidos) in PRUEBAS_ER.items():
        casos.extend({'tipo': tipo, 'valor': v, 'esperado': True} for v in validos)
        casos.extend({'tipo': tipo, 'valor': v, 'esperado': False} for v in invalidos)
    return casos
