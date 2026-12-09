"""Utilidades compartidas por las pruebas."""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RUTA_CASOS = RAIZ / 'data' / 'casos_prueba.json'


def cargar_casos():
    with RUTA_CASOS.open(encoding='utf-8') as archivo:
        return json.load(archivo)
