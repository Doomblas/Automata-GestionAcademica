"""Pruebas del simulador AFD."""

import unittest

from src import automata
from tests.comun import cargar_casos

TABLA_ESPERADA = {
    'qi': {'s': 'q0', 'a': 'qe', 'l': 'qe', 'x': 'qe', 'r': 'qe'},
    'q0': {'s': 'qe', 'a': 'q1', 'l': 'qe', 'x': 'qe', 'r': 'q3'},
    'q1': {'s': 'qe', 'a': 'qe', 'l': 'q2', 'x': 'q3', 'r': 'qe'},
    'q2': {'s': 'qe', 'a': 'qe', 'l': 'qe', 'x': 'q3', 'r': 'qe'},
    'q3': {'s': 'qe', 'a': 'qe', 'l': 'qe', 'x': 'qe', 'r': 'qe'},
    'qe': {'s': 'qe', 'a': 'qe', 'l': 'qe', 'x': 'qe', 'r': 'qe'},
}


class TestAutomata(unittest.TestCase):
    def setUp(self):
        self.casos = cargar_casos()['afd']

    def test_casos_referencia(self):
        self.assertEqual(len(self.casos), 12)
        for caso in self.casos:
            eventos = list(caso['entrada'])
            with self.subTest(entrada=caso['entrada']):
                traza, acepta = automata.simular(automata.AFD, eventos)
                self.assertEqual(acepta, caso['esperado'])
                self.assertEqual(traza[-1], caso['estado_final'])

    def test_tabla_completa_30_transiciones(self):
        total = 0
        for estado in automata.ESTADOS:
            for simbolo in automata.ALFABETO:
                with self.subTest(estado=estado, simbolo=simbolo):
                    self.assertEqual(
                        automata.TRANSICIONES[estado][simbolo],
                        TABLA_ESPERADA[estado][simbolo],
                    )
                    total += 1
        self.assertEqual(total, 30)

    def test_simbolo_s(self):
        traza, acepta = automata.simular(automata.AFD, ['s'])
        self.assertFalse(acepta)
        self.assertEqual(traza, ['qi', 'q0'])

    def test_simbolos_desconocidos(self):
        for simbolo in ('z', '1', '?', 'A'):
            with self.subTest(simbolo=simbolo):
                traza, acepta = automata.simular(automata.AFD, [simbolo])
                self.assertFalse(acepta)
                self.assertEqual(traza, ['qi', 'qe'])

    def test_al_adicional(self):
        traza, acepta = automata.simular(automata.AFD, list('al'))
        self.assertFalse(acepta)
        self.assertEqual(traza[-1], 'qe')

    def test_e_literal(self):
        traza, acepta = automata.simular(automata.AFD, ['e'])
        self.assertFalse(acepta)
        self.assertEqual(traza, ['qi', 'qe'])

    def test_trazas_sal_y_salx(self):
        traza_sal, acepta_sal = automata.simular(automata.AFD, list('sal'))
        self.assertTrue(acepta_sal)
        self.assertEqual(traza_sal, ['qi', 'q0', 'q1', 'q2'])
        traza_salx, acepta_salx = automata.simular(automata.AFD, list('salx'))
        self.assertTrue(acepta_salx)
        self.assertEqual(traza_salx, ['qi', 'q0', 'q1', 'q2', 'q3'])

    def test_q2_acepta_x(self):
        self.assertEqual(automata.TRANSICIONES['q2']['x'], 'q3')

    def test_qe_absorbente(self):
        for simbolo in automata.ALFABETO:
            with self.subTest(simbolo=simbolo):
                self.assertEqual(automata.TRANSICIONES['qe'][simbolo], 'qe')

    def test_evaluar_clasificaciones(self):
        aceptada = automata.evaluar(automata.AFD, list('sal'))
        self.assertEqual(aceptada['clasificacion'], 'aceptada')
        self.assertEqual(aceptada['estado_final'], 'q2')
        cierre = automata.evaluar(automata.AFD, list('sr'))
        self.assertEqual(cierre['clasificacion'], 'aceptada')
        self.assertEqual(cierre['estado_final'], 'q3')
        self.assertIn('no legalización', cierre['detalle'])
        incompleta = automata.evaluar(automata.AFD, list('sa'))
        self.assertEqual(incompleta['clasificacion'], 'incompleta')
        rechazada = automata.evaluar(automata.AFD, list('sl'))
        self.assertEqual(rechazada['clasificacion'], 'rechazada')
        invalida = automata.evaluar(automata.AFD, ['z'])
        self.assertEqual(invalida['simbolo_invalido'], 'z')
        self.assertEqual(invalida['clasificacion'], 'rechazada')

    def test_parse_eventos(self):
        self.assertEqual(automata.parse_eventos('sal'), ['s', 'a', 'l'])
        self.assertEqual(
            automata.parse_eventos('solicitar aprobar legalizar'), ['s', 'a', 'l']
        )
        self.assertEqual(automata.parse_eventos('s, a, l'), ['s', 'a', 'l'])
        self.assertEqual(automata.parse_eventos(''), [])

    def test_dot(self):
        dot = automata.generar_dot()
        self.assertIn('digraph AFD', dot)
        self.assertIn('__inicio -> qi', dot)
        self.assertIn('q2 [shape=doublecircle', dot)
        self.assertIn('q3 [shape=doublecircle', dot)
        self.assertIn('q3 -> qe [label="s, a, l, x, r"]', dot)
        self.assertIn('qi -> q0 [label="s"]', dot)

    def test_casos_generados_coinciden(self):
        self.assertEqual(automata.casos_referencia(), self.casos)


if __name__ == '__main__':
    unittest.main()
