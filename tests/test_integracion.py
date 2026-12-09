"""Pruebas de integración de los tres niveles."""

import copy
import unittest

from src import integracion
from tests.comun import cargar_casos


def copia_demo():
    return copy.deepcopy(integracion.DEMO)


class TestIntegracion(unittest.TestCase):
    def test_demo_cadena_y_niveles(self):
        resultado = integracion.demo()
        self.assertEqual(resultado['cadena'], 'dbcrh,bcrh;dbcrh;')
        self.assertTrue(resultado['lexico']['valido'])
        self.assertTrue(resultado['semantica']['valido'])
        self.assertEqual(resultado['afd']['clasificacion'], 'aceptada')
        self.assertEqual(resultado['afd']['estado_final'], 'q2')
        self.assertTrue(resultado['glc']['acepta'])
        self.assertEqual(resultado['glc']['producto'], 'dbcrh,bcrh;dbcrh;')

    def test_codigo_invalido_no_se_convierte(self):
        demo = copia_demo()
        demo['dias'][0]['bloques'][0]['asignatura'] = 'MAT#101'
        resultado = integracion.evaluar(
            demo['periodo'], demo['eventos'], demo['dias']
        )
        self.assertFalse(resultado['lexico']['valido'])
        self.assertEqual(resultado['cadena'], 'dbcrh;dbcrh;')
        self.assertEqual(resultado['cadena'].count('bcrh'), 2)

    def test_bloque_incompleto_no_se_convierte(self):
        bloque = {'asignatura': 'MAT-101', 'aula': 'B1-202', 'franja': ''}
        self.assertFalse(integracion.bloque_completo(bloque))
        cadena = integracion.construir_cadena(
            [{'nombre': 'lunes', 'bloques': [bloque]}]
        )
        self.assertEqual(cadena, 'd;')
        self.assertNotIn('bcrh', cadena)

    def test_hora_invertida_y_solapamiento(self):
        demo = copia_demo()
        demo['dias'][0]['bloques'][1]['franja'] = '08:00-10:00'
        resultado = integracion.evaluar(
            demo['periodo'], demo['eventos'], demo['dias']
        )
        self.assertFalse(resultado['semantica']['valido'])
        self.assertFalse(resultado['semantica']['dias'][0]['valido'])

        demo = copia_demo()
        demo['dias'][0]['bloques'][0]['franja'] = '11:00-09:00'
        resultado = integracion.evaluar(
            demo['periodo'], demo['eventos'], demo['dias']
        )
        self.assertFalse(resultado['semantica']['valido'])

    def test_contiguedad_valida(self):
        demo = copia_demo()
        demo['dias'][0]['bloques'][1]['franja'] = '09:30-11:30'
        resultado = integracion.evaluar(
            demo['periodo'], demo['eventos'], demo['dias']
        )
        self.assertTrue(resultado['semantica']['dias'][0]['valido'])

    def test_periodo_incoherente(self):
        resultado = integracion.evaluar('0000-PER1', 'sal', copia_demo()['dias'])
        self.assertTrue(resultado['lexico']['valido'])
        self.assertFalse(resultado['semantica']['valido'])
        self.assertFalse(resultado['semantica']['periodo']['valido'])

    def test_matricula_incompleta_e_ilegal(self):
        demo = copia_demo()
        incompleta = integracion.evaluar(demo['periodo'], 'sa', demo['dias'])
        self.assertEqual(incompleta['afd']['clasificacion'], 'incompleta')
        ilegal = integracion.evaluar(demo['periodo'], 'sl', demo['dias'])
        self.assertEqual(ilegal['afd']['clasificacion'], 'rechazada')
        self.assertFalse(ilegal['afd']['acepta'])

    def test_catalogo_ficticio(self):
        demo = copia_demo()
        demo['dias'][0]['bloques'][0]['asignatura'] = 'MAT-999'
        resultado = integracion.evaluar(
            demo['periodo'], demo['eventos'], demo['dias']
        )
        self.assertTrue(resultado['lexico']['valido'])
        self.assertFalse(resultado['semantica']['catalogos']['valido'])

    def test_datos_de_casos_cargables(self):
        casos = cargar_casos()
        self.assertEqual(len(casos['lexico']), 80)
        self.assertEqual(len(casos['afd']), 12)
        self.assertEqual(len(casos['glc']), 10)


if __name__ == '__main__':
    unittest.main()
