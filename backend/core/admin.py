from django.contrib import admin

from .models import Banco, Conciliacion, CuentaBancaria, PartidaPendiente


@admin.register(Banco)
class BancoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre")
    search_fields = ("codigo", "nombre")


@admin.register(CuentaBancaria)
class CuentaBancariaAdmin(admin.ModelAdmin):
    list_display = ("numero_cuenta", "banco", "tipo_cuenta", "titular")
    list_filter = ("banco", "tipo_cuenta")
    search_fields = ("numero_cuenta", "titular")


class PartidaPendienteInline(admin.TabularInline):
    model = PartidaPendiente
    extra = 0
    fields = ("regla", "fecha_movimiento", "descripcion", "valor", "naturaleza", "estado")
    readonly_fields = ("regla", "fecha_movimiento", "descripcion", "valor", "naturaleza")


@admin.register(Conciliacion)
class ConciliacionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "nombre_banco",
        "numero_cuenta",
        "fecha_corte",
        "estado",
        "diferencia",
        "fecha_creacion",
    )
    list_filter = ("estado", "banco_codigo", "fecha_corte")
    search_fields = ("numero_cuenta", "nombre_banco", "periodo")
    readonly_fields = ("fecha_creacion",)
    inlines = [PartidaPendienteInline]


@admin.register(PartidaPendiente)
class PartidaPendienteAdmin(admin.ModelAdmin):
    list_display = ("id", "conciliacion", "regla", "descripcion", "valor", "naturaleza", "estado")
    list_filter = ("regla", "estado", "naturaleza")
    search_fields = ("descripcion",)
