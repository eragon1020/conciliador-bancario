from django.urls import path

from .views import (
    BancoListView,
    ConciliacionDescargarView,
    ConciliacionDetalleView,
    ConciliacionListView,
    ConciliarView,
    CuentaListCreateView,
    DashboardStatsView,
)

urlpatterns = [
    path("bancos", BancoListView.as_view(), name="bancos"),
    path("cuentas", CuentaListCreateView.as_view(), name="cuentas"),
    path("conciliar", ConciliarView.as_view(), name="conciliar"),
    path("conciliaciones", ConciliacionListView.as_view(), name="conciliaciones"),
    path(
        "conciliaciones/<str:conciliacion_id>/detalle",
        ConciliacionDetalleView.as_view(),
        name="conciliacion-detalle",
    ),
    path(
        "conciliaciones/<str:conciliacion_id>/descargar",
        ConciliacionDescargarView.as_view(),
        name="conciliacion-descargar",
    ),
    path("estadisticas", DashboardStatsView.as_view(), name="estadisticas"),
]
