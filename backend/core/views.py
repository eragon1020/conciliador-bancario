from io import BytesIO

from django.db import transaction
from django.db.models import Count, Sum
from django.http import HttpResponse, JsonResponse
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .engine.clasificador import calcular_saldo_libros, clasificar_partidas
from .engine.cruce import cruzar_movimientos
from .engine.normalizador import BANCOS_DISPONIBLES, normalizar
from .exportador.excel import exportar_conciliacion
from .models import Banco, Conciliacion, CuentaBancaria, PartidaPendiente
from .serializers import (
    BancoSerializer,
    ConciliacionListSerializer,
    ConciliarInputSerializer,
    CuentaBancariaSerializer,
    CuentaCreateSerializer,
    PartidaPendienteSerializer,
)

EXCEL_CONTENT_TYPE = (
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)


def _parse_id(valor) -> int | None:
    """Extrae el ID entero limpiando prefijos como 'conc-001'."""
    if isinstance(valor, int):
        return valor
    texto = str(valor).strip()
    if texto.lower().startswith("conc-"):
        texto = texto[5:]
    texto = texto.lstrip("0")
    if not texto.isdigit():
        return None
    return int(texto)


class HealthView(APIView):
    @extend_schema(tags=["Salud"], responses={200: OpenApiResponse(description="Estado de la API")})
    def get(self, request):
        return JsonResponse(
            {"status": "ok", "message": "Conciliador Bancario API Online"}
        )


class BancoListView(APIView):
    @extend_schema(tags=["Bancos"], responses={200: OpenApiResponse(description="Lista de bancos")})
    def get(self, request):
        codigos = list(Banco.objects.values_list("codigo", flat=True))
        if not codigos:
            codigos = list(BANCOS_DISPONIBLES.keys())
        return Response({"bancos": codigos})


class CuentaListCreateView(APIView):
    @extend_schema(tags=["Cuentas"], responses=CuentaBancariaSerializer(many=True))
    def get(self, request):
        cuentas = CuentaBancaria.objects.select_related("banco").all()
        return Response(CuentaBancariaSerializer(cuentas, many=True).data)

    @extend_schema(
        tags=["Cuentas"],
        request=CuentaCreateSerializer,
        responses={201: CuentaBancariaSerializer},
    )
    def post(self, request):
        serializer = CuentaCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        banco, _ = Banco.objects.get_or_create(
            codigo=data["banco_codigo"].lower().strip(),
            defaults={"nombre": data["nombre_banco"]},
        )
        cuenta = CuentaBancaria.objects.create(
            banco=banco,
            numero_cuenta=data["numero_cuenta"],
            tipo_cuenta=data["tipo_cuenta"],
            titular=data["titular"],
        )
        return Response(
            CuentaBancariaSerializer(cuenta).data, status=status.HTTP_201_CREATED
        )


class ConciliarView(APIView):
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        tags=["Conciliaciones"],
        request=ConciliarInputSerializer,
        responses={200: OpenApiResponse(description="Archivo Excel de conciliación")},
    )
    def post(self, request):
        serializer = ConciliarInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        banco = data["banco"]
        fecha_corte = data["fecha_corte"]
        bytes_banco = data["archivo_banco"].read()
        bytes_contabilidad = data["archivo_contabilidad"].read()

        try:
            movimientos_banco, movimientos_contabilidad = normalizar(
                BytesIO(bytes_banco),
                BytesIO(bytes_contabilidad),
                banco,
            )
            resultado_cruce = cruzar_movimientos(
                movimientos_banco=movimientos_banco,
                movimientos_contabilidad=movimientos_contabilidad,
                banco=banco,
            )
            clasificacion = clasificar_partidas(resultado_cruce)
            clasificacion["cruzados_con_diferencia"] = resultado_cruce.get(
                "cruzados_con_diferencia", []
            )
            saldo_calculado = calcular_saldo_libros(
                data["saldo_extracto"], clasificacion
            )

            buffer = BytesIO()
            exportar_conciliacion(
                nombre_banco=data["nombre_banco"],
                numero_cuenta=data["numero_cuenta"],
                tipo_cuenta=data["tipo_cuenta"],
                fecha_corte=fecha_corte,
                periodo=data["periodo"],
                saldo_extracto=data["saldo_extracto"],
                clasificacion=clasificacion,
                saldo_libros_declarado=data["saldo_libros"],
                saldo_libros_calculado=saldo_calculado,
                salida=buffer,
            )
            excel_bytes = buffer.getvalue()
        except ValueError as exc:
            raise ValidationError({"detail": str(exc)}) from exc

        diferencia = round(data["saldo_libros"] - saldo_calculado, 2)
        estado = (
            Conciliacion.ESTADO_CONCILIADO
            if abs(diferencia) < 0.01
            else Conciliacion.ESTADO_DESCUADRADO
        )
        nombre_resultado = f"conciliacion_{banco}_{fecha_corte.isoformat()}.xlsx"

        reglas_map = {
            1: clasificacion["consignaciones_pendientes"]["partidas"],
            2: clasificacion["giros_pendientes"]["partidas"],
            3: clasificacion["cheques_pendientes"]["partidas"],
            4: clasificacion["notas_debito_pendientes"]["partidas"],
        }

        with transaction.atomic():
            cuenta = CuentaBancaria.objects.filter(
                banco__codigo=banco,
                numero_cuenta=data["numero_cuenta"],
            ).first()
            conciliacion = Conciliacion.objects.create(
                cuenta=cuenta,
                banco_codigo=banco,
                nombre_banco=data["nombre_banco"],
                numero_cuenta=data["numero_cuenta"],
                tipo_cuenta=data["tipo_cuenta"],
                fecha_corte=fecha_corte,
                periodo=data["periodo"],
                saldo_extracto=data["saldo_extracto"],
                saldo_libros=data["saldo_libros"],
                saldo_calculado=saldo_calculado,
                diferencia=diferencia,
                estado=estado,
                total_regla_1=clasificacion["consignaciones_pendientes"]["total"],
                total_regla_2=clasificacion["giros_pendientes"]["total"],
                total_regla_3=clasificacion["cheques_pendientes"]["total"],
                total_regla_4=clasificacion["notas_debito_pendientes"]["total"],
                archivo_extracto=bytes_banco,
                archivo_contabilidad=bytes_contabilidad,
                resultado_excel=excel_bytes,
                nombre_resultado=nombre_resultado,
            )

            partidas = []
            for num_regla, lista_partidas in reglas_map.items():
                for partida in lista_partidas:
                    partidas.append(
                        PartidaPendiente(
                            conciliacion=conciliacion,
                            regla=num_regla,
                            fecha_movimiento=partida.fecha,
                            descripcion=partida.descripcion,
                            valor=partida.valor,
                            naturaleza=partida.naturaleza,
                            estado="PENDIENTE",
                        )
                    )
            PartidaPendiente.objects.bulk_create(partidas)

        response = HttpResponse(excel_bytes, content_type=EXCEL_CONTENT_TYPE)
        response["Content-Disposition"] = f'attachment; filename="{nombre_resultado}"'
        return response


class ConciliacionListView(APIView):
    @extend_schema(
        tags=["Conciliaciones"],
        responses=ConciliacionListSerializer(many=True),
    )
    def get(self, request):
        conciliaciones = Conciliacion.objects.annotate(
            partidasPendientesCount=Count("partidas")
        ).order_by("-fecha_creacion", "-id")
        return Response(
            ConciliacionListSerializer(conciliaciones, many=True).data
        )


class ConciliacionDetalleView(APIView):
    @extend_schema(
        tags=["Conciliaciones"],
        responses={200: OpenApiResponse(description="Diagnóstico detallado del descuadre")},
    )
    def get(self, request, conciliacion_id: str):
        real_id = _parse_id(conciliacion_id)
        if real_id is None:
            raise NotFound("Conciliación no encontrada.")
        try:
            conciliacion = Conciliacion.objects.get(id=real_id)
        except Conciliacion.DoesNotExist as exc:
            raise NotFound("Conciliación no encontrada.") from exc

        partidas_qs = conciliacion.partidas.all()
        partidas = PartidaPendienteSerializer(partidas_qs, many=True).data

        diferencia = conciliacion.diferencia
        abs_diff = abs(diferencia)
        posibles_causas = [
            {
                "regla": partida["regla"],
                "coincidencia_exacta": True,
                "partida": partida,
            }
            for partida in partidas
            if abs(partida["valor"] - abs_diff) < 0.01
        ]

        return Response(
            {
                "conciliacion_id": f"conc-{conciliacion.id:03d}",
                "banco": conciliacion.nombre_banco,
                "numero_cuenta": conciliacion.numero_cuenta,
                "fecha_corte": conciliacion.fecha_corte.isoformat(),
                "periodo": conciliacion.periodo,
                "estado": conciliacion.estado,
                "formula": {
                    "saldo_extracto": conciliacion.saldo_extracto,
                    "regla1_consignaciones": conciliacion.total_regla_1,
                    "regla2_giros": conciliacion.total_regla_2,
                    "regla3_cheques": conciliacion.total_regla_3,
                    "regla4_notas_debito": conciliacion.total_regla_4,
                    "saldo_libros_calculado": conciliacion.saldo_calculado,
                    "saldo_libros_declarado": conciliacion.saldo_libros,
                    "diferencia": diferencia,
                },
                "posibles_causas": posibles_causas,
                "partidas": partidas,
            }
        )


class ConciliacionDescargarView(APIView):
    @extend_schema(
        tags=["Conciliaciones"],
        responses={200: OpenApiResponse(description="Archivo Excel almacenado")},
    )
    def get(self, request, conciliacion_id: str):
        real_id = _parse_id(conciliacion_id)
        if real_id is None:
            raise NotFound("Conciliación no encontrada.")
        try:
            conciliacion = Conciliacion.objects.get(id=real_id)
        except Conciliacion.DoesNotExist as exc:
            raise NotFound("Conciliación no encontrada.") from exc

        if not conciliacion.resultado_excel:
            raise NotFound("El archivo Excel no está disponible.")

        response = HttpResponse(
            bytes(conciliacion.resultado_excel),
            content_type=EXCEL_CONTENT_TYPE,
        )
        response["Content-Disposition"] = (
            f'attachment; filename="{conciliacion.archivo_excel_nombre}"'
        )
        return response


class DashboardStatsView(APIView):
    @extend_schema(
        tags=["Estadísticas"],
        responses={200: OpenApiResponse(description="Indicadores del dashboard")},
    )
    def get(self, request):
        queryset = Conciliacion.objects.all()
        total = queryset.count()
        conciliados = queryset.filter(estado=Conciliacion.ESTADO_CONCILIADO).count()
        descuadrados = queryset.filter(estado=Conciliacion.ESTADO_DESCUADRADO).count()

        agregados = queryset.aggregate(
            volumen=Sum("saldo_extracto"),
            regla1=Sum("total_regla_1"),
            regla2=Sum("total_regla_2"),
            regla3=Sum("total_regla_3"),
            regla4=Sum("total_regla_4"),
        )

        por_banco = list(
            queryset.values("nombre_banco")
            .annotate(cantidad=Count("id"))
            .order_by("-cantidad")
        )
        volumen_por_banco = [
            {
                "name": item["nombre_banco"],
                "value": round(item["cantidad"] * 100 / total, 1) if total else 0,
            }
            for item in por_banco
        ]

        return Response(
            {
                "totalConciliaciones": total,
                "conciliadosExitosos": conciliados,
                "descuadradosCount": descuadrados,
                "volumenProcesado": agregados["volumen"] or 0,
                "partidasPorRegla": {
                    "regla1": agregados["regla1"] or 0,
                    "regla2": agregados["regla2"] or 0,
                    "regla3": agregados["regla3"] or 0,
                    "regla4": agregados["regla4"] or 0,
                },
                "volumenPorBanco": volumen_por_banco,
            }
        )
