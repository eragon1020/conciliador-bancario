from rest_framework import serializers

from .models import Banco, Conciliacion, CuentaBancaria, PartidaPendiente


class BancoSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source="codigo", read_only=True)

    class Meta:
        model = Banco
        fields = ["id", "codigo", "nombre"]


class CuentaBancariaSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    bancoId = serializers.CharField(source="banco.codigo", read_only=True)
    nombreBanco = serializers.CharField(source="banco.nombre", read_only=True)
    numeroCuenta = serializers.CharField(source="numero_cuenta", read_only=True)
    tipoCuenta = serializers.CharField(source="tipo_cuenta", read_only=True)

    class Meta:
        model = CuentaBancaria
        fields = ["id", "bancoId", "nombreBanco", "numeroCuenta", "tipoCuenta", "titular"]

    def get_id(self, obj: CuentaBancaria) -> str:
        return str(obj.id)


class CuentaCreateSerializer(serializers.Serializer):
    banco_codigo = serializers.CharField(max_length=50)
    nombre_banco = serializers.CharField(max_length=100)
    numero_cuenta = serializers.CharField(max_length=100)
    tipo_cuenta = serializers.ChoiceField(choices=[c[0] for c in CuentaBancaria.TIPOS])
    titular = serializers.CharField(max_length=150, default="Empresa Principal S.A.S")


class PartidaPendienteSerializer(serializers.ModelSerializer):
    fecha = serializers.DateField(source="fecha_movimiento", allow_null=True)

    class Meta:
        model = PartidaPendiente
        fields = ["id", "regla", "fecha", "descripcion", "valor", "naturaleza", "estado"]


class ConciliacionListSerializer(serializers.ModelSerializer):
    id = serializers.SerializerMethodField()
    banco = serializers.CharField(source="banco_codigo")
    nombreBanco = serializers.CharField(source="nombre_banco")
    numeroCuenta = serializers.CharField(source="numero_cuenta")
    tipoCuenta = serializers.CharField(source="tipo_cuenta")
    fechaCorte = serializers.DateField(source="fecha_corte")
    saldoExtracto = serializers.FloatField(source="saldo_extracto")
    saldoLibros = serializers.FloatField(source="saldo_libros")
    saldoCalculado = serializers.FloatField(source="saldo_calculado")
    fechaCreacion = serializers.SerializerMethodField()
    partidasPendientesCount = serializers.IntegerField(read_only=True)
    archivoExcelNombre = serializers.CharField(source="archivo_excel_nombre", read_only=True)

    class Meta:
        model = Conciliacion
        fields = [
            "id",
            "banco",
            "nombreBanco",
            "numeroCuenta",
            "tipoCuenta",
            "fechaCorte",
            "periodo",
            "saldoExtracto",
            "saldoLibros",
            "saldoCalculado",
            "diferencia",
            "estado",
            "fechaCreacion",
            "partidasPendientesCount",
            "archivoExcelNombre",
        ]

    def get_id(self, obj: Conciliacion) -> str:
        return f"conc-{obj.id:03d}"

    def get_fechaCreacion(self, obj: Conciliacion) -> str:
        return obj.fecha_creacion.strftime("%Y-%m-%d %H:%M")


class ConciliarInputSerializer(serializers.Serializer):
    banco = serializers.CharField(max_length=50)
    nombre_banco = serializers.CharField(max_length=100)
    numero_cuenta = serializers.CharField(max_length=100)
    tipo_cuenta = serializers.CharField(max_length=50)
    fecha_corte = serializers.DateField()
    periodo = serializers.CharField(max_length=80)
    saldo_extracto = serializers.FloatField()
    saldo_libros = serializers.FloatField()
    archivo_banco = serializers.FileField()
    archivo_contabilidad = serializers.FileField()

    def _validar_excel(self, archivo):
        nombre = (archivo.name or "").lower()
        if not nombre.endswith((".xlsx", ".xls")):
            raise serializers.ValidationError("El archivo debe ser Excel (.xlsx o .xls).")
        if archivo.size > 20 * 1024 * 1024:
            raise serializers.ValidationError("El archivo supera el límite de 20 MB.")
        return archivo

    def validate_archivo_banco(self, archivo):
        return self._validar_excel(archivo)

    def validate_archivo_contabilidad(self, archivo):
        return self._validar_excel(archivo)

    def validate_banco(self, valor):
        from .engine.normalizador import BANCOS_DISPONIBLES

        codigo = valor.lower().strip()
        if codigo not in BANCOS_DISPONIBLES:
            raise serializers.ValidationError(
                f"Banco no soportado. Opciones: {', '.join(BANCOS_DISPONIBLES)}"
            )
        return codigo
