"""Pruebas del validador léxico."""

import unittest

from src import lexico
from tests.comun import cargar_casos


class TestLexico(unittest.TestCase):
    def setUp(self):
        self.casos = cargar_casos()['lexico']

    def test_casos_referencia(self):
        self.assertEqual(len(self.casos), 80)
        for caso in self.casos:
            with self.subTest(tipo=caso['tipo'], valor=caso['valor']):
                self.assertEqual(
                    lexico.validar(caso['tipo'], caso['valor']),
                    caso['esperado'],
                )

    def test_conteo_aceptados_rechazados(self):
        aceptados = sum(1 for caso in self.casos if caso['esperado'])
        self.assertEqual(aceptados, 40)
        self.assertEqual(len(self.casos) - aceptados, 40)

    def test_tipo_desconocido_error_controlado(self):
        with self.assertRaises(ValueError):
            lexico.validar('desconocido', 'MAT-101')

    def test_sin_recortar_ni_transformar(self):
        self.assertFalse(lexico.validar('asignatura', ' MAT-101'))
        self.assertFalse(lexico.validar('asignatura', 'MAT-101 '))
        self.assertFalse(lexico.validar('asignatura', 'mat-101'))
        self.assertFalse(lexico.validar('aula', ' lab-03'))

    def test_cadena_vacia(self):
        for tipo in lexico.TIPOS:
            with self.subTest(tipo=tipo):
                self.assertFalse(lexico.validar(tipo, ''))

    def test_casos_generados_coinciden(self):
        generados = lexico.casos_referencia()
        self.assertEqual(len(generados), 80)
        self.assertEqual(generados, self.casos)


if __name__ == '__main__':
    unittest.main()
