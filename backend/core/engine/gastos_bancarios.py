from datetime import date

from django.test import SimpleTestCase

from core.engine.clasificador import calcular_saldo_libros, clasificar_partidas
from core.engine.cruce import cruzar_movimientos
from core.engine.gastos_bancarios import cruzar_gastos_bancarios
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

    def test_cruza_gastos_bancarios_no_borra_creditos_duplicados(self):
        """
        Regresión: contabilidad_restante usaba un filtro 'if m != match' sobre
        un dataclass con __eq__ por valor. Con dos créditos idénticos en
        contabilidad, eso eliminaba AMBOS en vez de solo el que hizo match
        con el total de gastos bancarios.
        """
        gastos_banco = [mov(200, "D", descripcion="GMF")]
        credito_match = mov(200, "C", descripcion="GMF", fuente="contabilidad")
        credito_duplicado = mov(200, "C", descripcion="GMF", fuente="contabilidad")
        otro_credito = mov(500, "C", descripcion="OTRO", fuente="contabilidad")
        contabilidad = [credito_match, credito_duplicado, otro_credito]

        cruzados, sin_cruzar, restante = cruzar_gastos_bancarios(
            gastos_banco, contabilidad
        )

        self.assertEqual(cruzados, gastos_banco)
        self.assertEqual(sin_cruzar, [])
        # Solo debe eliminarse UNA de las dos coincidencias de 200, no ambas.
        self.assertEqual(len(restante), 2)
        valores_restantes = sorted(m.valor for m in restante)
        self.assertEqual(valores_restantes, [200, 500])
