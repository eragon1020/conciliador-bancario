from io import BytesIO

import pandas as pd
from django.test import SimpleTestCase

from core.parsers.bancolombia import parsear_bancolombia
from core.parsers.contabilidad import parsear_contabilidad
from core.parsers.occidente import parsear_occidente


def excel_bytes(columnas, filas):
    buffer = BytesIO()
    pd.DataFrame(filas, columns=columnas).to_excel(buffer, index=False)
    buffer.seek(0)
    return buffer


class ContabilidadParserTests(SimpleTestCase):
    def test_parsea_debitos_y_creditos(self):
        archivo = excel_bytes(
            ["Fecha", "Documento", "Descripcion", "Débitos", "Créditos"],
            [
                ["2026-06-01", "DOC-1", "Pago proveedor", 1500, None],
                ["2026-06-02", "DOC-2", "Consignación", None, 900],
            ],
        )

        movimientos = parsear_contabilidad(archivo, nombre_banco="occidente")

        self.assertEqual(len(movimientos), 2)
        self.assertEqual(movimientos[0].naturaleza, "D")
        self.assertEqual(movimientos[0].valor, 1500)
        self.assertEqual(movimientos[1].naturaleza, "C")
        self.assertEqual(movimientos[1].valor, 900)

    def test_ignora_fila_de_totales(self):
        archivo = excel_bytes(
            ["Fecha", "Documento", "Descripcion", "Débitos", "Créditos"],
            [
                ["2026-06-01", "DOC-1", "Pago", 100, None],
                [None, None, "TOTALES", 100, 100],
            ],
        )

        movimientos = parsear_contabilidad(archivo, nombre_banco="occidente")
        self.assertEqual(len(movimientos), 1)

    def test_lanza_error_si_faltan_columnas(self):
        archivo = excel_bytes(
            ["Fecha", "Documento"],
            [["2026-06-01", "DOC-1"]],
        )

        with self.assertRaises(ValueError):
            parsear_contabilidad(archivo, nombre_banco="occidente")


class BancoParserTests(SimpleTestCase):
    def test_parsea_occidente(self):
        archivo = excel_bytes(
            ["Fecha Movimiento", "Nombre Transacción", "Débitos", "Créditos", "Número Transacción"],
            [
                ["2026-06-01", "Consignación", None, 2500, "TX-1"],
                ["2026-06-02", "Pago", 800, None, "TX-2"],
            ],
        )

        movimientos = parsear_occidente(archivo, nombre_banco="occidente")

        self.assertEqual(len(movimientos), 2)
        self.assertEqual(movimientos[0].naturaleza, "C")
        self.assertEqual(movimientos[0].valor, 2500)
        self.assertEqual(movimientos[1].naturaleza, "D")
        self.assertEqual(movimientos[1].valor, 800)

    def test_parsea_bancolombia_con_fecha_numerica(self):
        archivo = excel_bytes(
            ["fecha", "valor", "descripcion", "trefc"],
            [
                [20260601, 1000, "Abono", "TRF-1"],
                [20260602, -400, "Retiro", "TRF-2"],
            ],
        )

        movimientos = parsear_bancolombia(archivo, nombre_banco="bancolombia")

        self.assertEqual(len(movimientos), 2)
        self.assertEqual(movimientos[0].naturaleza, "C")
        self.assertEqual(movimientos[1].naturaleza, "D")
        self.assertEqual(movimientos[1].valor, 400)
