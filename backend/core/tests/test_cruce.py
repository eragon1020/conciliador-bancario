from datetime import date

from django.test import SimpleTestCase

from core.engine.clasificador import calcular_saldo_libros, clasificar_partidas
from core.engine.cruce import cruzar_movimientos
from core.parsers.base import Movimiento


def mov(valor, naturaleza, descripcion="mov", fuente="banco"):
    return Movimiento(
        fecha=date(2026, 6, 1),
        valor=valor,
        naturaleza=naturaleza,
        descripcion=descripcion,
        referencia="REF",
        banco="occidente",
        fuente=fuente,
    )


class CruceTests(SimpleTestCase):
    def test_cruza_credito_banco_con_debito_contabilidad(self):
        banco = [mov(1000, "C")]
        contabilidad = [mov(1000, "D", fuente="contabilidad")]

        resultado = cruzar_movimientos(banco, contabilidad, "occidente")

        self.assertEqual(len(resultado["cruzados"]), 1)
        self.assertEqual(resultado["regla1"], [])
        self.assertEqual(resultado["regla4"], [])

    def test_clasifica_las_cuatro_reglas(self):
        banco = [
            mov(100, "C"),  # regla 1: sin contrapartida
            mov(50, "D"),   # regla 2: sin contrapartida
        ]
        contabilidad = [
            mov(70, "C", fuente="contabilidad"),  # regla 3
            mov(80, "D", fuente="contabilidad"),  # regla 4
        ]

        resultado = cruzar_movimientos(banco, contabilidad, "occidente")
        clasificacion = clasificar_partidas(resultado)

        self.assertEqual(clasificacion["consignaciones_pendientes"]["total"], 100)
        self.assertEqual(clasificacion["giros_pendientes"]["total"], 50)
        self.assertEqual(clasificacion["cheques_pendientes"]["total"], 70)
        self.assertEqual(clasificacion["notas_debito_pendientes"]["total"], 80)

    def test_formula_saldo_libros(self):
        clasificacion = {
            "consignaciones_pendientes": {"total": 100},
            "giros_pendientes": {"total": 50},
            "cheques_pendientes": {"total": 70},
            "notas_debito_pendientes": {"total": 80},
        }
        # 1000 + 100 - 50 + 70 - 80 = 1040
        self.assertEqual(calcular_saldo_libros(1000, clasificacion), 1040)

    def test_detecta_cruce_con_diferencia(self):
        banco = [mov(1000, "C")]
        contabilidad = [mov(999.5, "D", fuente="contabilidad")]

        resultado = cruzar_movimientos(banco, contabilidad, "occidente")

        self.assertEqual(len(resultado["cruzados"]), 1)
        self.assertEqual(len(resultado["cruzados_con_diferencia"]), 1)
        self.assertAlmostEqual(
            resultado["cruzados_con_diferencia"][0]["diferencia"], 0.5
        )

    def test_separa_gastos_bancarios(self):
        banco = [
            mov(1000, "C", descripcion="TRANSFERENCIA"),
            mov(200, "D", descripcion="GMF GRAVAMEN"),
        ]
        contabilidad = [
            mov(1000, "D", fuente="contabilidad"),
            mov(200, "C", descripcion="GMF", fuente="contabilidad"),
        ]

        resultado = cruzar_movimientos(banco, contabilidad, "occidente")

        self.assertEqual(len(resultado["gastos_bancarios_cruzados"]), 1)
        self.assertEqual(resultado["regla2"], [])
