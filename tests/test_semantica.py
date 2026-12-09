"""Pruebas de las validaciones semánticas."""

import unittest

from src import semantica


class TestSemantica(unittest.TestCase):
    def test_franja_cronologia(self):
        self.assertTrue(semantica.franja_valida('07:30-09:30')[0])
        self.assertFalse(semantica.franja_valida('09:30-07:30')[0])
        self.assertFalse(semantica.franja_valida('07:30-07:30')[0])
        self.assertFalse(semantica.franja_valida('malformada')[0])

    def test_contiguedad_permitida(self):
        self.assertFalse(semantica.solapan('07:30-09:30', '09:30-11:30'))
        self.assertFalse(semantica.solapan('09:30-11:30', '07:30-09:30'))

    def test_solapamiento(self):
        self.assertTrue(semantica.solapan('07:30-09:30', '09:00-10:00'))
        self.assertTrue(semantica.solapan('09:00-10:00', '07:30-09:30'))
        self.assertFalse(semantica.solapan('07:30-09:30', '10:00-11:00'))

    def test_dia_valido_y_solapado(self):
        valido, errores = semantica.dia_valido(
            [
                {'franja': '07:30-09:30'},
                {'franja': '09:30-11:30'},
            ]
        )
        self.assertTrue(valido)
        self.assertEqual(errores, [])
        valido, errores = semantica.dia_valido(
            [
                {'franja': '07:30-09:30'},
                {'franja': '09:00-10:00'},
            ]
        )
        self.assertFalse(valido)
        self.assertTrue(any('Solapamiento' in e for e in errores))

    def test_dia_con_hora_invertida(self):
        valido, errores = semantica.dia_valido([{'franja': '11:00-09:00'}])
        self.assertFalse(valido)
        self.assertTrue(errores)

    def test_periodo_anio_nulo(self):
        self.assertTrue(semantica.periodo_valido('2026-PER1')[0])
        self.assertTrue(semantica.periodo_valido('9999-PER2')[0])
        self.assertFalse(semantica.periodo_valido('0000-PER1')[0])
        self.assertFalse(semantica.periodo_valido('0000-2026')[0])

    def test_periodo_rango_de_anios(self):
        self.assertTrue(semantica.periodo_valido('2025-2026')[0])
        self.assertFalse(semantica.periodo_valido('2026-2025')[0])
        self.assertFalse(semantica.periodo_valido('2026-2026')[0])

    def test_catalogos(self):
        ok, errores = semantica.validar_catalogos(
            [{'asignatura': 'MAT-101', 'aula': 'B1-202'}]
        )
        self.assertTrue(ok)
        self.assertEqual(errores, [])
        ok, errores = semantica.validar_catalogos(
            [{'asignatura': 'MAT-999', 'aula': 'Z9-999'}]
        )
        self.assertFalse(ok)
        self.assertEqual(len(errores), 2)


if __name__ == '__main__':
    unittest.main()
