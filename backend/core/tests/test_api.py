from io import BytesIO

import pandas as pd
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from core.models import Banco, Conciliacion, CuentaBancaria

EXCEL_CONTENT_TYPE = (
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)


def excel_bytes(columnas, filas):
    buffer = BytesIO()
    pd.DataFrame(filas, columns=columnas).to_excel(buffer, index=False)
    return buffer.getvalue()


def archivo_banco():
    return SimpleUploadedFile(
        "extracto.xlsx",
        excel_bytes(
            ["Fecha Movimiento", "Nombre Transacción", "Débitos", "Créditos", "Número Transacción"],
            [
                ["2026-06-01", "Consignación", None, 1000, "TX-1"],
                ["2026-06-02", "Pago proveedor", 500, None, "TX-2"],
            ],
        ),
        content_type=EXCEL_CONTENT_TYPE,
    )


def archivo_contabilidad():
    return SimpleUploadedFile(
        "auxiliar.xlsx",
        excel_bytes(
            ["Fecha", "Documento", "Descripcion", "Débitos", "Créditos"],
            [
                ["2026-06-01", "DOC-1", "Consignación", 1000, None],
                ["2026-06-02", "DOC-2", "Pago proveedor", None, 500],
            ],
        ),
        content_type=EXCEL_CONTENT_TYPE,
    )


class ConciliadorAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.banco = Banco.objects.create(codigo="occidente", nombre="Banco de Occidente")

    def test_lista_bancos(self):
        response = self.client.get("/api/bancos")
        self.assertEqual(response.status_code, 200)
        self.assertIn("occidente", response.json()["bancos"])

    def test_crea_cuenta_bancaria(self):
        response = self.client.post(
            "/api/cuentas",
            {
                "banco_codigo": "occidente",
                "nombre_banco": "Banco de Occidente",
                "numero_cuenta": "123-456",
                "tipo_cuenta": "Corriente",
                "titular": "Empresa S.A.S",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(CuentaBancaria.objects.count(), 1)
        self.assertEqual(response.json()["numeroCuenta"], "123-456")

    def test_flujo_completo_conciliacion(self):
        response = self.client.post(
            "/api/conciliar",
            {
                "banco": "occidente",
                "nombre_banco": "Banco de Occidente",
                "numero_cuenta": "123-456",
                "tipo_cuenta": "Corriente",
                "fecha_corte": "2026-06-30",
                "periodo": "Junio 2026",
                "saldo_extracto": "10000",
                "saldo_libros": "10000",
                "archivo_banco": archivo_banco(),
                "archivo_contabilidad": archivo_contabilidad(),
            },
            format="multipart",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], EXCEL_CONTENT_TYPE)
        self.assertTrue(response.content.startswith(b"PK"))
        self.assertEqual(Conciliacion.objects.count(), 1)

        conciliacion = Conciliacion.objects.first()
        self.assertEqual(conciliacion.estado, Conciliacion.ESTADO_CONCILIADO)
        self.assertEqual(conciliacion.partidas.count(), 0)
        self.assertTrue(conciliacion.resultado_excel)

        listado = self.client.get("/api/conciliaciones")
        self.assertEqual(listado.status_code, 200)
        self.assertEqual(len(listado.json()), 1)
        self.assertEqual(listado.json()[0]["id"], "conc-001")

        detalle = self.client.get("/api/conciliaciones/conc-001/detalle")
        self.assertEqual(detalle.status_code, 200)
        self.assertEqual(detalle.json()["formula"]["saldo_libros_calculado"], 10000)

        descarga = self.client.get("/api/conciliaciones/conc-001/descargar")
        self.assertEqual(descarga.status_code, 200)
        self.assertTrue(descarga.content.startswith(b"PK"))

        estadisticas = self.client.get("/api/estadisticas")
        self.assertEqual(estadisticas.status_code, 200)
        self.assertEqual(estadisticas.json()["totalConciliaciones"], 1)

    def test_rechaza_banco_no_soportado(self):
        response = self.client.post(
            "/api/conciliar",
            {
                "banco": "banco_falso",
                "nombre_banco": "Falso",
                "numero_cuenta": "1",
                "tipo_cuenta": "Corriente",
                "fecha_corte": "2026-06-30",
                "periodo": "Junio 2026",
                "saldo_extracto": "0",
                "saldo_libros": "0",
                "archivo_banco": archivo_banco(),
                "archivo_contabilidad": archivo_contabilidad(),
            },
            format="multipart",
        )
        self.assertEqual(response.status_code, 400)

    def test_esquema_openapi_disponible(self):
        response = self.client.get("/api/schema/")
        self.assertEqual(response.status_code, 200)
