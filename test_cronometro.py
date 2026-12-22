import os
import unittest
from unittest import mock

import cronometro
from cronometro import TAREA_LIBRE, TAREA_NUEVA, minutos_de_tarea


class TestMinutosDeTarea(unittest.TestCase):
    def test_tareas_fijas(self):
        self.assertEqual(minutos_de_tarea("MISIÓN: FastAPI (60 min)"), 60)
        self.assertEqual(minutos_de_tarea("MISIÓN: Rec. Facial & Ing. Inversa (60 min)"), 60)

    def test_tareas_nuevas(self):
        self.assertEqual(minutos_de_tarea("MISIÓN: Leer paper (30 min)"), 30)
        self.assertEqual(minutos_de_tarea("MISIÓN: Repaso (5min)"), 5)
        self.assertEqual(minutos_de_tarea("MISIÓN: FastAPI rápido (15 min)"), 15)

    def test_sin_minutos(self):
        self.assertIsNone(minutos_de_tarea(TAREA_LIBRE))
        self.assertIsNone(minutos_de_tarea(TAREA_NUEVA))
        self.assertIsNone(minutos_de_tarea("MISIÓN: Algo (0 min)"))
        self.assertIsNone(minutos_de_tarea("MISIÓN: (30 min) al inicio"))


@unittest.skipUnless(os.environ.get("DISPLAY"), "requiere pantalla (usa xvfb-run)")
class TestSelector(unittest.TestCase):
    def setUp(self):
        self.root = cronometro.tk.Tk()
        self.app = cronometro.CronometroAtompunk(self.root)

    def tearDown(self):
        self.root.destroy()

    def elegir(self, tarea):
        self.app.selector_tarea.set(tarea)
        self.app.seleccionar_tarea(None)

    def test_nueva_mision_recarga_su_tiempo(self):
        with mock.patch.object(cronometro.simpledialog, "askstring", return_value="Leer paper"), \
             mock.patch.object(cronometro.simpledialog, "askinteger", return_value=30):
            self.elegir(TAREA_NUEVA)
        self.assertEqual(self.app.reloj.cget("text"), "00:30:00")
        self.elegir("MISIÓN: FastAPI (60 min)")
        self.assertEqual(self.app.reloj.cget("text"), "01:00:00")
        self.elegir("MISIÓN: Leer paper (30 min)")
        self.assertTrue(self.app.modo_cuenta_regresiva)
        self.assertEqual(self.app.reloj.cget("text"), "00:30:00")

    def test_cancelar_nombre_vuelve_a_estudio_libre(self):
        self.elegir("MISIÓN: FastAPI (60 min)")
        with mock.patch.object(cronometro.simpledialog, "askstring", return_value=None):
            self.elegir(TAREA_NUEVA)
        self.assertEqual(self.app.selector_tarea.get(), TAREA_LIBRE)
        self.assertFalse(self.app.modo_cuenta_regresiva)
        self.assertEqual(self.app.reloj.cget("text"), "00:00:00")

    def test_cancelar_minutos_vuelve_a_estudio_libre(self):
        with mock.patch.object(cronometro.simpledialog, "askstring", return_value="X"), \
             mock.patch.object(cronometro.simpledialog, "askinteger", return_value=None):
            self.elegir(TAREA_NUEVA)
        self.assertEqual(self.app.selector_tarea.get(), TAREA_LIBRE)
        self.assertNotIn("MISIÓN: X (None min)", self.app.tareas)


if __name__ == "__main__":
    unittest.main()
