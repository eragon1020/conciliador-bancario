from django.db import models


class Banco(models.Model):
    codigo = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Banco"
        verbose_name_plural = "Bancos"
        ordering = ["nombre"]

    def __str__(self) -> str:
        return self.nombre


class CuentaBancaria(models.Model):
    TIPO_CORRIENTE = "Corriente"
    TIPO_AHORROS = "Ahorros"
    TIPOS = [
        (TIPO_CORRIENTE, "Corriente"),
        (TIPO_AHORROS, "Ahorros"),
    ]

    banco = models.ForeignKey(Banco, on_delete=models.CASCADE, related_name="cuentas")
    numero_cuenta = models.CharField(max_length=100, db_index=True)
    tipo_cuenta = models.CharField(max_length=50, choices=TIPOS)
    titular = models.CharField(max_length=150, default="Empresa Principal S.A.S")

    class Meta:
        verbose_name = "Cuenta bancaria"
        verbose_name_plural = "Cuentas bancarias"
        ordering = ["-id"]

    def __str__(self) -> str:
        return f"{self.banco.nombre} - {self.numero_cuenta}"


class Conciliacion(models.Model):
    ESTADO_CONCILIADO = "CONCILIADO"
    ESTADO_DESCUADRADO = "DESCUADRADO"
    ESTADOS = [
        (ESTADO_CONCILIADO, "Conciliado"),
        (ESTADO_DESCUADRADO, "Descuadrado"),
    ]

    cuenta = models.ForeignKey(
        CuentaBancaria,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="conciliaciones",
    )
    banco_codigo = models.CharField(max_length=50)
    nombre_banco = models.CharField(max_length=100)
    numero_cuenta = models.CharField(max_length=100)
    tipo_cuenta = models.CharField(max_length=50)
    fecha_corte = models.DateField()
    periodo = models.CharField(max_length=80)

    saldo_extracto = models.FloatField()
    saldo_libros = models.FloatField()
    saldo_calculado = models.FloatField()
    diferencia = models.FloatField(default=0.0)
    estado = models.CharField(max_length=20, choices=ESTADOS, default=ESTADO_DESCUADRADO)

    total_regla_1 = models.FloatField(default=0.0)
    total_regla_2 = models.FloatField(default=0.0)
    total_regla_3 = models.FloatField(default=0.0)
    total_regla_4 = models.FloatField(default=0.0)

    archivo_extracto = models.BinaryField(null=True, blank=True)
    archivo_contabilidad = models.BinaryField(null=True, blank=True)
    resultado_excel = models.BinaryField(null=True, blank=True)
    nombre_resultado = models.CharField(max_length=200, blank=True)

    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Conciliación"
        verbose_name_plural = "Conciliaciones"
        ordering = ["-fecha_creacion", "-id"]

    def __str__(self) -> str:
        return f"{self.nombre_banco} {self.fecha_corte} ({self.estado})"

    @property
    def archivo_excel_nombre(self) -> str:
        if self.nombre_resultado:
            return self.nombre_resultado
        return f"conciliacion_{self.banco_codigo}_{self.fecha_corte}.xlsx"


class PartidaPendiente(models.Model):
    REGLA_1 = 1
    REGLA_2 = 2
    REGLA_3 = 3
    REGLA_4 = 4
    REGLAS = [
        (REGLA_1, "Consignaciones y ND pendientes por registrar en libros"),
        (REGLA_2, "Giros y NC pendientes por registrar en libros"),
        (REGLA_3, "Cheques pendientes de cobro en extracto"),
        (REGLA_4, "Notas débito no registradas en extracto"),
    ]

    NATURALEZA_DEBITO = "D"
    NATURALEZA_CREDITO = "C"
    NATURALEZAS = [
        (NATURALEZA_DEBITO, "Débito"),
        (NATURALEZA_CREDITO, "Crédito"),
    ]

    conciliacion = models.ForeignKey(
        Conciliacion,
        on_delete=models.CASCADE,
        related_name="partidas",
    )
    regla = models.PositiveSmallIntegerField(choices=REGLAS)
    fecha_movimiento = models.DateField(null=True, blank=True)
    descripcion = models.TextField()
    valor = models.FloatField()
    naturaleza = models.CharField(max_length=1, choices=NATURALEZAS)
    estado = models.CharField(max_length=20, default="PENDIENTE")
    observacion = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name = "Partida pendiente"
        verbose_name_plural = "Partidas pendientes"
        ordering = ["regla", "id"]

    def __str__(self) -> str:
        return f"Regla {self.regla}: {self.descripcion} ({self.valor})"
