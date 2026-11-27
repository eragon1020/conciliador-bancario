from django.core.management.base import BaseCommand

from core.models import Banco

BANCOS = [
    ("bancolombia", "Bancolombia"),
    ("colpatria", "Scotiabank Colpatria"),
    ("davivienda", "Davivienda"),
    ("occidente", "Banco de Occidente"),
]


class Command(BaseCommand):
    help = "Crea o actualiza el catálogo de bancos soportados."

    def handle(self, *args, **options):
        creados = 0
        for codigo, nombre in BANCOS:
            _, created = Banco.objects.update_or_create(
                codigo=codigo, defaults={"nombre": nombre}
            )
            creados += int(created)
        self.stdout.write(
            self.style.SUCCESS(
                f"Catálogo de bancos listo ({creados} creados, {len(BANCOS)} totales)."
            )
        )
