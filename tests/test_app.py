"""Controles básicos de la interfaz Streamlit con AppTest."""

import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

RUTA_APP = Path(__file__).resolve().parent.parent / 'app.py'
SECCIONES = ['Inicio', 'L\u00e9xico', 'AFD', 'GLC', 'Integraci\u00f3n', 'Pruebas']


class TestApp(unittest.TestCase):
    def test_secciones_sin_excepciones(self):
        for seccion in SECCIONES:
            with self.subTest(seccion=seccion):
                at = AppTest.from_file(str(RUTA_APP), default_timeout=30)
                at.run()
                at.sidebar.radio[0].set_value(seccion).run()
                self.assertEqual(list(at.exception), [])


if __name__ == '__main__':
    unittest.main()
