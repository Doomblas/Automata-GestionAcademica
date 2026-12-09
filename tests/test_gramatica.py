"""Pruebas del motor de derivación GLC."""

import unittest

from src import gramatica
from tests.comun import cargar_casos


class TestGramatica(unittest.TestCase):
    def setUp(self):
        self.casos = cargar_casos()['glc']

    def test_casos_referencia(self):
        self.assertEqual(len(self.casos), 10)
        for caso in self.casos:
            with self.subTest(entrada=caso['entrada']):
                pasos = gramatica.derivar(gramatica.GLC, 'S', caso['entrada'])
                self.assertEqual(pasos is not None, caso['esperado'])

    def test_derivacion_exacta_primer_ejemplo(self):
        pasos = gramatica.derivar(gramatica.GLC, 'S', 'dbcrh;')
        formas = [forma for forma, _ in pasos]
        self.assertEqual(
            formas,
            ['S', 'D', 'dL;', 'dB;', 'dbcrh;'],
        )
        producciones = [p for _, p in pasos]
        self.assertEqual(
            producciones,
            [None, ('S', 'D'), ('D', 'dL;'), ('L', 'B'), ('B', 'bcrh')],
        )

    def test_derivacion_exacta_segundo_ejemplo(self):
        objetivo = 'dbcrh,bcrh;dbcrh;'
        pasos = gramatica.derivar(gramatica.GLC, 'S', objetivo)
        formas = [forma for forma, _ in pasos]
        self.assertEqual(
            formas,
            [
                'S',
                'DS',
                'dL;S',
                'dB,L;S',
                'dbcrh,L;S',
                'dbcrh,B;S',
                'dbcrh,bcrh;S',
                'dbcrh,bcrh;D',
                'dbcrh,bcrh;dL;',
                'dbcrh,bcrh;dB;',
                'dbcrh,bcrh;dbcrh;',
            ],
        )

    def test_vacio_simbolos_desconocidos_y_variables(self):
        self.assertIsNone(gramatica.derivar(gramatica.GLC, 'S', ''))
        self.assertIsNone(gramatica.derivar(gramatica.GLC, 'S', 'S'))
        self.assertIsNone(gramatica.derivar(gramatica.GLC, 'S', 'dX;'))
        self.assertIsNone(gramatica.derivar(gramatica.GLC, 'S', 'dbcrh; '))
        self.assertIsNone(gramatica.derivar(gramatica.GLC, 'S', 'x'))

    def test_tres_dias_y_tres_bloques(self):
        for cadena in ('dbcrh;dbcrh;dbcrh;', 'dbcrh,bcrh,bcrh;'):
            with self.subTest(cadena=cadena):
                pasos = gramatica.derivar(gramatica.GLC, 'S', cadena)
                self.assertIsNotNone(pasos)
                arbol_derivacion = gramatica.arbol(pasos)
                self.assertEqual(gramatica.producto(arbol_derivacion), cadena)

    def test_producciones_validas(self):
        permitidos = set(gramatica.VARIABLES) | set(gramatica.TERMINALES)
        for izquierda, cuerpos in gramatica.GLC.items():
            with self.subTest(variable=izquierda):
                self.assertIn(izquierda, gramatica.VARIABLES)
                self.assertGreaterEqual(len(cuerpos), 1)
                for cuerpo in cuerpos:
                    self.assertTrue(cuerpo)
                    for simbolo in cuerpo:
                        self.assertIn(simbolo, permitidos)

    def test_arbol_real_y_producto(self):
        for caso in self.casos:
            if not caso['esperado']:
                continue
            with self.subTest(entrada=caso['entrada']):
                pasos = gramatica.derivar(gramatica.GLC, 'S', caso['entrada'])
                arbol_derivacion = gramatica.arbol(pasos)
                self.assertEqual(arbol_derivacion['s'], 'S')
                self.assertEqual(
                    gramatica.producto(arbol_derivacion), caso['entrada']
                )
                self.assertIn('digraph Arbol', gramatica.arbol_dot(arbol_derivacion))
                self.assertIn('S', gramatica.arbol_texto(arbol_derivacion))

    def test_arbol_detecta_pasos_incompletos(self):
        with self.assertRaises(ValueError):
            gramatica.arbol([('S', None), ('D', ('S', 'D'))])

    def test_casos_generados_coinciden(self):
        self.assertEqual(gramatica.casos_referencia(), self.casos)


if __name__ == '__main__':
    unittest.main()
